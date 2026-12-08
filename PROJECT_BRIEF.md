# God's Algorithm: Project Brief (read this first)

> Purpose of this file: give an AI coding assistant the complete context of the project in one read. Read it fully before writing any code. Sections marked **[DEFAULT]** are proposed conventions that are binding until the human changes them. Sections marked **[OPEN]** are unresolved and must be asked about, not assumed.

---

## 1. One-paragraph summary

God's Algorithm is an open-source Rubik's cube solving engine. The user shows each face of a scrambled cube to a webcam; the engine reads the stickers, validates that the cube is physically possible, computes a short solution, and then presents the solution **one move at a time** with next/back/replay. It supports **2x2, 3x3, 4x4 and 5x5** cubes, with **Pyraminx as a stretch goal**. It is built in Python as a public, production-quality GitHub repository. A mobile or web app is the very last priority and only happens after v1.0.0 is stable.

The name comes from the cubing term "God's Algorithm": the shortest possible solution for any scramble (God's number is 20 for the 3x3, 11 for the 2x2).

---

## 2. Goals, targets and non-goals

### Goals
- Scan a physical cube with a camera, solve it, and guide the user step by step.
- Support 2x2, 3x3, 4x4, 5x5. Stretch: Pyraminx.
- Public GitHub repo at "GitHub level" quality: tests, CI, type checking, docs, demo, tagged release.

### Quality targets (must be measured, not claimed)
| Metric | Target | How measured |
|---|---|---|
| Sticker colour classification accuracy | over 99% | labelled photo benchmark |
| Full-scan success rate (all faces correct, no manual fix) | over 98% | labelled photo benchmark |
| Solver correctness | **100%** | applying every solution to its scramble must give a solved cube |

"98% accuracy" refers to the **vision** pipeline. Solver correctness is not a percentage: it is verified exactly on every solve.

### Non-goals (do NOT build unless the human explicitly changes scope)
- Non-cubic puzzles (Megaminx, Square-1, mirror cube, skewb, etc.). Only cube-shaped puzzles, plus Pyraminx as a stretch.
- NxN above 5x5.
- A mobile/web app, API server, or Rust/C++ rewrite, before v1.0.0.
- Provably optimal solving for 3x3, 4x4, 5x5 (see Honest Limits).

---

## 3. Honest limits (state these in the README; never overclaim)
- **3x3:** Kociemba two-phase gives near-optimal solutions (typically about 19 to 22 moves), not guaranteed shortest. Running the search longer can shorten them. An optional exhaustive "optimal mode" may come later.
- **2x2:** can be solved truly optimally (God's number 11, about 3.67 million states).
- **4x4 and 5x5:** solutions are "good", not provably shortest. Optimal solving is not computed for these cubes.
- **Camera accuracy depends on lighting.** Calibration, median sampling and a manual correction UI exist to manage this.

---

## 4. System pipeline

```
camera -> face detect/guide grid -> sticker sampling -> colour classify (calibrated)
      -> state builder -> validator -> solver -> move list -> step player
```

1. **Capture:** webcam frames with an on-screen guide grid (N x N overlay). The user lines the face up with the grid. Free-form cube detection is deliberately avoided because it is much less reliable.
2. **Sample:** for each sticker cell, take the **median colour of a small centre patch**, not the whole cell (avoids edges and glare).
3. **Calibrate:** the user shows the 6 centre stickers once; these become reference colours. This adapts to lighting and is the single biggest accuracy gain.
4. **Classify:** work in HSV or Lab colour space; assign each sticker to the nearest calibrated reference colour. k-means is a fallback.
5. **Build state:** fixed scan order with orientation prompts so a rotated face cannot silently corrupt the state.
6. **Validate:** reject impossible cubes (see Section 7). On failure, ask for a rescan or let the user tap a sticker to correct it.
7. **Solve:** call the solver for the cube size.
8. **Guide:** show moves one at a time (move name, small diagram, next/back/replay) with a "thinking" indicator while solving.

---

## 5. Conventions **[DEFAULT]**

These must be written into `docs/conventions.md` and never changed casually, because every module depends on them.

- **Face order:** `U R F D L B` (this matches the `kociemba` library's input order).
- **Colour scheme (standard Western):** U = white, R = red, F = green, D = yellow, L = orange, B = blue.
- **State:** a flat array of `6 * N * N` stickers. Index = `face_index * N*N + row * N + col`, each face read row by row, left to right, top to bottom, as viewed looking at that face (with the standard unfolded-net orientation: U with B above, F below; L, F, R, B in a row; D below F).
- **Sticker values:** the face the sticker belongs to when solved (so a solved cube has `0` x N^2, `1` x N^2, ..., `5` x N^2). Colours are a separate display mapping.
- **Cube size:** `NxNCube(n)` for n in {2, 3, 4, 5}.
- **Notation:**
  - Face turns: `U D L R F B`, with `'` (counter-clockwise) and `2` (half turn).
  - Wide moves: `Rw` turns the two outer layers on the R side. On 5x5, `3Rw` turns the three outer layers.
  - Inner slice moves: `2R` turns only the second layer from the R face; `3R` only the third.
  - Whole-cube rotations: `x y z` with `'` and `2`.
  - The parser must accept all of the above and expose inverse and simplification helpers.

**[OPEN]** If the human prefers different face order, indexing or colours, ask before coding and update `docs/conventions.md`.

---

## 6. Solving methods per puzzle

| Puzzle | Method | Notes |
|---|---|---|
| 3x3 | Kociemba two-phase (IDA\* with pruning tables) | Use the `kociemba` PyPI library first (input is a 54-char string in `URFDLB` order where each char is the face letter of that sticker). Optional later: own implementation as a learning milestone. Support a time limit so the search can keep improving. |
| 2x2 | BFS or IDA\* over about 3.67 million states | Truly optimal; max 11 moves. Fix one corner to remove whole-cube rotation redundancy. |
| 4x4 | Reduction | 1) centres (each face gets a 2x2 centre block), 2) pair the 12 edges, 3) solve as a 3x3 via the 3x3 solver, 4) fix **parity** (OLL parity and PLL parity are 4x4-specific). |
| 5x5 | Reduction | 1) centres (3x3 blocks), 2) pair the edges (3 pieces per edge), 3) solve as a 3x3. No parity issues in the 3x3 stage, so it is conceptually easier than 4x4. |
| Pyraminx (stretch) | IDA\* | About 75 million states, solves in under a second. Solve the main puzzle first; tips are independent and fixed last (at most 4 extra moves). Needs its own model and a triangle scan mode. |

