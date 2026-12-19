"""32 Road Networks: fastest Python shortest paths.

Multi-source Dijkstra over every map in one test file.  The whole input is
parsed in bulk with CPython's C JSON scanner (the input's single-space / LF
separators translate straight to JSON commas), roads are stored as packed
integers (destination << 20 | length) in per-node lists, and heap entries
are packed too (distance << 13 | node, nodes are below 8192).  Maps whose
longest road is short take a circular Dial bucket queue instead of the
heap; everything else takes the C heap from _heapq, which avoids compiling
the pure-Python heapq module on every run.
"""

from os import _exit, environ, listdir

from _heapq import heappop, heappush
from _json import make_scanner

INF = 1 << 62
_TRANSLATE = str.maketrans(" \n", ",,")


class _ScanContext:
    """Attribute bag the C JSON scanner reads its hooks from."""

    object_hook = None
    parse_float = float
    parse_int = int
    parse_constant = float
    strict = True
    object_pairs_hook = None
    memo = {}


def _parse(text):
    try:
        scan = make_scanner(_ScanContext())
        return scan("[" + text.translate(_TRANSLATE)[:-1] + "]", 0)[0]
    except Exception:
        return list(map(int, text.split()))


def main():
    input_dir = environ.get("MAKEFUN_INPUT_DIR", "/input")
    output_dir = environ.get("MAKEFUN_OUTPUT_DIR", "/output")
    name = listdir(input_dir)[0]
    with open(input_dir + "/" + name, "rb") as handle:
        text = handle.read().decode()
    a = _parse(text)

    lines = []
    append_line = lines.append
    i = 1
    for _ in range(a[0]):
        n, m, s = a[i], a[i + 1], a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        us = a[i:i + 3 * m:3]
        vs = a[i + 1:i + 3 * m:3]
        ws = a[i + 2:i + 3 * m:3]
        i += 3 * m
        for u, v, w in zip(us, vs, ws):
            adj[u].append(v << 20 | w)
        dist = [INF] * n
        cnt = 0
        tot = 0
        # A sampled maximum above the Dial limit already proves the heap
        # path; only a small sample needs the full maximum to confirm Dial.
        max_w = max(ws[::97]) if m else 0
        if max_w <= 64 and m:
            max_w = max(ws)
        if max_w <= 64:
            # Dial: queued distances always lie within [cur, cur + max_w].
            width = max_w + 1
            buckets = [[] for _ in range(width)]
            for h in hubs:
                dist[h] = 0
                buckets[0].append(h)
            left = s
            cur = 0
            cur_mod = 0
            while left:
                bucket = buckets[cur_mod]
                while not bucket:
                    cur += 1
                    cur_mod += 1
                    if cur_mod == width:
                        cur_mod = 0
                    bucket = buckets[cur_mod]
                while bucket:
                    u = bucket.pop()
                    left -= 1
                    if dist[u] != cur:
                        continue
                    cnt += 1
                    tot += cur
                    for e in adj[u]:
                        v = e >> 20
                        w = e & 1048575
                        nd = cur + w
                        if nd < dist[v]:
                            dist[v] = nd
                            idx = cur_mod + w
                            if idx >= width:
                                idx -= width
                            buckets[idx].append(v)
                            left += 1
        else:
            heap = []
            for h in hubs:
                dist[h] = 0
                heap.append(h)
            push = heappush
            pop = heappop
            while heap:
                key = pop(heap)
                d = key >> 13
                u = key & 8191
                if d != dist[u]:
                    continue
                cnt += 1
                tot += d
                for e in adj[u]:
                    v = e >> 20
                    nd = d + (e & 1048575)
                    if nd < dist[v]:
                        dist[v] = nd
                        push(heap, nd << 13 | v)
        append_line(f"{cnt} {tot}")

    out_name = name[:-3] + ".out" if name.endswith(".in") else name + ".out"
    with open(output_dir + "/" + out_name, "w") as handle:
        handle.write("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
    _exit(0)
