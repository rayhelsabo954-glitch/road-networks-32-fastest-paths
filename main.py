"""Fastest multi-source shortest paths for up to 32 weighted road networks.

Input (stdin): T, then per map 'N M S', S hub indices, then M lines 'u v w'
(non-negative w). Output per map: '<reachable count> <sum of distances>'
where each distance is from the nearest hub.

Strategy: small inputs use a packed-edge heap Dijkstra with no heavy imports;
large inputs use SciPy's C Dijkstra over a hand-built CSR matrix (parallel
and zero-weight edges preserved) when available, with pure-Python fallbacks.
"""

import sys
from heapq import heappush, heappop

INF = 10 ** 18
# Above this size the SciPy import cost is repaid by C-speed Dijkstra.
SCIPY_THRESHOLD = 4_000_000


def read_input() -> bytes:
    data = sys.stdin.buffer.read()
    if data.strip():
        return data
    # Fallback: some harnesses place one map per /input/<id>.in file.
    try:
        import os

        names = sorted(n for n in os.listdir("/input") if n.endswith(".in"))
        chunks = []
        for name in names:
            with open("/input/" + name, "rb") as fh:
                chunks.append(fh.read())
        if chunks:
            return str(len(chunks)).encode() + b"\n" + b"\n".join(chunks)
    except OSError:
        pass
    return data


def solve_packed(a) -> list:
    """Heap Dijkstra over edges packed as (v << 20) | w (w <= 10^6 < 2^20)."""
    out = []
    i = 1
    for _ in range(a[0]):
        n, m, s = a[i], a[i + 1], a[i + 2]
        i += 3
        hubs = a[i:i + s]
        i += s
        adj = [[] for _ in range(n)]
        end = i + 3 * m
        it = iter(a[i:end])
        for u, v, w in zip(it, it, it):
            adj[u].append((v << 20) | w)
        i = end

        dist = [INF] * n
        heap = []
        for h in hubs:
            if dist[h]:
                dist[h] = 0
                heap.append((0, h))
        # All-zero keys: the hub list is already a valid heap.
        count = 0
        total = 0
        push = heappush
        pop = heappop
        while heap:
            d, u = pop(heap)
            if d != dist[u]:
                continue
            count += 1
            total += d
            for e in adj[u]:
                v = e >> 20
                nd = d + (e & 1048575)
                if nd < dist[v]:
                    dist[v] = nd
                    push(heap, (nd, v))
        out.append(f"{count} {total}")
    return out


def solve_scipy(data: bytes) -> list:
    import numpy as np
    from scipy.sparse import csr_matrix
    from scipy.sparse.csgraph import dijkstra

    a = np.fromstring(data, dtype=np.int64, sep=" ")
    out = []
    i = 1
    for _ in range(int(a[0])):
        n, m, s = int(a[i]), int(a[i + 1]), int(a[i + 2])
        i += 3
        hubs = a[i:i + s]
        i += s
        e = a[i:i + 3 * m].reshape(m, 3)
        i += 3 * m
        # Super-source node n with epsilon edges to every hub. The epsilon
        # keeps zero-weight roads alive in CSR (stored zeros read as absent)
        # while adding < 0.02 to any distance sum, so rounding stays exact.
        uu = np.concatenate([e[:, 0], np.full(s, n)])
        vv = np.concatenate([e[:, 1], hubs])
        ww = np.concatenate([e[:, 2].astype(float) + 1e-9, np.full(s, 1e-9)])
        order = np.argsort(uu, kind="stable")
        counts = np.bincount(uu, minlength=n + 1)
        indptr = np.zeros(n + 2, dtype=np.int64)
        np.cumsum(counts, out=indptr[1:])
        # Explicit-indptr CSR keeps parallel edges (no duplicate summing).
        graph = csr_matrix((ww[order], vv[order], indptr), shape=(n + 1, n + 1))
        d = dijkstra(graph, directed=True, indices=n)[:n]
        finite = np.isfinite(d)
        out.append(f"{int(finite.sum())} {int(round(d[finite].sum()))}")
    return out


def solve_large_fallback(data: bytes) -> list:
    try:
        import numpy as np
        from array import array

        a = array("q")
        a.frombytes(np.fromstring(data, dtype=np.int64, sep=" ").tobytes())
    except Exception:
        a = list(map(int, data.split()))
    return solve_packed(a)


def main() -> None:
    data = read_input()
    if not data.strip():
        return
    if len(data) > SCIPY_THRESHOLD:
        try:
            out = solve_scipy(data)
        except Exception:
            out = solve_large_fallback(data)
    else:
        out = solve_packed(list(map(int, data.split())))
    sys.stdout.write("\n".join(out))


if __name__ == "__main__":
    main()
