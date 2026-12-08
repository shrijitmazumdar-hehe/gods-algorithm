"""Checks that catch scans which cannot be real cubes."""

from __future__ import annotations

import numpy as np
from numpy.typing import NDArray

from gods_algorithm.core.geometry import (
    FACES,
    centre_stickers,
    corner_groups,
    edge_groups,
    sticker_index,
)

_OPPOSITE = {0: 3, 3: 0, 1: 4, 4: 1, 2: 5, 5: 2}
_U, _D = 0, 3


def _parity(perm: list[int]) -> int:
    """0 for an even permutation, 1 for an odd one."""
    seen = [False] * len(perm)
    cycles = 0
    for start in range(len(perm)):
        if not seen[start]:
            cycles += 1
            i = start
            while not seen[i]:
                seen[i] = True
                i = perm[i]
    return (len(perm) - cycles) % 2


def _relabel_by_centres(n: int, state: NDArray[np.int8]) -> list[int] | str:
    """On a 3x3 the centres define which colour is which face. Returns the relabelled
    stickers, or an error message if the centres are not six different colours."""
    centres = [int(state[sticker_index(n, face, 1, 1)]) for face in range(6)]
    if len(set(centres)) != 6:
        return "the six centre stickers are not six different colours"
    face_of_colour = {colour: face for face, colour in enumerate(centres)}
    return [face_of_colour[int(v)] for v in state]


def validate_state(n: int, state: NDArray[np.int8]) -> list[str]:
    problems: list[str] = []
    values = [int(v) for v in state]

    for colour in range(6):
        count = values.count(colour)
        if count != n * n:
            problems.append(f"colour count: {FACES[colour]} appears {count} times, not {n * n}")
    if problems:
        return problems

    if n == 3:
        relabelled = _relabel_by_centres(n, state)
        if isinstance(relabelled, str):
            return [relabelled]
        values = relabelled

    corners = corner_groups(n)
    corner_sets = [frozenset(values[i] for i in group) for group in corners]
    solved_sets = [frozenset(i // (n * n) for i in group) for group in corners]
    corners_ok = True
    for slot, colours in enumerate(corner_sets):
        wrong = len(colours) != 3 or any(_OPPOSITE[c] in colours for c in colours)
        if wrong:
            corners_ok = False
            problems.append(f"corner {slot}: colours {sorted(FACES[c] for c in colours)} "
                            "cannot belong to one corner piece")
    if corners_ok and len(set(corner_sets)) != 8:
        corners_ok = False
        problems.append("corner pieces: at least one corner appears twice")

    if n == 4 or n == 5:
        problems += _check_big_cube(n, values)
    if n not in (2, 3):
        return problems

    twist_sum = 0
    if corners_ok:
        for group in corners:
            for position, sticker in enumerate(group):
                if values[sticker] in (_U, _D):
                    twist_sum += position
                    break
        if twist_sum % 3:
            problems.append("corner twist: the twists do not add up to a multiple of 3")
    if n == 2:
        return problems

    # 3x3 edges
    edges = edge_groups(3)
    edge_sets = [frozenset(values[i] for i in pair) for pair in edges]
    solved_edge_sets = [frozenset(i // 9 for i in pair) for pair in edges]
    edges_ok = True
    for slot, colours in enumerate(edge_sets):
        if len(colours) != 2 or any(_OPPOSITE[c] in colours for c in colours):
            edges_ok = False
            problems.append(f"edge {slot}: colours {sorted(FACES[c] for c in colours)} "
                            "cannot belong to one edge piece")
    if edges_ok and len(set(edge_sets)) != 12:
        edges_ok = False
        problems.append("edge pieces: at least one edge appears twice")

    flip_sum = 0
    if edges_ok:
        for pair in edges:
            piece = {values[i] for i in pair}
            key = next((c for c in piece if c in (_U, _D)), None)
            if key is None:
                key = next(c for c in piece if c in (2, 5))
            if values[pair[0]] != key:
                flip_sum += 1
        if flip_sum % 2:
            problems.append("edge flip: the flips do not add up to an even number")

    if corners_ok and edges_ok:
        corner_perm = [solved_sets.index(s) for s in corner_sets]
        edge_perm = [solved_edge_sets.index(s) for s in edge_sets]
        if _parity(corner_perm) != _parity(edge_perm):
            problems.append("parity: corner and edge permutations have different parity")
    return problems


def _check_big_cube(n: int, values: list[int]) -> list[str]:
    """4x4 and 5x5: real corners (checked by the caller), consistent edges, centre counts."""
    problems: list[str] = []
    counts: dict[frozenset[int], int] = {}
    for pair in edge_groups(n):
        colours = frozenset(values[i] for i in pair)
        if len(colours) != 2 or any(_OPPOSITE[c] in colours for c in colours):
            problems.append(f"edge: colours {sorted(FACES[c] for c in colours)} "
                            "cannot belong to one edge piece")
        else:
            counts[colours] = counts.get(colours, 0) + 1
    if not problems:
        for colours, count in counts.items():
            if count != n - 2:
                problems.append(f"edge pairs: {sorted(FACES[c] for c in colours)} appears "
                                f"{count} times, not {n - 2}")
    centres = [values[i] for i in centre_stickers(n)]
    for colour in range(6):
        if centres.count(colour) != (n - 2) ** 2:
            problems.append(f"centre count: {FACES[colour]} appears {centres.count(colour)} "
                            f"times in the centres, not {(n - 2) ** 2}")
    return problems
