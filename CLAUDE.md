# Working rules for AI assistants

Read `PROJECT_BRIEF.md` before changing anything.

1. Think before coding. State assumptions. If something is unclear, ask.
2. Keep it simple. Write the minimum that solves the problem. No speculative features.
3. Make surgical changes. Touch only what the task needs and match the existing style.
   The cube model is the foundation: change it only when a test demands it, then rerun
   the full suite.
4. Work toward checks you can run. Write the test first, then the code, and give a short
   plan in the form `1. [step] -> verify: [check]`.
5. One phase at a time. No vision work before the cube model tests pass. No 4x4 or 5x5
   solving before the 3x3 solver and the benchmark are done.
6. Never claim optimality, accuracy or speed that was not measured.
7. Conventions live in `docs/conventions.md`. Do not change them casually.
