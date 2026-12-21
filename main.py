"""Adaptive exact maze shortest-path solver, pure Python 3.13 (make.fun entry).
Strategy dispatch picks Manhattan, bucket A*, or bidirectional BFS by grid shape.
Exactness is never traded for speed: every path returned is a shortest path.

Input (per the bounty rules): the only file in MAKEFUN_INPUT_DIR (default
/input) is <id>.in, holding one or more grid mazes separated by exactly one
empty line.  Each maze is R lines of C characters from '#', '.', 'S', 'E'
with no size header.  Answers go to <id>.out in MAKEFUN_OUTPUT_DIR (default
/output), one integer per maze: the fewest 4-directional moves from S to E,
or -1 when E is unreachable.  With no .in file present the program falls
back to stdin/stdout for local runs.

Algorithm, chosen per maze by size and wall density:

* No walls at all: the answer is the Manhattan distance.
* Large maze, at most 28% walls: bucket A* (Dial's algorithm) with the
  Manhattan heuristic.  In open or sparse grids this dives almost straight
  to E and expands a tiny fraction of the cells.  An expansion budget
  guards the cases where the heuristic misleads (or there is no path):
  past the budget it gives up and the bidirectional BFS below answers.
* Everything else: bidirectional breadth-first search, always expanding
  the smaller frontier one level at a time.  This is the safe workhorse
  for perfect mazes, serpentines, dense walls and no-path mazes, where a
  bitboard BFS would cost path-length x grid-size.

Both searches run on a flat list of byte values padded with a wall row
above and below; the newline at the end of each input row acts as the
wall column on both sides, so neighbour offsets (+-1, +-stride) can
never wrap around an edge and need no bounds checks.
"""

import os

WALL = 35   # '#'
OPEN = 46   # '.'
START = 83  # 'S'
EXIT = 69   # 'E'


def _grid(seg, stride):
    """Flat padded grid for one maze segment (bytes, rows joined by LF)."""
    g = [WALL] * stride
    g.extend(seg)
    if seg[-1] != 10:  # last row has no trailing LF
        g.append(10)
    g.extend([WALL] * stride)
    return g


def _bidirectional_bfs(seg, stride, s, e):
    """Exact shortest path by level-synchronous search from both ends."""
    g = _grid(seg, stride)
    g[s] = 1
    g[e] = 2
    front_a = [s]
    front_b = [e]
    dist_a = 0
    dist_b = 0
    while front_a and front_b:
        # Expand the smaller frontier; meeting the other side's visited
        # cells after a whole level gives dist_a + dist_b exactly.
        if len(front_a) <= len(front_b):
            dist_a += 1
            mark, other, frontier = 1, 2, front_a
        else:
            dist_b += 1
            mark, other, frontier = 2, 1, front_b
        nxt = []
        append = nxt.append
        for p in frontier:
            q = p - 1
            v = g[q]
            if v == OPEN:
                g[q] = mark
                append(q)
            elif v == other:
                return dist_a + dist_b
            q = p + 1
            v = g[q]
            if v == OPEN:
                g[q] = mark
                append(q)
            elif v == other:
                return dist_a + dist_b
            q = p - stride
            v = g[q]
            if v == OPEN:
                g[q] = mark
                append(q)
            elif v == other:
                return dist_a + dist_b
            q = p + stride
            v = g[q]
            if v == OPEN:
                g[q] = mark
                append(q)
            elif v == other:
                return dist_a + dist_b
        if mark == 1:
            front_a = nxt
        else:
            front_b = nxt
    return -1


