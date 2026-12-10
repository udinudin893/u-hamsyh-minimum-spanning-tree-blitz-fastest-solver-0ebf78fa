"""Minimum Spanning Tree Blitz: fastest exact solver.

Reads the single graph file in /input/<id>.in and writes the exact MST
total weight (or -1 if disconnected) to /output/<id>.out.
Falls back to stdin/stdout when /input does not exist (local testing).

Algorithm: Kruskal.  All integers are parsed at C level
(map(int, data.split())) and edges are built with a C-level
zip(it, it, it), then sorted by weight with itemgetter(2) so the sort
compares plain ints instead of tuples.  Union-find uses path halving
plus union by size, and stops as soon as n-1 edges are taken.

For dense graphs (m > 16*n) only a small prefix of the sorted edge
order is ever examined, so that path heapifies the edges instead of
sorting them and pops edges in weight order until the tree is done.

Weights are Python ints throughout, so totals far beyond 2**63 stay
exact.  Loops and parallel edges need no special handling: a loop's
endpoints always find the same root, and parallel edges are simply
considered in weight order.
"""

import os
import sys
from operator import itemgetter


def solve(data, n, m):
    """Return the exact MST total weight of the graph in `data`, or -1."""
    if n <= 1:
        return 0
    if m < n - 1:
        return -1

    it = map(int, data.split())
    next(it)  # n, already known
    next(it)  # m, already known

    parent = list(range(n))
    size = [1] * n
    total = 0
    taken = 0
    need = n - 1

    if m > 16 * n:
        # Dense graph: heapify + pop in weight order; the tree is
        # normally completed after examining only a few edges.
        from heapq import heapify, heappop

        edges = [(w, u, v) for u, v, w in zip(it, it, it)]
        heapify(edges)
        pop = heappop
        while edges:
            w, u, v = pop(edges)
            ru = u
            while parent[ru] != ru:
                parent[ru] = parent[parent[ru]]
                ru = parent[ru]
            rv = v
            while parent[rv] != rv:
                parent[rv] = parent[parent[rv]]
                rv = parent[rv]
            if ru != rv:
                if size[ru] < size[rv]:
                    ru, rv = rv, ru
                parent[rv] = ru
                size[ru] += size[rv]
                total += w
                taken += 1
                if taken == need:
                    return total
        return -1

    edges = list(zip(it, it, it))  # (u, v, w) tuples, built in C
    edges.sort(key=itemgetter(2))

    for u, v, w in edges:
        ru = u
        while parent[ru] != ru:
            parent[ru] = parent[parent[ru]]
            ru = parent[ru]
        rv = v
        while parent[rv] != rv:
            parent[rv] = parent[parent[rv]]
            rv = parent[rv]
        if ru != rv:
            if size[ru] < size[rv]:
                ru, rv = rv, ru
            parent[rv] = ru
            size[ru] += size[rv]
            total += w
            taken += 1
            if taken == need:
                return total
    return -1


def main():
    try:
        names = os.listdir("/input")
    except OSError:
        names = None

    if not names:
        # Local-testing fallback: read the graph from stdin.
        data = sys.stdin.buffer.read()
        head = data.split(None, 2)
        if len(head) < 2:
            sys.stdout.write("-1\n")
            return
        sys.stdout.write(str(solve(data, int(head[0]), int(head[1]))) + "\n")
        return

    name = names[0]
    for candidate in names:
        if candidate.endswith(".in"):
            name = candidate
            break
    stem = name[:-3] if name.endswith(".in") else os.path.splitext(name)[0]

    with open("/input/" + name, "rb") as f:
        # The header ("n m\n", at most 13 bytes under the spec) fits in
        # the first chunk, so trivial cases never read the whole file.
        head = f.read(64).split()
        n = int(head[0])
        m = int(head[1]) if len(head) > 1 else 0
        if n <= 1:
            answer = 0
        elif m < n - 1:
            answer = -1
        else:
            f.seek(0)
            answer = solve(f.read(), n, m)

    out_path = "/output/" + stem + ".out"
    try:
        with open(out_path, "w") as f:
            f.write(str(answer) + "\n")
    except OSError:
        os.makedirs("/output", exist_ok=True)
        with open(out_path, "w") as f:
            f.write(str(answer) + "\n")


if __name__ == "__main__":
    main()
