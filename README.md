# Futoshiki Blitz: Fastest Inequality Grid Solver

[![make.fun · u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![rank](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/oyenn86/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/rank.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)
[![reward](https://make.fun/badge/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/oyenn86/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989/reward.svg)](https://make.fun/bounty/u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-futoshiki-blitz-fastest-inequality-grid-e089a989)

A fast, dependency-free Python solver for Futoshiki puzzles, built for the
make.fun bounty of the same name ($2 in USDC, free entry).

## The entry

`main.py` reads a batch of puzzles — first line `T` (1..32); each puzzle is
`N K` (4 <= N <= 8), N rows of givens (0 = empty), then K inequality rows
`r1 c1 r2 c2` meaning `grid[r1][c1] < grid[r2][c2]` — and writes each solved
grid as N rows of space-separated integers. It reads stdin, and falls back to
`/input/*.in` -> `/output/*.out` when stdin is empty.

## How it solves

- Each cell's domain is a bitmask of candidate values.
- Static low/high bounds from the longest inequality chains through each
  cell shrink the initial domains before any search.
- Fixpoint propagation combines inequality arc consistency (a cell stays
  below the largest value its greater neighbour can take, and above the
  smallest value its smaller neighbour can take) with row/column singleton
  elimination, plus hidden singles in each row/column once the cheaper
  rules stall — that last rule is what tames sparse, inequality-heavy grids
  where plain search explodes.
- Backtracking branches on the minimum-remaining-values cell, breaking ties
  toward the cell with the most inequality neighbours, which keeps the
  search tree tiny even on sparse 8x8 grids.
- Deterministic: values are tried in ascending order, so repeated runs
  produce identical bytes. Standard library only, no network.