Everything from 3x3 up funnels into the 3x3 solver, so **the 3x3 solver and the cube model are the foundation**.

Output for large cubes must use wide and slice moves (`Rw`, `3Rw`, `2R`) and be translated into clear human-readable steps.

---

## 7. Validation rules (the vision accuracy booster)

Most scan errors create an impossible cube, so validation catches them.

- **Colour counts:** exactly N^2 stickers of each of the 6 colours.
- **3x3 (and the 3x3 stage of larger cubes):**
  - corner twist sum is divisible by 3,
  - edge flip sum is even,
  - permutation parity of corners equals permutation parity of edges,
  - each corner and edge piece appears exactly once and is a real piece (no impossible colour combos like two opposite colours on one corner).
- **2x2:** corner twist and piece validity (permutation parity is unconstrained).
- **4x4 and 5x5:** colour counts, valid corner pieces, consistent edge pieces (every edge colour pair exists the right number of times), and centre counts.
- On failure: report which check failed, ask for a rescan of the likely face, or open the manual sticker correction UI.

---

## 8. Repository layout **[DEFAULT]**

```
gods-algorithm/
├── src/gods_algorithm/
│   ├── core/        # NxNCube, moves, notation parser, validator
│   ├── solvers/     # two_by_two, three_by_three, reduction (4x4/5x5), later pyraminx
│   ├── vision/      # camera, face detect/guide grid, sampler, colour classifier, calibration
│   ├── pipeline/    # scan -> state -> validate -> solve -> steps
│   └── cli/         # scan, solve, step-by-step player
├── tests/
├── benchmarks/      # labelled photos + accuracy script
├── docs/            # conventions.md, architecture, usage
├── .github/workflows/ci.yml
├── CLAUDE.md        # behavioural rules (see Section 10)
├── PROJECT_BRIEF.md # this file
├── PROGRESS.md      # phases done + decisions made
├── README.md, LICENSE (MIT or Apache-2.0), pyproject.toml
```

Naming: GitHub repo `gods-algorithm`; Python package `gods_algorithm`; display name "God's Algorithm". Avoid the apostrophe in identifiers.

---

## 9. Tech stack
- Python 3.10+, `numpy` (cube state), `opencv-python` (vision), `kociemba` (3x3 baseline).
- Quality: `pytest`, `hypothesis` (property-based tests), `ruff`, `mypy`, `pre-commit`.
- CI: GitHub Actions running pytest, ruff and mypy on every push.
- Performance: profile (`cProfile`) before optimising; Numba or Rust only if the 4x4/5x5 search is too slow.
- Later (last priority): FastAPI wrapper, then a web or mobile front end.

---

