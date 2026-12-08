# Conventions

Every module depends on these. Change them only on purpose, and update the tests that pin them.

## Faces and colours

Face order is `U R F D L B`, index 0 to 5. This matches the input order of the `kociemba` library.

| Face | Index | Colour |
|---|---|---|
| U | 0 | white |
| R | 1 | red |
| F | 2 | green |
| D | 3 | yellow |
| L | 4 | orange |
| B | 5 | blue |

## State

A cube of size N is a flat array of `6 * N * N` stickers.

    index = face_index * N * N + row * N + col

Each face is read row by row, left to right, top to bottom, as seen when looking straight at
that face, using the standard unfolded net:

            U
          L F R B
            D

So U is seen with B at its top edge and F at its bottom edge. D is seen with F at its top edge.
L, F, R and B are seen with U at their top edge.

A sticker's value is the index of the face it belongs to when the cube is solved. A solved
cube has `0` repeated N*N times, then `1` repeated N*N times, and so on. Colours are a
separate display mapping.

## Cube geometry

Internally each cubie has integer coordinates `(x, y, z)` from `0` to `N-1`.
x grows to the right (toward R), y grows upward (toward U), z grows toward the viewer (toward F).

## Notation

| Written | Meaning |
|---|---|
| `R`, `U`, `F`, `D`, `L`, `B` | turn the outer layer of that face a quarter turn clockwise, seen from that face |
| `R'` | quarter turn counter-clockwise |
| `R2` | half turn (`R2'` is read as the same thing) |
| `Rw` | the two outer layers on the R side |
| `3Rw` | the three outer layers on the R side |
| `2R` | only the second layer from R |
| `3R` | only the third layer from R |
| `x`, `y`, `z` | rotate the whole cube like R, U, F respectively |

A digit before the face letter is a layer number, or a layer count when `w` follows.
A digit after the face letter is a half turn. So `2R2` is "the second layer from R, turned 180
degrees" and `3Rw2` is "the three outer layers on the R side, turned 180 degrees".

`Rw` with no digit means two layers, and `2Rw` is accepted as the same move. `1Rw` and `0R` are
rejected. A layer number above the cube size is rejected when the move is applied.

## What "solved" means

`is_solved()` is true when every face is a single colour, whichever way the cube is oriented.
A cube after `x` is still solved. To compare against the exact starting layout, compare
states with `==`.
