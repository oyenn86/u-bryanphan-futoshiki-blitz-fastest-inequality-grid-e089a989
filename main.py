"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles and writes the solved grids.
Input (stdin, or /input/*.in when stdin is empty):
    T
    per puzzle: "N K", N rows of N ints (0 = empty), K rows "r1 c1 r2 c2"
    meaning grid[r1][c1] < grid[r2][c2].
Output: N rows of space-separated ints per puzzle.

Method: bitmask domains per cell, static bounds from the longest
inequality chains, fixpoint propagation (inequality arc consistency +
row/column singleton elimination), then MRV backtracking.
"""

import sys


def solve_one(n, givens, ineqs):
    m = n * n
    full = (1 << (n + 1)) - 2  # bits 1..n

    # Static bounds: longest chain of "<" below / above each cell.
    low = [1] * m
    high = [n] * m
    for _ in range(m):
        changed = False
        for a, b in ineqs:
            if low[b] < low[a] + 1:
                low[b] = low[a] + 1
                changed = True
            if high[a] > high[b] - 1:
                high[a] = high[b] - 1
                changed = True
        if not changed:
            break

    dom = [0] * m
    for i in range(m):
        g = givens[i]
        if g:
            dom[i] = 1 << g
        else:
            dom[i] = full & (((1 << (high[i] + 1)) - 1) ^ ((1 << low[i]) - 1))

    row_of = [i // n for i in range(m)]
    col_of = [i % n for i in range(m)]
    # Inequality degree per cell, used to break MRV ties toward the most
    # constrained cell; this shrinks the search tree a lot on sparse grids.
    degree = [0] * m
    for a, b in ineqs:
        degree[a] += 1
        degree[b] += 1
    units = [tuple(r * n + c for c in range(n)) for r in range(n)]
    units += [tuple(r * n + c for r in range(n)) for c in range(n)]

    def propagate(d):
        while True:
            changed = False
            for a, b in ineqs:
                da = d[a]
                db = d[b]
                # a must stay below the largest value b can still take.
                na = da & ((1 << (db.bit_length() - 1)) - 2)
                if na != da:
                    if not na:
                        return None
                    d[a] = da = na
                    changed = True
                # b must stay above the smallest value a can still take.
                nb = db & (full ^ ((1 << ((da & -da).bit_length())) - 2))
                if nb != db:
                    if not nb:
                        return None
                    d[b] = nb
                    changed = True
            row_used = [0] * n
            col_used = [0] * n
            for i in range(m):
                di = d[i]
                if di & (di - 1) == 0:  # singleton (di is never 0 here)
                    r = row_of[i]
                    c = col_of[i]
                    if (row_used[r] | col_used[c]) & di:
                        return None
                    row_used[r] |= di
                    col_used[c] |= di
            for i in range(m):
                di = d[i]
                if di & (di - 1):
                    nd = di & ~(row_used[row_of[i]] | col_used[col_of[i]])
                    if nd != di:
                        if not nd:
                            return None
                        d[i] = nd
                        changed = True
            if not changed:
                # Hidden singles: a value that fits in only one cell of a
                # row/column must go there. Running this only once the
                # cheaper rules stall keeps easy grids fast, while it
                # tames sparse grids where plain MRV search explodes.
                for unit in units:
                    placed = 0
                    cand = [0] * (n + 1)
                    for pos, i in enumerate(unit):
                        di = d[i]
                        if di & (di - 1) == 0:
                            placed |= di
                        bits = di
                        while bits:
                            bit = bits & -bits
                            bits ^= bit
                            cand[bit.bit_length() - 1] |= 1 << pos
                    for v in range(1, n + 1):
                        if placed >> v & 1:
                            continue
                        cm = cand[v]
                        if not cm:
                            return None
                        if cm & (cm - 1) == 0:
                            i = unit[cm.bit_length() - 1]
                            if d[i] != (1 << v):
                                d[i] = 1 << v
                                changed = True
                if not changed:
                    return d

    def search(d):
        # MRV: branch on the undecided cell with the fewest candidates.
        best = -1
        best_size = n + 1
        best_deg = -1
        for i in range(m):
            size = d[i].bit_count()
            if 1 < size and (
                size < best_size or (size == best_size and degree[i] > best_deg)
            ):
                best = i
                best_size = size
                best_deg = degree[i]
        if best < 0:
            return d
        cand = d[best]
        while cand:
            bit = cand & -cand
            cand ^= bit
            nd = d.copy()
            nd[best] = bit
            nd = propagate(nd)
            if nd is not None:
                solved = search(nd)
                if solved is not None:
                    return solved
        return None

    dom = propagate(dom)
    if dom is not None:
        dom = search(dom)
    if dom is None:
        # Spec guarantees a unique solution; emit givens unchanged if not.
        return givens
    return [(d.bit_length() - 1) for d in dom]


def solve_batch(data):
    nums = iter(map(int, data.split()))
    try:
        t = next(nums)
    except StopIteration:
        return ""
    out_lines = []
    for _ in range(t):
        n = next(nums)
        k = next(nums)
        givens = [next(nums) for _ in range(n * n)]
        ineqs = []
        for _ in range(k):
            r1 = next(nums)
            c1 = next(nums)
            r2 = next(nums)
            c2 = next(nums)
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_one(n, givens, ineqs)
        for r in range(n):
            out_lines.append(" ".join(map(str, sol[r * n:(r + 1) * n])))
    return "\n".join(out_lines) + "\n"


def main():
    data = sys.stdin.buffer.read()
    if data.strip():
        sys.stdout.write(solve_batch(data))
        return
    # Fallback file mode: /input/<id>.in -> /output/<id>.out
    import os

    if os.path.isdir("/input"):
        os.makedirs("/output", exist_ok=True)
        for name in sorted(os.listdir("/input")):
            if name.endswith(".in"):
                with open(os.path.join("/input", name), "rb") as fh:
                    result = solve_batch(fh.read())
                with open(os.path.join("/output", name[:-3] + ".out"), "w") as fh:
                    fh.write(result)


if __name__ == "__main__":
    main()
