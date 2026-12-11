"""Shortest Path Blitz solver.

Reads the single case file in the input directory (/input, or
$MAKEFUN_INPUT_DIR) and writes one exact answer per query to the
matching file in the output directory (/output, or
$MAKEFUN_OUTPUT_DIR).

Method: group queries by source and run Dijkstra once per distinct
source, stopping as soon as every distinct target asked from that
source has been settled.  Duplicate queries therefore cost nothing
beyond writing their answers, zero weight edges and zero cycles are
handled by the ordinary relaxation rule, and unreachable targets keep
the sentinel distance and are reported as -1.  Distances are exact
Python integers throughout (answers can pass 2**53).

Two queue shapes, chosen by the largest edge weight: a binary heap of
packed integers (distance shifted above the node id, so heap entries
are plain ints), or, when every weight is small, Dial's circular
bucket queue, whose queued distances always lie within one maximum
edge weight of the distance being settled.  With many distinct
sources the distance array is shared and only the nodes a search
touched are reset afterwards, instead of allocating a fresh array of
size N per source.
"""

import os
from heapq import heappop, heappush

INF = 1 << 62


def _heap_few_sources(adj, groups, n, ans):
    shift = max(1, n.bit_length())
    mask = (1 << shift) - 1
    push = heappush
    pop = heappop
    for s, queries in groups.items():
        mark = bytearray(n)
        remaining = 0
        for t, _ in queries:
            if not mark[t]:
                mark[t] = 1
                remaining += 1
        dist = [INF] * n
        dist[s] = 0
        heap = [s]
        while heap:
            x = pop(heap)
            u = x & mask
            d = x >> shift
            if d != dist[u]:
                continue
            if mark[u]:
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd << shift) | v)
        for t, qi in queries:
            d = dist[t]
            ans[qi] = d if d != INF else -1


def _heap_many_sources(adj, groups, n, ans):
    shift = max(1, n.bit_length())
    mask = (1 << shift) - 1
    push = heappush
    pop = heappop
    dist = [INF] * n
    for s, queries in groups.items():
        targets = {t for t, _ in queries}
        remaining = len(targets)
        dist[s] = 0
        touched = [s]
        heap = [s]
        while heap:
            x = pop(heap)
            u = x & mask
            d = x >> shift
            if d != dist[u]:
                continue
            if u in targets:
                remaining -= 1
                if not remaining:
                    break
            for v, w in adj[u]:
                nd = d + w
                if nd < dist[v]:
                    if dist[v] == INF:
                        touched.append(v)
                    dist[v] = nd
                    push(heap, (nd << shift) | v)
        for t, qi in queries:
            d = dist[t]
            ans[qi] = d if d != INF else -1
        for t in touched:
            dist[t] = INF


def _dial_few_sources(adj, groups, n, ans, max_w):
    # Circular buckets: queued distances lie in [cur, cur + max_w], so a
    # power-of-two ring larger than max_w never mixes two distances.
    size = 1
    while size <= max_w:
        size <<= 1
    mask = size - 1
    for s, queries in groups.items():
        mark = bytearray(n)
        remaining = 0
        for t, _ in queries:
            if not mark[t]:
                mark[t] = 1
                remaining += 1
        dist = [INF] * n
        dist[s] = 0
        buckets = [[] for _ in range(size)]
        buckets[0].append(s)
        queued = 1
        cur = 0
        while queued:
            bucket = buckets[cur & mask]
            while bucket:
                u = bucket.pop()
                queued -= 1
                if dist[u] != cur:
                    continue
                if mark[u]:
                    remaining -= 1
                    if not remaining:
                        break
                for v, w in adj[u]:
                    nd = cur + w
                    if nd < dist[v]:
                        dist[v] = nd
                        buckets[nd & mask].append(v)
                        queued += 1
            if not remaining:
                break
            cur += 1
        for t, qi in queries:
            d = dist[t]
            ans[qi] = d if d != INF else -1


def solve(data):
    nums = list(map(int, data.split()))
    n, m, q = nums[0], nums[1], nums[2]

    adj = [[] for _ in range(n)]
    edges = nums[3:3 + 3 * m]
    it = iter(edges)
    for u, v, w in zip(it, it, it):
        if u != v:  # a self-loop can never shorten a path (w >= 0)
            adj[u].append((v, w))

    groups = {}
    i = 3 + 3 * m
    for qi in range(q):
        s = nums[i]
        t = nums[i + 1]
        i += 2
        lst = groups.get(s)
        if lst is None:
            groups[s] = [(t, qi)]
        else:
            lst.append((t, qi))

    ans = [0] * q
    if len(groups) > 32:
        _heap_many_sources(adj, groups, n, ans)
    else:
        max_w = max(edges[2::3], default=0)
        # Dial scans one step per unit of settled distance, at most
        # n * max_w steps; only take it when that bound is modest.
        if max_w <= 64 and n * max_w <= 800000:
            _dial_few_sources(adj, groups, n, ans, max_w)
        else:
            _heap_few_sources(adj, groups, n, ans)
    return ans


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR", "/input")
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = None
    for entry in os.listdir(in_dir):
        if entry.endswith(".in"):
            name = entry
            break
    with open(os.path.join(in_dir, name), "rb") as f:
        data = f.read()
    ans = solve(data)
    out_name = name[:-3] + ".out"
    with open(os.path.join(out_dir, out_name), "w") as f:
        f.write("\n".join(map(str, ans)))
        f.write("\n")


if __name__ == "__main__":
    main()
