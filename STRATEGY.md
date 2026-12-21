# Solver strategy

Wall-free grids answer with Manhattan distance directly.
Large sparse grids use bucket A* guided by Manhattan distance.
Everything else uses bidirectional BFS expanding the smaller frontier.
Unreachable exits answer -1; reachable exits answer the exact move count.
