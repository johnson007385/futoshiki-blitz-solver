"""Futoshiki Blitz solver.

Reads a batch of Futoshiki puzzles from /input/<id>.in (or
$MAKEFUN_INPUT_DIR) and writes the solved grids to /output/<id>.out
(or $MAKEFUN_OUTPUT_DIR).

Method: each cell keeps a bitmask of its possible values. A work queue
propagates singleton values out of their row and column and carries
inequality bounds through empty cells (a cell that must be smaller
than its neighbour is trimmed below the neighbour's largest value,
and vice versa). When the queue drains, a hidden-single pass over the
rows and columns that changed assigns any value that fits in only one
cell. Search branches on the cell with the fewest remaining values,
ties broken by the most inequality neighbours.
"""

import os
import sys

# Lookup tables over domain masks (bit v-1 set means value v is possible).
POP = [bin(i).count("1") for i in range(512)]
GT_MIN = [0] * 512  # values greater than the mask's smallest value
LT_MAX = [0] * 512  # values smaller than the mask's largest value
for _m in range(1, 512):
    GT_MIN[_m] = 0x1FF & ~((1 << (_m & -_m).bit_length()) - 1)
    LT_MAX[_m] = (1 << (_m.bit_length() - 1)) - 1


_GEOMETRY = {}


def build_geometry(n):
    """Peers, units and per-cell unit indices for size n, cached: a batch
    repeats sizes, and rebuilding these tuples per puzzle is pure waste."""
    cached = _GEOMETRY.get(n)
    if cached is not None:
        return cached
    peers = []
    for r in range(n):
        for c in range(n):
            peers.append(tuple(
                [r * n + cc for cc in range(n) if cc != c]
                + [rr * n + c for rr in range(n) if rr != r]
            ))
    units = [tuple(r * n + c for c in range(n)) for r in range(n)]
    units += [tuple(r * n + c for r in range(n)) for c in range(n)]
    row_unit = [i // n for i in range(n * n)]
    col_unit = [n + i % n for i in range(n * n)]
    cached = (peers, units, row_unit, col_unit)
    _GEOMETRY[n] = cached
    return cached


def solve_puzzle(n, givens, ineqs):
    peers, units, row_unit, col_unit = build_geometry(n)
    adj = [[] for _ in range(n * n)]
    for a, b in ineqs:
        adj[a].append((b, True))   # a < b
        adj[b].append((a, False))  # b > a
    degree = [len(a) for a in adj]
    full = (1 << n) - 1
    dom = [full] * (n * n)
    for i, g in enumerate(givens):
        if g:
            dom[i] = 1 << (g - 1)

    def propagate(dom, queue, dirty):
        gt_min = GT_MIN
        lt_max = LT_MAX
        in_queue = bytearray(n * n)
        for q in queue:
            in_queue[q] = 1
        while queue:
            cell = queue.pop()
            in_queue[cell] = 0
            mask = dom[cell]
            if mask & (mask - 1) == 0:  # singleton: leave row and column
                for peer in peers[cell]:
                    pm = dom[peer]
                    if pm & mask:
                        nm = pm & ~mask
                        if nm == 0:
                            return False
                        dom[peer] = nm
                        dirty[row_unit[peer]] = 1
                        dirty[col_unit[peer]] = 1
                        if not in_queue[peer]:
                            queue.append(peer)
                            in_queue[peer] = 1
            for other, smaller in adj[cell]:
                om = dom[other]
                nm = om & (gt_min[mask] if smaller else lt_max[mask])
                if nm != om:
                    if nm == 0:
                        return False
                    dom[other] = nm
                    dirty[row_unit[other]] = 1
                    dirty[col_unit[other]] = 1
                    if not in_queue[other]:
                        queue.append(other)
                        in_queue[other] = 1
        return True

    def hidden_singles(dom, dirty):
        changed = []
        for ui, unit in enumerate(units):
            if not dirty[ui]:
                continue
            seen_once = 0
            seen_more = 0
            for cell in unit:
                m = dom[cell]
                seen_more |= seen_once & m
                seen_once |= m
            singles = seen_once & ~seen_more
            while singles:
                bit = singles & -singles
                singles ^= bit
                for cell in unit:
                    if dom[cell] & bit:
                        if dom[cell] != bit:
                            dom[cell] = bit
                            changed.append(cell)
                        break
        return changed

    def propagate_full(dom, queue):
        dirty = bytearray(2 * n)
        for q in queue:
            dirty[row_unit[q]] = 1
            dirty[col_unit[q]] = 1
        while True:
            if not propagate(dom, queue, dirty):
                return False
            changed = hidden_singles(dom, dirty)
            if not changed:
                return True
            dirty = bytearray(2 * n)
            for c in changed:
                dirty[row_unit[c]] = 1
                dirty[col_unit[c]] = 1
            queue = changed

    def search(dom):
        best = -1
        best_pop = 99
        best_deg = -1
        for i, m in enumerate(dom):
            p = POP[m]
            if 1 < p < best_pop or (p == best_pop and degree[i] > best_deg):
                best, best_pop, best_deg = i, p, degree[i]
        if best < 0:
            return dom
        m = dom[best]
        while m:
            bit = m & -m
            m ^= bit
            nd = dom[:]
            nd[best] = bit
            if propagate_full(nd, [best]):
                result = search(nd)
                if result is not None:
                    return result
        return None

    if not propagate_full(dom, list(range(n * n))):
        return None
    solved = search(dom)
    return [m.bit_length() for m in solved]


def solve_batch(data):
    nums = list(map(int, data.split()))
    pos = 0
    out_lines = []
    total = nums[pos]
    pos += 1
    for _ in range(total):
        n = nums[pos]
        k = nums[pos + 1]
        pos += 2
        givens = nums[pos:pos + n * n]
        pos += n * n
        ineqs = []
        for _ in range(k):
            r1, c1, r2, c2 = nums[pos:pos + 4]
            pos += 4
            ineqs.append((r1 * n + c1, r2 * n + c2))
        sol = solve_puzzle(n, givens, ineqs)
        digits = "12345678"
        for r in range(n):
            out_lines.append(" ".join(digits[v - 1] for v in sol[r * n:(r + 1) * n]))
    return "\n".join(out_lines) + "\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    try:
        for entry in sorted(os.listdir(input_dir)):
            if entry.endswith(".in"):
                name = entry
                break
    except OSError:
        name = None
    if name is None:
        data = sys.stdin.buffer.read()
        if data:
            sys.stdout.write(solve_batch(data))
        return
    with open(os.path.join(input_dir, name), "rb") as f:
        data = f.read()
    result = solve_batch(data)
    os.makedirs(output_dir, exist_ok=True)
    with open(os.path.join(output_dir, name[:-3] + ".out"), "w") as f:
        f.write(result)


if __name__ == "__main__":
    main()
