[![make.fun · u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![rank](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/basis16/mf-u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd-482a16f5/rank.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)
[![reward](https://make.fun/badge/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd/basis16/mf-u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd-482a16f5/reward.svg)](https://make.fun/bounty/u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-minimum-vertex-cover-fast-exact-graph-b785c0fd)

# Minimum Vertex Cover — fast exact solver

Exact minimum vertex cover for batches of up to 64 graphs with up to 40
vertices each, in pure Python 3.13 standard library (no dependencies, no
network).

## Algorithm

- The batch is parsed in one pass with `map(int, data.split())`; each graph
  becomes a list of adjacency bitmasks (Python ints), so duplicate or
  reversed edges deduplicate automatically through bitwise OR.
- Minimum vertex cover = (non-isolated vertices) − (maximum independent
  set size), so the solver computes a maximum independent set (MIS).
- Reductions first, applied repeatedly: isolated vertices go straight
  into the independent set, and a leaf is taken into the independent set
  while its sole neighbour is removed (for any leaf, some maximum
  independent set contains that leaf, so this never changes the optimum).
  If what remains is disconnected, it is split into connected components
  whose MIS sizes simply add up, and each component is solved separately.
- Each remaining component (connected, minimum degree ≥ 2) is solved
  exactly as a maximum clique problem on the complement graph — an
  independent set in the original is a clique in the complement — with a
  Tomita-style bitset branch and bound. Greedy colouring of the candidate
  set assigns each candidate a colour number that bounds how large a
  clique through it can still grow; candidates are tried in reverse
  colour order, and a branch is pruned as soon as the current clique size
  plus that bound cannot beat the best clique found so far. A few greedy
  clique passes seed that lower bound before the search starts. Vertices
  are relabelled by ascending original degree (= descending complement
  degree) so colouring meets the complement's high-degree vertices first,
  which tightens the colour bound.
- Identical graphs inside one batch are answered from a small cache keyed
  by the adjacency-mask tuple.

## Running

Grading mode (default): the program reads the single `<id>.in` file in
`/input/` and writes `/output/<id>.out`, creating `/output` if needed.

```sh
python3 -P -s main.py
```

Local use: pass an input path (and optionally an output path), or pipe via
stdin when `/input` is absent.

```sh
python3 -P -s main.py input.in output.out
python3 -P -s main.py < input.in
```

Input format: first line `T`, then per graph a line `N M` followed by `M`
lines `u v`. Output: one integer per line, the minimum vertex cover size
of each graph in order.

## Testing

```sh
python3 test_solver.py
```

`test_solver.py` compares the solver against brute-force enumeration on
1,351 graphs in total: random graphs with N ≤ 16 across densities 0–1
(including duplicate/reversed edges), structural cases (empty, complete,
path, cycle, odd cycle, complete bipartite), and batch-format checks
through `solve_data`. All 1,351 agreed with brute force in local runs.
The three kit examples (`ex1-brief`, `ex2-edges`, `p1-practice`) were
also run through `main.py` and matched their reference outputs
byte-exact (`cmp` clean).

## Performance notes

- Bitmask adjacency keeps every set operation a single big-int operation
  for N ≤ 40; the hot loop avoids classes and attribute lookups.
- Leaf/component reductions collapse sparse and disconnected instances
  before branch and bound ever runs; the colouring bound keeps dense
  instances small because the complement clique is then tiny.
- Locally (CPython 3.12), a full batch of 64 random N=40 graphs takes
  roughly 30–65 ms of solve time across densities p = 0.05–0.95,
  circulant regular graphs, planted independent sets, and bipartite
  graphs — far below the 1.9 s per-test cap, interpreter start included.
