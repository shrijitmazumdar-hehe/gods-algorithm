"""The NxN cube: a flat array of stickers and the permutations that move them."""

from __future__ import annotations

import random
from collections.abc import Iterable
from functools import cache

import numpy as np
from numpy.typing import NDArray

from gods_algorithm.core.geometry import (
    FACE_INDEX,
    FACES,
    NORMALS,
    Vec,
    sticker_lookup,
    sticker_table,
)
from gods_algorithm.core.notation import Move, parse

SUPPORTED_SIZES = (2, 3, 4, 5)

_ROTATION_LIKE = {"x": "R", "y": "U", "z": "F"}


def _rotate(vec: Vec, axis: int, sign: int) -> Vec:
    """Rotate a vector a quarter turn about an axis. sign +1 is right-handed (counter-clockwise
    seen from the positive end of the axis)."""
    x, y, z = vec
    if axis == 0:
        return (x, -z, y) if sign > 0 else (x, z, -y)
    if axis == 1:
        return (z, y, -x) if sign > 0 else (-z, y, x)
    return (-y, x, z) if sign > 0 else (y, -x, z)


@cache
def _quarter_turn(n: int, base: str, layers: tuple[int, ...]) -> NDArray[np.intp]:
    """Source index for each sticker after one clockwise quarter turn of the given layers.

    new_state = old_state[result]. `layers` are layer numbers counted from the face named by
    `base` (1 is the outer layer). For x, y and z the base is read as R, U and F.
    """
    face = _ROTATION_LIKE.get(base, base)
    normal = NORMALS[face]
    axis = next(i for i, c in enumerate(normal) if c != 0)
    outward = normal[axis]
    # Clockwise seen from outside is a negative right-handed turn about the outward normal.
    sign = -outward
    chosen = {n - k if outward > 0 else k - 1 for k in layers}

    table = sticker_table(n)
    lookup = sticker_lookup(n)
    source = np.arange(len(table), dtype=np.intp)
    for i, (cubie, stick_normal) in enumerate(table):
        if cubie[axis] not in chosen:
            continue
        centred = tuple(2 * c - (n - 1) for c in cubie)
        moved = _rotate(centred, axis, sign)  # type: ignore[arg-type]
        new_cubie = tuple((c + n - 1) // 2 for c in moved)
        new_normal = _rotate(stick_normal, axis, sign)
        source[lookup[(new_cubie, new_normal)]] = i  # type: ignore[index]
    return source


@cache
def _move_permutation(n: int, move: Move) -> NDArray[np.intp]:
    if move.base in _ROTATION_LIKE:
        layers = tuple(range(1, n + 1))
    elif move.wide:
        if move.depth > n:
            raise ValueError(f"{move} needs a cube of at least {move.depth}x{move.depth}")
        layers = tuple(range(1, move.depth + 1))
    else:
        if move.depth > n:
            raise ValueError(f"{move} needs a cube of at least {move.depth}x{move.depth}")
        layers = (move.depth,)
    quarter = _quarter_turn(n, move.base, layers)
    result: NDArray[np.intp] = np.arange(quarter.size, dtype=np.intp)
    for _ in range(move.amount):
        result = result[quarter]
    return result


class NxNCube:
    """A cube of size n in {2, 3, 4, 5}. See docs/conventions.md for the state layout."""

    def __init__(self, n: int, state: Iterable[int] | None = None) -> None:
        if n not in SUPPORTED_SIZES:
            raise ValueError(f"cube size must be one of {SUPPORTED_SIZES}, got {n}")
        self.n = n
        if state is None:
            self.state: NDArray[np.int8] = np.repeat(np.arange(6, dtype=np.int8), n * n)
        else:
            array = np.array(list(state), dtype=np.int8)
            if array.shape != (6 * n * n,):
                raise ValueError(f"a {n}x{n} cube needs {6 * n * n} stickers, got {array.size}")
            self.state = array

    def copy(self) -> NxNCube:
        return NxNCube(self.n, self.state)

    def __eq__(self, other: object) -> bool:
        return isinstance(other, NxNCube) and self.n == other.n and bool(
            np.array_equal(self.state, other.state)
        )

    __hash__ = None  # type: ignore[assignment]

    def __repr__(self) -> str:
        return f"NxNCube({self.n}, {self.state.tolist()})"

    # Moves

    def apply_move(self, move: Move | str) -> None:
        if isinstance(move, str):
            moves = parse(move)
            if len(moves) != 1:
                raise ValueError(f"expected one move, got {move!r}")
            move = moves[0]
        self.state = self.state[_move_permutation(self.n, move)]

    def apply_moves(self, moves: Iterable[Move] | str) -> None:
        if isinstance(moves, str):
            moves = parse(moves)
        for move in moves:
            self.apply_move(move)

    def scramble(self, length: int | None = None, rng: random.Random | None = None) -> list[Move]:
        """Apply random moves and return them. Whole-cube rotations are never used."""
        rng = rng or random.Random()
        if length is None:
            length = {2: 15, 3: 25, 4: 45, 5: 60}[self.n]
        options: list[tuple[int, bool]] = [(1, False)]
        if self.n >= 4:
            options += [(d, False) for d in range(2, self.n)]
            options += [(d, True) for d in range(2, self.n)]
        moves: list[Move] = []
        previous = ""
        for _ in range(length):
            base = rng.choice([f for f in FACES if f != previous])
            depth, wide = rng.choice(options)
            move = Move(base, rng.choice((1, 2, 3)), depth, wide)
            moves.append(move)
            previous = base
        self.apply_moves(moves)
        return moves

    # Inspection

    def is_solved(self) -> bool:
        """True when every face is one colour, whichever way round the cube is held."""
        faces = self.state.reshape(6, self.n * self.n)
        return bool(np.all(faces == faces[:, :1]))

    def validate(self) -> list[str]:
        """Reasons the state cannot be a real cube. An empty list means no problem was found."""
        from gods_algorithm.core.validator import validate_state

        return validate_state(self.n, self.state)

    # Conversion to and from the 54-character string the kociemba library uses (3x3 only)

    def to_facelet_string(self) -> str:
        if self.n != 3:
            raise ValueError("facelet strings are defined for the 3x3 only")
        return "".join(FACES[v] for v in self.state)

    @classmethod
    def from_facelet_string(cls, text: str) -> NxNCube:
        if len(text) != 54 or any(c not in FACE_INDEX for c in text):
            raise ValueError("expected 54 characters from URFDLB")
        return cls(3, [FACE_INDEX[c] for c in text])