## 10. Working rules for the AI (from the `coding-guidelines` skill / CLAUDE.md)

1. **Think before coding.** State assumptions explicitly. If there are multiple interpretations, present them. If something is unclear, stop and ask. Say so when a simpler approach exists.
2. **Simplicity first.** Minimum code that solves the problem. No speculative features, abstractions for single-use code, or unrequested configurability.
3. **Surgical changes.** Touch only what the task needs. Match existing style. Mention, do not delete, unrelated dead code. Remove only the orphans your own change created. The cube model is the foundation: change it only when a test demands it, then rerun the full suite.
4. **Goal-driven execution.** Turn every task into verifiable goals, tests first, with a short plan:
   `1. [step] -> verify: [check]`
5. **One phase at a time.** Do not start vision work before the cube model tests pass. Do not start 4x4/5x5 before 3x3 and the benchmark are done.
6. **Honesty.** Never claim optimality, accuracy, or speed that was not measured.

---

## 11. Roadmap with checks (each phase must pass its check before the next begins)

| Phase | Build | Check |
|---|---|---|
| 0 | Repo skeleton, `pyproject.toml`, license, README stub, `CLAUDE.md`, CI | CI green on an empty test |
| 1 | `NxNCube(n)` for n=2..5 (`apply_move`, `apply_moves`, `scramble`, `is_solved`, `validate`), notation parser, conventions doc | move then inverse = solved; four quarter turns = identity; scrambles stay valid; known sequences (e.g. `R U R' U'` x6) return to solved |
| 2 | 3x3 solver via `kociemba`, state conversion, time-limit option, CLI step player | 10,000 random scrambles: solution always yields solved (100%); record average length |
| 3 | 2x2 optimal solver | 100% solved; length never above 11 |
| 4 | Vision for 3x3: webcam, guide grid, median sampling, calibration, HSV/Lab classifier, state builder, validator, manual correction UI | meets Phase 5 targets |
| 5 | Accuracy benchmark: labelled photos across lighting, glare, cube brands/colour schemes; script reporting sticker accuracy, full-scan success, solver correctness, per-condition breakdown | over 99% sticker accuracy, over 98% full-scan success, 100% solver correctness; results in README |
| 6 | 4x4 and 5x5 reduction solvers; N x N vision grid; slice/wide move output | 100% solve on random scrambles; per-stage move counts; benchmark rerun for 4x4/5x5 |
| 7 | End-to-end pipeline: `gods-algorithm solve --camera`, size select, calibration, scan, validate, solve, step player | full run on a real cube of each size |
| 8 | Polish: README with demo GIF and honest limits, type hints everywhere, over 90% coverage on `core/` and `solvers/`, pre-commit, CONTRIBUTING, issue templates, changelog, tag v1.0.0, optional PyPI | release published |
| 9 (stretch) | Pyraminx model, IDA\* solver, triangle scan mode | 100% solved |
| 10 (last) | App: API layer + web/mobile front end | only after v1.0.0 is stable |

---

## 12. Risks and mitigations
1. **Lighting and glare break colour classification** -> calibration from centre stickers, median patch sampling, Lab/HSV, manual correction UI, benchmark across lighting.
2. **Wrong face orientation during scanning** -> fixed scan order, on-screen orientation prompts, validator.
3. **4x4/5x5 slow in pure Python** -> profile first; Numba/Rust only if needed.
4. **4x4 parity mistakes** -> dedicated parity tests with known parity scrambles.
5. **Scope creep** -> non-goals list in Section 2; nothing outside it before v1.0.0.
6. **Convention drift** (face order, indexing, notation) -> single `docs/conventions.md`, tested.

---

## 13. Current status
- Planning and blueprint complete. **No code written yet.** Code generation is starting from Phase 0.
- Decisions made so far: scope is 2x2 to 5x5 (Pyraminx stretch, app last); name is "God's Algorithm"; Python; flat sticker array state (default); `kociemba` library first for 3x3; coding-guidelines rules apply.

## 14. Open questions for the human
- Confirm the **[DEFAULT]** conventions (face order `URFDLB`, colour scheme, sticker indexing) or provide different ones.
- License: MIT or Apache-2.0?
- Will code be generated in chat or in Claude Code (affects how files are delivered)?
- Is a physical cube of each size (2x2, 3x3, 4x4, 5x5) available for real-world testing and for building the benchmark photo set?

---

## 15. How to start (first instruction for the AI)
Begin with **Phases 0 and 1** only. Before writing code: state your assumptions (conventions in Section 5), ask about anything in Section 14 that is unresolved, and give a short plan with a verify check per step. Write tests first. After each phase, report test results and update `PROGRESS.md`.
