# maze-solver — adaptive exact shortest paths

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/xikijinise/maze-solver/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/xikijinise/maze-solver/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

Adaptive exact maze shortest-path solver in pure Python 3.13 (standard
library only): Manhattan distance for wall-free grids, bucket A* with a
Manhattan heuristic for large sparse grids, and bidirectional BFS
expanding the smaller frontier for everything else (perfect mazes,
serpentines, dense walls, no-path mazes).

It reads the mazes from the single `.in` file in `MAKEFUN_INPUT_DIR`
(default `/input`) — grids of `#`, `.`, `S`, `E` separated by one empty
line — and writes one answer per maze to the matching `.out` file in
`MAKEFUN_OUTPUT_DIR` (default `/output`): the fewest 4-directional moves
from `S` to `E`, or `-1` when unreachable. With no `.in` file present it
falls back to stdin/stdout.

## Run it

```sh
python3.13 -P -s main.py
python3 test_main.py
```

---

<sub>Entered on [make.fun](https://make.fun/?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
