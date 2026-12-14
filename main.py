import os
import sys


def solve_one(adj):
    """Minimum vertex cover size for adjacency bitmasks adj (list of ints)."""
    n = len(adj)
    alive = (1 << n) - 1
    # Drop isolated vertices up front.
    m = alive
    while m:
        b = m & -m
        if adj[b.bit_length() - 1] == 0:
            alive ^= b
        m ^= b
    if not alive:
        return 0
    return alive.bit_count() - mis(adj, alive)


def mis(adj, alive):
    """Maximum independent set size within vertex set `alive` (bitmask)."""
    total = 0
    while alive:
        # Leaf / isolated reduction: some maximum independent set contains
        # every isolated vertex and every leaf (take leaf, drop its parent).
        reduced = False
        m = alive
        while m:
            b = m & -m
            v = b.bit_length() - 1
            nb = adj[v] & alive
            if nb == 0:
                total += 1
                alive ^= b
                reduced = True
                break
            if nb & (nb - 1) == 0:  # exactly one neighbour
                total += 1
                alive &= ~(b | nb)
                reduced = True
                break
            m ^= b
        if reduced:
            continue
        if not alive:
            break
        # Split into connected components if disconnected.
        seed = alive & -alive
        comp = seed
        frontier = seed
        while frontier:
            nxt = 0
            f = frontier
            while f:
                b = f & -f
                nxt |= adj[b.bit_length() - 1]
                f ^= b
            frontier = nxt & alive & ~comp
            comp |= frontier
        if comp != alive:
            return total + mis(adj, comp) + mis(adj, alive ^ comp)
        # Connected, minimum degree >= 2: exact branch and bound.
        total += max_clique_complement(adj, alive)
        break
    return total


def max_clique_complement(adj, alive):
    """MIS size = max clique size in complement graph, via bitset
    Tomita-style branch and bound with greedy-colouring upper bounds."""
    # Relabel vertices: order by original degree ascending (= complement
    # degree descending) so colouring meets high-degree vertices first.
    verts = []
    m = alive
    while m:
        b = m & -m
        v = b.bit_length() - 1
        verts.append(v)
        m ^= b
    verts.sort(key=lambda v: (adj[v] & alive).bit_count())
    n = len(verts)
    pos = [0] * (max(verts) + 1)
    for i, v in enumerate(verts):
        pos[v] = i
    # Complement adjacency masks in the new labelling.
    cadj = [0] * n
    full = (1 << n) - 1
    for i, v in enumerate(verts):
        nb = adj[v] & alive
        cmask = 0
        mm = alive & ~nb
        mm &= ~(1 << v)
        while mm:
            b = mm & -mm
            cmask |= 1 << pos[b.bit_length() - 1]
            mm ^= b
        cadj[i] = cmask

    bit = [1 << i for i in range(n)]

    # Greedy clique lower bound: a few deterministic passes.
    best = 0
    order_deg = sorted(range(n), key=lambda i: -cadj[i].bit_count())
    for start in range(min(n, 3)):
        cand = full
        size = 0
        # Rotate the degree order so each pass starts elsewhere.
        for k in range(n):
            v = order_deg[(start + k) % n]
            if cand & bit[v]:
                size += 1
                cand &= cadj[v]
                if not cand:
                    break
        if size > best:
            best = size
            if best == n:
                return best

    # Branch and bound (expand). Colour-sort gives, for each candidate in
    # order, an upper bound on any clique extending the current one.
    def expand(rsize, p):
        nonlocal best
        # Greedy colouring of p.
        order = []
        colors = []
        color = 0
        rest = p
        while rest:
            color += 1
            avail = rest
            while avail:
                b = avail & -avail
                v = b.bit_length() - 1
                order.append(v)
                colors.append(color)
                rest ^= b
                avail &= ~b
                avail &= ~cadj[v]
        for i in range(len(order) - 1, -1, -1):
            if rsize + colors[i] <= best:
                return
            v = order[i]
            new_p = p & cadj[v]
            if new_p:
                expand(rsize + 1, new_p)
            elif rsize + 1 > best:
                best = rsize + 1
            p ^= bit[v]

    expand(0, full)
    return best


def solve_data(data):
    nums = list(map(int, data.split()))
    if not nums:
        return b""
    t = nums[0]
    idx = 1
    out = []
    cache = {}
    for _ in range(t):
        n = nums[idx]
        m = nums[idx + 1]
        idx += 2
        adj = [0] * n
        end = idx + 2 * m
        while idx < end:
            u = nums[idx]
            v = nums[idx + 1]
            idx += 2
            adj[u] |= 1 << v
            adj[v] |= 1 << u
        key = tuple(adj)
        ans = cache.get(key)
        if ans is None:
            ans = solve_one(adj)
            cache[key] = ans
        out.append(str(ans))
    return ("\n".join(out) + "\n").encode()


def main(argv):
    if len(argv) >= 3:
        with open(argv[1], "rb") as fh:
            data = fh.read()
        result = solve_data(data)
        with open(argv[2], "wb") as fh:
            fh.write(result)
        return
    if len(argv) == 2:
        with open(argv[1], "rb") as fh:
            data = fh.read()
        sys.stdout.buffer.write(solve_data(data))
        return
    # Grading path: single input file in /input/, answer to /output/.
    try:
        names = os.listdir("/input")
    except OSError:
        names = []
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is not None:
        with open("/input/" + in_name, "rb") as fh:
            data = fh.read()
        result = solve_data(data)
        os.makedirs("/output", exist_ok=True)
        with open("/output/" + in_name[:-3] + ".out", "wb") as fh:
            fh.write(result)
        return
    data = sys.stdin.buffer.read()
    if data:
        sys.stdout.buffer.write(solve_data(data))


if __name__ == "__main__":
    main(sys.argv)
