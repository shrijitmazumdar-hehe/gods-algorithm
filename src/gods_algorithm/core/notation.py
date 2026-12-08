"""Move notation: parse, print, invert, simplify. See docs/conventions.md."""

from __future__ import annotations

import re
from collections.abc import Iterable
from dataclasses import dataclass

FACE_LETTERS = "URFDLB"
ROTATION_LETTERS = "xyz"

_FACE_RE = re.compile(r"^(\d+)?([URFDLB])(w)?(2'?|')?$")
_ROTATION_RE = re.compile(r"^([xyz])(2'?|')?$")

_SUFFIX = {1: "", 2: "2", 3: "'"}


@dataclass(frozen=True)
class Move:
    """One move.

    base:   a face letter (URFDLB) or a whole-cube rotation (xyz)
    amount: clockwise quarter turns, 1, 2 or 3 (3 is the prime move)
    depth:  for a single-layer move, which layer from the face (1 is the outer layer);
            for a wide move, how many layers are turned. Always 1 for rotations.
    wide:   True for Rw, 3Rw and so on
    """

    base: str
    amount: int = 1
    depth: int = 1
    wide: bool = False

    def __post_init__(self) -> None:
        is_rotation = self.base in ROTATION_LETTERS
        if not (self.base in FACE_LETTERS or is_rotation) or len(self.base) != 1:
            raise ValueError(f"unknown move letter: {self.base!r}")
        if self.amount not in (1, 2, 3):
            raise ValueError(f"amount must be 1, 2 or 3, got {self.amount}")
        if self.depth < 1:
            raise ValueError("layer numbers start at 1")
        if is_rotation and (self.depth != 1 or self.wide):
            raise ValueError("whole-cube rotations take no layer number and no 'w'")
        if self.wide and self.depth < 2:
            raise ValueError("a wide move turns at least two layers")

    def inverse(self) -> Move:
        return Move(self.base, 4 - self.amount, self.depth, self.wide)

    def __str__(self) -> str:
        suffix = _SUFFIX[self.amount]
        if self.base in ROTATION_LETTERS:
            return self.base + suffix
        if self.wide:
            prefix = "" if self.depth == 2 else str(self.depth)
            return f"{prefix}{self.base}w{suffix}"
        prefix = "" if self.depth == 1 else str(self.depth)
        return f"{prefix}{self.base}{suffix}"

    def _key(self) -> tuple[str, int, bool]:
        return (self.base, self.depth, self.wide)


def _amount(suffix: str | None) -> int:
    if suffix is None:
        return 1
    return 3 if suffix == "'" else 2


def parse_move(token: str) -> Move:
    match = _ROTATION_RE.match(token)
    if match:
        return Move(match.group(1), _amount(match.group(2)))
    match = _FACE_RE.match(token)
    if match:
        digits, face, wide, suffix = match.groups()
        if wide:
            depth = int(digits) if digits else 2
            return Move(face, _amount(suffix), depth, wide=True)
        depth = int(digits) if digits else 1
        return Move(face, _amount(suffix), depth)
    raise ValueError(f"cannot read move: {token!r}")


def parse(text: str) -> list[Move]:
    return [parse_move(token) for token in text.split()]


def format_moves(moves: Iterable[Move]) -> str:
    return " ".join(str(m) for m in moves)


def invert(moves: Iterable[Move]) -> list[Move]:
    return [m.inverse() for m in reversed(list(moves))]


def simplify(moves: Iterable[Move]) -> list[Move]:
    """Merge neighbouring turns of the same layers and drop turns that cancel out.

    Only identical layers merge. R and L never merge, and Rw never merges with R.
    """
    out: list[Move] = []
    for move in moves:
        if out and out[-1]._key() == move._key():
            previous = out.pop()
            total = (previous.amount + move.amount) % 4
            if total:
                out.append(Move(move.base, total, move.depth, move.wide))
        else:
            out.append(move)
    return out
