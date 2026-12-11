# shortest-path-blitz-dec11

[![make.fun · u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![rank](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/encoderrrr/shortest-path-blitz-dec11/rank.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/leaderboard?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)
[![reward](https://make.fun/badge/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6/encoderrrr/shortest-path-blitz-dec11/reward.svg)](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6?utm_source=github&utm_medium=readme&utm_campaign=u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6)

Entry for the [make.fun "Shortest Path Blitz: Fastest Solver Wins" bounty](https://make.fun/bounty/u-hamsyh-shortest-path-blitz-fastest-solver-wins-2c8a95d6).

## The solver

`main.py` (Python 3.13, standard library only) reads the single case
file in `/input` and writes one exact answer per query to the matching
file in `/output`. Queries are grouped by source and Dijkstra runs once
per distinct source, stopping as soon as every distinct target asked
from that source is settled, so repeated query pairs cost nothing
beyond writing their answers. Distances are exact Python integers
throughout (answers can pass 2**53); zero-weight edges, parallel
edges, self-loops and unreachable targets (-1) are all handled by the
ordinary relaxation rule.

Two queue shapes are chosen by the largest edge weight:

- **Binary heap of packed integers** — each heap entry is the distance
  shifted above the node id, so entries are plain ints and comparisons
  never build or unpack tuples.
- **Dial's circular bucket queue** when every weight is small (at most
  64, with a bounded distance scan) — queued distances always lie
  within one maximum edge weight of the distance being settled, so a
  small ring of buckets replaces the heap entirely. This is the fast
  path for graphs full of 0/1/2-weight ties.

With many distinct sources the distance array is shared between
searches and only the nodes a search touched are reset afterwards,
instead of allocating a fresh array of size N per source. Input is
parsed with a single `map(int, data.split())`; the program is
deterministic and uses no network.
