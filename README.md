# Minimum Spanning Tree Blitz: Fastest Solver Wins

[![make.fun · u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![rank](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/udinudin893/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/rank.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
[![reward](https://make.fun/badge/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/udinudin893/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa/reward.svg)](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)

Entry for the [make.fun](https://make.fun/bounty/u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa)
bounty `u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`
($2 pot, deadline 2026-12-16T01:00:00Z).

## Task

`main.py` (Python 3.13, standard library only, no network) runs once per
test. It reads the graph from the only file in `/input/<id>.in` and writes
the answer to `/output/<id>.out`.

Input: first line `n m`, then `m` lines `u v w` describing undirected edges
over vertices `0..n-1`, with `1 <= n <= 50000`, `0 <= m <= 100000` and
`0 <= w < 2^62`. Loops and parallel edges occur; equal weights are common.

Output: one line with the exact total weight of a minimum spanning tree
(which can exceed 2^63), or `-1` if the graph is disconnected. `n = 1`
answers `0`. Among entries passing all hidden tests, the least CPU time
wins, so the implementation is optimised for speed while staying exact.

## Algorithm

Kruskal's algorithm, with every hot step pushed into C-level operations:

- **Parsing:** `map(int, data.split())` converts all integers in C.
- **Edge construction:** `list(zip(it, it, it))` over the shared integer
  iterator builds `(u, v, w)` tuples in C — no per-edge Python loop.
- **Sorting:** `edges.sort(key=itemgetter(2))` sorts by weight comparing
  plain ints, avoiding tuple-comparison cascades (decisive when many
  weights are equal, e.g. weights in 1..3).
- **Union-find:** path halving plus union by size, inlined in the edge
  loop; the scan stops as soon as `n - 1` edges are taken.
- **Dense graphs** (`m > 16*n`): only a small prefix of the weight order
  is ever examined, so edges are heapified (`heapq`, imported only on
  this path) and popped in weight order instead of being fully sorted.
- **Trivial cases:** the header is read first; `n <= 1` answers `0` and
  `m < n - 1` answers `-1` without reading the rest of the file.
- **Exactness:** weights and the running total are Python ints, so totals
  up to ~9.1e22 (far beyond float53 or int64) stay exact. Loops need no
  special case — both endpoints find the same root — and parallel edges
  are naturally considered in weight order.

When `/input` does not exist, the program falls back to reading the graph
from stdin and writing the answer to stdout, which is how it is tested
locally. The graded path always uses `/input` → `/output`.

## Local use

```sh
printf '3 3\n0 1 5\n1 2 7\n0 2 20\n' | python3 main.py   # -> 12
```

See `BUILD-BRIEF.md` for the variant benchmarks and correctness testing
behind these choices.
