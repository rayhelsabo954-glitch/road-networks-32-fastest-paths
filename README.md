# 32 Road Networks: Fastest Python Shortest Paths

Entry for the make.fun bounty "32 Road Networks: Fastest Python Shortest Paths":
https://make.fun/bounty/u-bryanphan-32-road-networks-fastest-python-shortest-38e299b5

`main.py` reads T weighted directed road networks from stdin. Each map starts
with `N M S`, then S hub indices, then M roads `u v w` (non-negative w). For
each map it prints the count of nodes reachable from the nearest hub and the
sum of those shortest distances.

Speed strategy:

- Small inputs: heap Dijkstra over edges packed into single integers
  `(v << 20) | w`, no heavy imports.
- Large inputs (> 4 MB): SciPy's C Dijkstra over a hand-built CSR matrix with
  a super-source node; explicit `indptr` preserves parallel edges and an
  epsilon weight keeps zero-weight roads alive. Pure-Python fallbacks cover
  environments without SciPy/NumPy.

Verified against the public sample (`5 11`), 60 randomized brute-force trials
(zero-weight, parallel, self-loop and disconnected cases), and a max-size
32 x (N=5000, M=25000) cross-check between both solver paths.

Run: `python3 main.py < sample.txt`
