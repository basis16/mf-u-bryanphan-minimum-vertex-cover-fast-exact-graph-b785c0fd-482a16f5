"""Tests: brute-force comparison on small graphs + structural cases.

Run: python3 test_solver.py
"""
import itertools
import random

from main import solve_data, solve_one


def brute(n, edges):
    for k in range(n + 1):
        for cover in itertools.combinations(range(n), k):
            s = set(cover)
            if all(u in s or v in s for u, v in edges):
                return k
    return n


def adj_of(n, edges):
    adj = [0] * n
    for u, v in edges:
        adj[u] |= 1 << v
        adj[v] |= 1 << u
    return adj


def check(n, edges):
    expected = brute(n, edges)
    got = solve_one(adj_of(n, edges))
    assert got == expected, (n, edges, expected, got)


def main():
    rng = random.Random(20261214)
    count = 0
    # Random graphs, many densities, with duplicate/reversed edges allowed.
    for n in range(1, 17):
        for p in (0.0, 0.1, 0.25, 0.5, 0.75, 0.9, 1.0):
            for _ in range(12):
                edges = [
                    (u, v)
                    for u in range(n)
                    for v in range(u + 1, n)
                    if rng.random() < p
                ]
                # Sprinkle duplicates / reversed copies.
                edges += [(v, u) for u, v in edges[:3]]
                check(n, edges)
                count += 1
    # Structural cases.
    check(1, [])
    check(40, [])  # empty
    check(16, [(u, v) for u in range(16) for v in range(u + 1, 16)])  # K16
    check(16, [(i, i + 1) for i in range(15)])  # path
    check(16, [(i, (i + 1) % 16) for i in range(16)])  # cycle
    check(16, [(u, v) for u in range(8) for v in range(8, 16)])  # K8,8
    check(15, [(i, (i + 1) % 15) for i in range(15)])  # odd cycle
    count += 7
    # Batch format through solve_data.
    data = b"3\n5 5\n0 1\n1 2\n2 3\n3 4\n4 0\n4 6\n0 1\n0 2\n0 3\n1 2\n1 3\n2 3\n4 3\n0 1\n1 2\n2 3\n"
    assert solve_data(data) == b"3\n3\n2\n"
    assert solve_data(b"2\n1 0\n40 0\n") == b"0\n0\n"
    print(f"OK: {count} brute-force graphs + batch format checks")


if __name__ == "__main__":
    main()
