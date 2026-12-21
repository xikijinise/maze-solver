"""Local tests for main.py: python3 test_main.py [kit-examples-dir]

Without arguments it checks edge cases and thousands of random small
mazes against a plain reference BFS, plus a few large generated mazes
(open, random walls, perfect maze, serpentine) for timing.  With the
kit's examples directory as argument it also checks the three public
examples byte for byte against their reference outputs.
"""

import os
import random
import sys
import time
from collections import deque

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from main import solve


def reference(seg):
    lines = seg.rstrip(b"\n").split(b"\n")
    rows, cols = len(lines), len(lines[0])
    grid = b"".join(lines)
    start, exit_ = grid.find(83), grid.find(69)
    dist = [-1] * (rows * cols)
    dist[start] = 0
    queue = deque([start])
    while queue:
        p = queue.popleft()
        if p == exit_:
            return dist[p]
        r, c = divmod(p, cols)
        for q in (p - 1 if c else -1,
                  p + 1 if c + 1 < cols else -1,
                  p - cols if r else -1,
                  p + cols if r + 1 < rows else -1):
            if q >= 0 and dist[q] < 0 and grid[q] != 35:
                dist[q] = dist[p] + 1
                queue.append(q)
    return -1


def check(seg, expected=None):
    want = reference(seg) if expected is None else expected
    got = solve(seg)
    assert got == want, (seg, got, want)


def edge_cases():
    cases = [
        (b"SE", 1),
        (b"S\nE", 1),
        (b"SE\n..", 1),
        (b"S#\n#E", -1),
        (b"..E\nS..", 3),          # no wrap from row end to next row start
        (b"S..\n...\n..E", 4),     # open grid, Manhattan
        (b"S#E", -1),
        (b"#####\n#S.E#\n#####", 2),
        (b"S" + b"." * 1898 + b"E", 1899),
        (b"\n".join([b"S"] + [b"."] * 1198 + [b"E"]), 1199),
    ]
    for seg, want in cases:
        check(seg, want)
        check(seg + b"\n", want)  # trailing LF, as in the input files
    print("edge cases ok")


def random_small(trials=4000):
    rng = random.Random(20261221)
    for _ in range(trials):
        rows = rng.randint(1, 16)
        cols = rng.randint(1, 16)
        if rows * cols < 2:
            continue
        wall_p = rng.choice([0.0, 0.15, 0.3, 0.45, 0.6])
        cells = [35 if rng.random() < wall_p else 46
                 for _ in range(rows * cols)]
        s, e = rng.sample(range(rows * cols), 2)
        cells[s], cells[e] = 83, 69
        seg = b"\n".join(bytes(cells[i * cols:(i + 1) * cols])
                         for i in range(rows))
        check(seg)
    print(f"random small ok ({trials} mazes)")


def gen_random(rows, cols, wall_p, seed):
    rng = random.Random(seed)
    cells = [35 if rng.random() < wall_p else 46 for _ in range(rows * cols)]
    cells[0], cells[-1] = 83, 69
    return b"\n".join(bytes(cells[i * cols:(i + 1) * cols])
                      for i in range(rows))


def gen_perfect(rows, cols, seed):
    rng = random.Random(seed)
    grid = [bytearray(b"#" * cols) for _ in range(rows)]
    stack = [(1, 1)]
    grid[1][1] = 46
    seen = {(1, 1)}
    while stack:
        r, c = stack[-1]
        opts = [(r + dr, c + dc) for dr, dc in ((2, 0), (-2, 0), (0, 2), (0, -2))
                if 0 < r + dr < rows - 1 and 0 < c + dc < cols - 1
                and (r + dr, c + dc) not in seen]
        if not opts:
            stack.pop()
            continue
        nr, nc = rng.choice(opts)
        grid[(r + nr) // 2][(c + nc) // 2] = 46
        grid[nr][nc] = 46
        seen.add((nr, nc))
        stack.append((nr, nc))
    grid[1][1] = 83
    grid[rows - 2][cols - 2] = 69
    return b"\n".join(bytes(row) for row in grid)


def gen_serpentine(rows, cols):
    grid = [bytearray(b"." * cols) for _ in range(rows)]
    for r in range(2, rows - 1, 3):
        grid[r] = bytearray(b"#" * cols)
        grid[r][cols - 1 if (r // 3) % 2 == 0 else 0] = 46
    grid[0][0] = 83
    grid[rows - 1][0] = 69
    return b"\n".join(bytes(row) for row in grid)


def large_cases():
    cases = [
        ("open 565x565", gen_random(565, 565, 0.0, 2), 1128),
        ("random 2% 565x565", gen_random(565, 565, 0.02, 8), 1128),
        ("random 12% 565x565", gen_random(565, 565, 0.12, 4), 1128),
        ("random 35% 565x565", gen_random(565, 565, 0.35, 3), None),
        ("perfect 551x551", gen_perfect(551, 551, 5), None),
        ("serpentine 400x800", gen_serpentine(400, 800), None),
    ]
    for name, seg, want in cases:
        t0 = time.perf_counter()
        got = solve(seg)
        ms = (time.perf_counter() - t0) * 1000
        if want is not None:
            assert got == want, (name, got, want)
        print(f"large {name}: answer={got} {ms:.1f} ms")
    # Cross-check the two non-trivial generators against the reference
    # on smaller versions where the reference is still cheap.
    check(gen_perfect(101, 101, 5))
    check(gen_serpentine(40, 80))
    check(gen_random(120, 120, 0.35, 3))
    print("large cross-checks ok")


def kit_examples(examples_dir):
    for name in ("ex1-brief", "ex2-edges", "p1-practice"):
        with open(os.path.join(examples_dir, "input", name + ".in"), "rb") as fh:
            data = fh.read()
        with open(os.path.join(examples_dir, "reference", name + ".out")) as fh:
            want = fh.read()
        parts = data.split(b"\n\n")
        while parts and parts[-1] in (b"", b"\n"):
            parts.pop()
        t0 = time.perf_counter()
        got = "\n".join(str(solve(seg)) for seg in parts) + "\n"
        ms = (time.perf_counter() - t0) * 1000
        assert got == want, (name, got, want)
        print(f"kit example {name}: ok ({len(parts)} mazes, {ms:.1f} ms)")


if __name__ == "__main__":
    edge_cases()
    random_small()
    large_cases()
    if len(sys.argv) > 1:
        kit_examples(sys.argv[1])
    print("all tests passed")
