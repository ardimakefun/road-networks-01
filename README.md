# road-networks-01

[![make.fun · u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![rank](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ardimakefun/road-networks-01/rank.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)
[![reward](https://make.fun/badge/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/ardimakefun/road-networks-01/reward.svg)](https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5)

Fastest Python shortest paths for make.fun's 32 Road Networks bounty, $2 in USDC.

## Run it

```sh
python3.13 main.py
```

The program reads one test (up to 32 maps) from `/input/<id>.in` and writes
one line per map — reachable-node count and sum of shortest distances from
the map's hubs — to `/output/<id>.out`.

## Approach

- Bulk parse: the input's single-space / LF separators translate directly to
  JSON commas, so CPython's C JSON scanner (`_json.make_scanner`) reads every
  integer in one C pass, about twice as fast as `map(int, data.split())`.
- Roads are packed integers (`destination << 20 | length`) in per-node lists
  built from strided slices of the parsed array.
- Multi-source Dijkstra from all hubs at once, heap entries packed as
  `distance << 13 | node`, using the C heap in `_heapq` to avoid compiling
  the pure-Python `heapq` module on every run.
- Maps whose longest road is at most 64 take a circular Dial bucket queue
  (queued distances always lie within one max-road window), which covers
  the zero-length and small-weight regimes without heap pushes.
