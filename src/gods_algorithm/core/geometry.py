"""Where every sticker sits in 3D. Everything else is built on this.

Cubie coordinates run from 0 to n-1: x toward R, y toward U, z toward F.
The layout of each face follows docs/conventions.md.
"""

from __future__ import annotations

from functools import cache

FACES = "URFDLB"
FACE_INDEX = {face: i for i, face in enumerate(FACES)}

Vec = tuple[int, int, int]

NORMALS: dict[str, Vec] = {
    "U": (0, 1, 0),
    "R": (1, 0, 0),
    "F": (0, 0, 1),
    "D": (0, -1, 0),
    "L": (-1, 0, 0),
    "B": (0, 0, -1),
}


def sticker_index(n: int, face: int, row: int, col: int) -> int:
    return face * n * n + row * n + col


def _cubie(n: int, face: str, row: int, col: int) -> Vec:
    """Cubie coordinates of the sticker at (row, col) of a face, read as in the unfolded net."""
    last = n - 1
    if face == "U":
        return (col, last, row)
    if face == "D":
        return (col, 0, last - row)
    if face == "F":
        return (col, last - row, last)
    if face == "B":
        return (last - col, last - row, 0)
    if face == "R":
        return (last, last - row, last - col)
    if face == "L":
        return (0, last - row, col)
    raise ValueError(face)


@cache
def sticker_table(n: int) -> tuple[tuple[Vec, Vec], ...]:
    """For each sticker index, its cubie coordinates and its outward normal."""
    table: list[tuple[Vec, Vec]] = []
    for face in FACES:
        for row in range(n):
            for col in range(n):
                table.append((_cubie(n, face, row, col), NORMALS[face]))
    return tuple(table)


@cache
def sticker_lookup(n: int) -> dict[tuple[Vec, Vec], int]:
    return {key: i for i, key in enumerate(sticker_table(n))}


def lookup_cubies(n: int) -> set[Vec]:
    return {cubie for cubie, _ in sticker_table(n)}


def _signs(n: int, cubie: Vec) -> Vec:
    """-1, 0 or +1 per axis: which side of the cube the cubie touches, 0 if neither."""
    last = n - 1
    x, y, z = (1 if c == last else -1 if c == 0 else 0 for c in cubie)
    return (x, y, z)


@cache
def corner_groups(n: int) -> tuple[tuple[int, int, int], ...]:
    """Sticker indices of each of the 8 corners.

    Each triple starts with the sticker on the U or D face, then continues clockwise as seen
    from outside the corner. The position of the triple in the result is the corner's slot.
    """
    last = n - 1
    groups: list[tuple[int, int, int]] = []
    lookup = sticker_lookup(n)
    for y in (last, 0):
        for z in (0, last):
            for x in (0, last):
                cubie = (x, y, z)
                sx, sy, sz = _signs(n, cubie)
                y_sticker = lookup[(cubie, (0, sy, 0))]
                x_sticker = lookup[(cubie, (sx, 0, 0))]
                z_sticker = lookup[(cubie, (0, 0, sz))]
                if sx * sy * sz > 0:
                    groups.append((y_sticker, x_sticker, z_sticker))
                else:
                    groups.append((y_sticker, z_sticker, x_sticker))
    return tuple(groups)


@cache
def edge_groups(n: int) -> tuple[tuple[int, int], ...]:
    """Sticker pairs of every edge piece (12 on a 3x3, 12 * (n - 2) on larger cubes).

    The first sticker of each pair is the "primary" one: the U/D sticker for edges in the top
    and bottom layers, and the F/B sticker for edges in the middle layer.
    """
    lookup = sticker_lookup(n)
    groups: list[tuple[int, int]] = []
    for cubie in sorted(lookup_cubies(n)):
        signs = _signs(n, cubie)
        if sum(1 for s in signs if s != 0) != 2:
            continue
        sx, sy, sz = signs
        stickers = {
            axis: lookup[(cubie, normal)]
            for axis, normal in (
                ("x", (sx, 0, 0)),
                ("y", (0, sy, 0)),
                ("z", (0, 0, sz)),
            )
            if normal != (0, 0, 0)
        }
        if "y" in stickers:
            other = "x" if "x" in stickers else "z"
            groups.append((stickers["y"], stickers[other]))
        else:
            groups.append((stickers["z"], stickers["x"]))
    return tuple(groups)


@cache
def centre_stickers(n: int) -> tuple[int, ...]:
    """Indices of stickers that sit on no corner and no edge."""
    out = []
    for i, (cubie, _) in enumerate(sticker_table(n)):
        if sum(1 for s in _signs(n, cubie) if s != 0) == 1:
            out.append(i)
    return tuple(out)