def _bucket_astar(seg, stride, s, e, budget):
    """Bucket A* with Manhattan heuristic.

    Returns the exact distance, -1 if unreachable, or None when the
    expansion budget runs out (caller falls back to bidirectional BFS).
    Buckets are keyed by f = g + h; a neighbour's f is the current f or
    f + 2, since h changes by exactly one per move.  The first time E is
    generated its g is optimal: it comes from a minimum-f node, and any
    other route to E passes through an open node with f at least as big.
    """
    g = _grid(seg, stride)
    e_row, e_col = divmod(e, stride)
    s_row, s_col = divmod(s, stride)
    gscore = [-1] * len(g)
    gscore[s] = 0
    f = abs(s_row - e_row) + abs(s_col - e_col)
    buckets = {f: [s]}
    e_row_lo = e_row * stride
    e_row_hi = e_row_lo + stride
    expansions = 0
    while buckets:
        bucket = buckets.pop(f, None)
        if bucket is None:
            f = min(buckets)
            continue
        while bucket:
            p = bucket.pop()
            if g[p] == WALL:  # stale entry, already closed
                continue
            g[p] = WALL
            expansions += 1
            if expansions > budget:
                return None
            gp = gscore[p] + 1
            hp = f - gp + 1  # heuristic of p itself
            col = p % stride

            q = p - 1
            v = g[q]
            if v == OPEN or v == EXIT:
                if q == e:
                    return gp
                if gscore[q] < 0 or gp < gscore[q]:
                    gscore[q] = gp
                    fq = gp + hp + (1 if col <= e_col else -1)
                    if fq == f:
                        bucket.append(q)
                    else:
                        b = buckets.get(fq)
                        if b is None:
                            buckets[fq] = [q]
                        else:
                            b.append(q)
            q = p + 1
            v = g[q]
            if v == OPEN or v == EXIT:
                if q == e:
                    return gp
                if gscore[q] < 0 or gp < gscore[q]:
                    gscore[q] = gp
                    fq = gp + hp + (1 if col >= e_col else -1)
                    if fq == f:
                        bucket.append(q)
                    else:
                        b = buckets.get(fq)
                        if b is None:
                            buckets[fq] = [q]
                        else:
                            b.append(q)
            q = p - stride
            v = g[q]
            if v == OPEN or v == EXIT:
                if q == e:
                    return gp
                if gscore[q] < 0 or gp < gscore[q]:
                    gscore[q] = gp
                    fq = gp + hp + (1 if p < e_row_hi else -1)
                    if fq == f:
                        bucket.append(q)
                    else:
                        b = buckets.get(fq)
                        if b is None:
                            buckets[fq] = [q]
                        else:
                            b.append(q)
            q = p + stride
            v = g[q]
            if v == OPEN or v == EXIT:
                if q == e:
                    return gp
                if gscore[q] < 0 or gp < gscore[q]:
                    gscore[q] = gp
                    fq = gp + hp + (1 if p >= e_row_lo else -1)
                    if fq == f:
                        bucket.append(q)
                    else:
                        b = buckets.get(fq)
                        if b is None:
                            buckets[fq] = [q]
                        else:
                            b.append(q)
        f += 1
    return -1


def solve(seg):
    """Shortest S->E path length for one maze segment, or -1."""
    nl = seg.find(10)
    cols = nl if nl >= 0 else len(seg)
    stride = cols + 1
    rows = (len(seg) + 1) // stride
    cells = rows * cols
    s_pos = seg.find(START)
    e_pos = seg.find(EXIT)
    walls = seg.count(WALL)
    if walls == 0:
        s_row, s_col = divmod(s_pos, stride)
        e_row, e_col = divmod(e_pos, stride)
        return abs(s_row - e_row) + abs(s_col - e_col)
    s = s_pos + stride
    e = e_pos + stride
    if cells >= 8000 and walls * 100 <= cells * 28:
        ans = _bucket_astar(seg, stride, s, e, cells // 3)
        if ans is not None:
            return ans
    return _bidirectional_bfs(seg, stride, s, e)


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    try:
        names = os.listdir(in_dir)
    except OSError:
        names = []
    in_name = None
    for name in names:
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is not None:
        with open(os.path.join(in_dir, in_name), "rb") as fh:
            data = fh.read()
    else:
        import sys

        data = sys.stdin.buffer.read()
    parts = data.split(b"\n\n")
    while parts and parts[-1] in (b"", b"\n"):
        parts.pop()
    out = "\n".join(str(solve(seg)) for seg in parts)
    if out:
        out += "\n"
    if in_name is not None:
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, in_name[:-3] + ".out"), "w") as fh:
            fh.write(out)
    else:
        import sys

        sys.stdout.write(out)


if __name__ == "__main__":
    main()
