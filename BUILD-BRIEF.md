# Build brief

Competition: `u-hamsyh-minimum-spanning-tree-blitz-fastest-solver-0ebf78fa`
"Minimum Spanning Tree Blitz: Fastest Solver Wins", pot $2, free entry,
deadline 2026-12-16T01:00:00Z. Written from scratch from the competition
brief; no existing entry code was read.

## Spec recap

- `main.py` at repo root, Python 3.13, stdlib only, no network.
- One run per test: read `/input/<id>.in` (only file in `/input`), write
  `/output/<id>.out`. stdin closed, stdout ignored.
- `n` up to 50,000, `m` up to 100,000, weights `0 <= w < 2^62`; loops,
  parallel edges and equal weights occur.
- Output the exact MST total (can exceed 2^63, up to ~9.1e22), or `-1`
  if disconnected; `n = 1` → `0`. Must pass all 8 hidden tests; least
  CPU time among passers wins. Repo at most 1 MiB; deterministic.

## Design choices (measured, not assumed)

Variants benchmarked in-process (best of 7–9 runs, local Python 3.12 on a
shared-CPU VM, so absolute numbers are pessimistic vs the grader; the
ranking is what matters). Synthetic shapes mimic the hidden tests.

| shape | tuples `(w,u,v)` + sort | packed ints + sort | `zip` + `sort(key=itemgetter(2))` |
|---|---|---|---|
| 50k v / 100k e, weights < 2^62 | 214.8 ms | 196.3 ms | **163.5 ms** |
| 27,720 v / 87,120 e, weights 1–3 | 151.3 ms | 111.1 ms | **81.4 ms** |
| dense 390 v complete + extras (~80k e) | 116.7 ms | 92.7 ms | 98.2 ms |
| chain 49,800 v (~60k e) | 122.5 ms | 100.5 ms | **99.9 ms** |
| star 39,600 v (~60k e) | 110.1 ms | 91.0 ms | 95.2 ms |
| disconnected, two components 49,800 v | 139.7 ms | 116.7 ms | **114.4 ms** |
| loops + parallel, weights 2^53..2^54 | 142.8 ms | 119.0 ms | **116.1 ms** |

Why `zip` + key-sort wins: edge tuples are built entirely in C
(`list(zip(it, it, it))` over the shared `map(int, data.split())`
iterator), and the sort compares plain weight ints instead of tuples —
with weights in 1..3 a tuple sort cascades into `u`/`v` comparisons on
almost every compare, which is where the 151 ms → 81 ms gap comes from.
Packed single ints (`w<<32 | u<<16 | v`) sort well but building them
costs a Python-level list comprehension over every edge.

Dense exception: for the 390-vertex complete graph only ~1,373 of 80,000
edges are examined before the tree completes, so heapify + pop-in-order
(71.5 ms) beats any full sort. The solver therefore heapifies when
`m > 16*n` (all other shapes have `m/n <= ~3.2`) and imports `heapq`
only on that path, so other tests pay no import cost. Heap-everywhere
was measured and rejected: it loses badly when most edges are examined
(e.g. small-weights shape 181 ms vs 78.6 ms).

Other micro-decisions, each A/B measured:

- Union-find: path halving + union by size. Full path compression,
  no-compression, and no-size variants were all within noise or worse
  (no-size was clearly worse on the small-weights shape: 101 ms vs
  82 ms). Kept halving + size.
- An explicit `if u == v: continue` loop check did not help even on the
  loops-heavy shape (min 117.0 ms vs 115.0 ms plain, interleaved A/B);
  loops fall out of union-find naturally. Dropped.
- Filtering loops during edge construction, slicing a materialised int
  list into strides, and regex-based parsing were all slower.
- Header-first read: `n <= 1` → `0` and `m < n - 1` → `-1` are answered
  from the first 64 bytes without reading the rest of the file.
- Imports kept to `os`, `sys`, `operator.itemgetter` (plus conditional
  `heapq`); startup measured indistinguishable from bare interpreter.

## Correctness

3,309 cases, all passing, against an independent Prim implementation
(and brute-force enumeration for small graphs):

- 8 fixed edge cases (n=1, m=0, loops only, zero weights, parallel
  edges, weights at 2^62−1, disconnected).
- 3,000 random graphs (n ∈ {1..200}) across weight regimes: 0–3, 0–10,
  full < 2^62, 2^53..2^54, {0, 1, 2^53, 2^53+1, 2^62−2, 2^62−1},
  all-zero, all-equal — loops and parallel edges included.
- 300 structured graphs: dense (heap path), two-component disconnected,
  chain + extras, star + loops.
- Exactness at scale: 50,000-vertex chain with every weight 2^62−1,
  total `(n−1)·(2^62−1)` verified exactly.

The `/input` → `/output` path was exercised end-to-end in a mount
namespace (dense case, `n=1`, and `m<n−1` early exits), and the stdin
fallback plus `env -i` clean-environment runs were verified.

## End-to-end timings (local, wall incl. startup, best of 5, stdin path)

| shape | best wall |
|---|---|
| dense 390 v / 80k e | 115 ms |
| small weights 27,720 v / 87,120 e | 126 ms |
| star 39,600 v / 60k e | 127 ms |
| chain 49,800 v / 60k e | 144 ms |
| zeros + near-2^62 giants 30k v / 80k e | 145 ms |
| isolated vertex (disconnected) 40k v / 70k e | 164 ms |
| loops + parallel 20k v / 80k e | 173 ms |
| two components (disconnected) 49,800 v / 70k e | 180 ms |
| max size 50k v / 100k e, weights < 2^62 | 234 ms |

All comfortably inside the 1.05–1.28 s per-test cap even on this slower
shared-CPU VM under Python 3.12 (grader runs 3.13).

Parent verification (11 Dec 2026): all 7 kit public examples (ex1–ex6 and
the p1 practice test) reproduce their reference outputs exactly under
`env -i /usr/bin/python3 main.py`, including the >2^63 answer in ex5 and
the practice answer 16852277187083699135348.
