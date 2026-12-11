# 64-Maze Blitz: Fastest Python Solver Wins

[![make.fun bounty](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![rank](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/fikrichn/64-maze-blitz/rank.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
[![reward](https://make.fun/badge/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142/fikrichn/64-maze-blitz/reward.svg)](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)

An exact shortest-path maze solver in a single Python 3.13 program,
standard library only, written for the
[make.fun bounty](https://make.fun/bounty/u-bryanphan-64-maze-blitz-fastest-python-solver-wins-c2420142)
"64-Maze Blitz: Fastest Python Solver Wins".

## What it does

`main.py` reads a batch of mazes from `/input/<id>.in` and writes one
answer per maze to `/output/<id>.out` (the program/v1 harness contract:
standard input is closed and standard output is not read). Input format:
first line `T`, then per maze a line `R C` followed by `R` lines of `C`
characters (`.` open, `#` wall, `S` start, `E` exit). Each output line is
the minimum number of 4-directional steps from `S` to `E`, or `-1` when
`E` is unreachable — always the exact optimum, never an approximation.
With no `/input` mount it falls back to stdin/stdout, so the listing's
free-sample check also passes.

## How it stays fast and exact

Two exact bidirectional breadth-first searches, picked per maze by how
open the grid is:

- **Open grids** become one big-integer bitboard: one bit per cell, rows
  joined by a wall bit so left/right shifts never wrap into the next row.
  A BFS layer is a handful of whole-grid shifts and ANDs executed in C,
  alternating one layer from each end. The first layer that lands on the
  other side's frontier closes a shortest path, and a walled-off pocket
  is exhausted from its own side instead of flooding the open grid.
- **Corridor mazes** (serpentine, perfect, spiral — under 55% open
  cells) have frontiers of a cell or two, where whole-grid shifts waste
  their width. Those run a flat cell BFS over the padded grid bytes,
  expanding the smaller frontier and taking the best meeting candidate
  over the whole layer, which walks each corridor cell once.

Parsing is one `bytes.split()`, one `bytes.join`, and one C-level
`bytes.translate` + base-2 `int` conversion per maze.

## Verification

- All 3 public examples from the kit match byte-for-byte, including the
  40-maze practice test (about 212,000 cells), which solves in roughly
  8 ms locally.
- 420 randomized mazes (small, large, sparse, dense, corridor-like)
  checked against an independent deque BFS: all answers match.
- Synthetic worst cases stay far inside the 0.75 s cap: 39 serpentine
  corridors, 19 open 100×100 grids, 26 walled-off-pocket mazes, and
  perfect mazes all solve in tens of milliseconds locally.

## License

MIT — see `LICENSE`.
