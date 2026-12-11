#!/usr/bin/env python3
"""Fast exact minimum-spanning-tree solver.

Reads the single graph stored in /input/<id>.in and writes one integer to
/output/<id>.out: the total weight of the graph's minimum spanning tree, or
-1 when the graph is disconnected. A single isolated vertex answers 0.

Input layout: the first line holds n (vertices) and m (edges); each of the
next m lines holds u, v, w for one undirected edge, vertices numbered from
0, weights in 0 <= w < 2**62. Edges may repeat and may loop back on one
vertex; loops can never join a spanning tree and are skipped naturally.

Method: Kruskal's algorithm. All edges are sorted once by weight and then
scanned in that order, keeping an edge exactly when its ends sit in
different components. Components are tracked with a disjoint-set union
structure using path halving on lookup and union by size, both written
inline in the scan loop so the hot path stays tight. The scan stops as
soon as n - 1 edges have been kept, so a dense tail of heavy edges is
never walked. Parsing reads the whole file as bytes and converts every
number in one C-level pass.
"""

import os

INPUT_DIR = os.environ.get("MST_INPUT_DIR", "/input")
OUTPUT_DIR = os.environ.get("MST_OUTPUT_DIR", "/output")


def main() -> None:
    in_name = next(
        name for name in os.listdir(INPUT_DIR) if name.endswith(".in")
    )
    case_id = in_name[:-3]

    with open(os.path.join(INPUT_DIR, in_name), "rb") as handle:
        raw = handle.read()

    numbers = list(map(int, raw.split()))
    n = numbers[0]
    m = numbers[1]

    if n == 1:
        answer = 0
    elif m == 0:
        answer = -1
    else:
        # Flat triples (u, v, w) become (weight, u, v) so one plain sort
        # orders the edges by weight.
        edges = [
            (numbers[i + 2], numbers[i], numbers[i + 1])
            for i in range(2, 2 + 3 * m, 3)
        ]
        edges.sort()

        parent = list(range(n))
        size = [1] * n
        par = parent
        sz = size
        total = 0
        taken = 0
        need = n - 1

        for weight, u, v in edges:
            # Root of u, halving the path on the way up.
            while par[u] != u:
                par[u] = par[par[u]]
                u = par[u]
            # Root of v, same treatment.
            while par[v] != v:
                par[v] = par[par[v]]
                v = par[v]
            if u == v:
                continue
            # Attach the smaller tree under the larger one.
            if sz[u] < sz[v]:
                u, v = v, u
            par[v] = u
            sz[u] += sz[v]
            total += weight
            taken += 1
            if taken == need:
                break

        answer = total if taken == need else -1

    os.makedirs(OUTPUT_DIR, exist_ok=True)
    with open(os.path.join(OUTPUT_DIR, case_id + ".out"), "w") as handle:
        handle.write(str(answer))
        handle.write("\n")


if __name__ == "__main__":
    main()
