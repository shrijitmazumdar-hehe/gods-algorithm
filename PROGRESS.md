# Progress

## Decisions

- Conventions as in `docs/conventions.md` (face order URFDLB, standard Western colours, flat
  `6*N*N` array). Confirmed by the human as the defaults.
- License: MIT. Easy to swap before v1.0.0.
- Code is delivered as files from a chat session, not through Claude Code.
- Runtime dependency is numpy only. `opencv-python` and `kociemba` get added in the phases
  that use them.
- Digit before the face letter is a layer number (or a layer count with `w`); digit after is a
  half turn. `2R2` is the second layer, turned 180 degrees.
- Property-style tests use seeded `random` for now. Hypothesis is listed as a dev dependency
  and can replace them later.

## Phase 0: skeleton (done, CI not yet run)

`pyproject.toml`, MIT license, README stub, `CLAUDE.md`, `.github/workflows/ci.yml`, one smoke
test. The workflow has not run on GitHub yet, because the repo has not been pushed.

## Phase 1: cube model and notation (done, checked locally)

- `core/geometry.py`: sticker positions, corner and edge groupings.
- `core/notation.py`: parse, print, invert, simplify.
- `core/cube.py`: `NxNCube(n)` for n = 2 to 5 with `apply_move`, `apply_moves`, `scramble`,
  `is_solved`, `validate`, facelet-string conversion for the 3x3.
- `core/validator.py`: colour counts for all sizes; corner twist for 2x2 and 3x3; edge flip and
  permutation parity for 3x3; real corners, edge pairs and centre counts for 4x4 and 5x5.

Local result: 178 tests passed. The runner was a small stand-in for pytest, because the
build sandbox had no network. Not yet run: real pytest, ruff, mypy. Run them first on your
machine and fix anything they report before starting Phase 2.

One independent check passes: the scramble and solution from the kociemba README, which only
comes out solved if face order, indexing and move directions all match that library.
Changing the rotation direction on purpose made that test and two others fail.

## Next

Phase 2: 3x3 solver through `kociemba`. Not started.
