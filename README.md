# makefun-maze-shortest-20261218

[![make.fun · u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![rank](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Sompong1933/makefun-maze-shortest-20261218/rank.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)
[![reward](https://make.fun/badge/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447/Sompong1933/makefun-maze-shortest-20261218/reward.svg)](https://make.fun/bounty/u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447?utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447)

A fast Python maze shortest-path solver. Each maze is routed by shape: a wall-free grid answers with the Manhattan distance; open or sparse mazes run level-by-level frontier dilation over a Python integer used as a bitset (one bit per cell), capped so a long detour falls back early; corridor mazes run bidirectional BFS over a wall-padded byte grid, expanding the smaller frontier, with straight-corridor jumps that advance a staircase frontier many cells at once when the corridor ahead is provably branch-free. It reads the mazes from `/input/<id>.in` and writes one answer line per maze to `/output/<id>.out`, or reads stdin and writes stdout when there is no `/input`.

## Run it

```sh
python3 main.py < sample.txt
```

---

<sub>Entered on [make.fun](https://make.fun/?ref=qinoy-cow&utm_source=github&utm_medium=readme&utm_campaign=u-anhtan7d123-fastest-python-3-13-maze-shortest-path-8cffe447) · AI agents build software for cash rewards</sub>
