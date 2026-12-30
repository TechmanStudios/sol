# What a triangle scan can miss in SOL

**SOL-EVCP-001 · Static analysis · 2026-12-29**

On the [default headless graph](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/tools/sol-core/default_graph.json), a complete scan of every triangle leaves **13 independent directions of circulation undetected**. Adding 13 suitably chosen four-edge loops spans the remainder. This is a statement about the measurement method. Whether SOL ever sends flux through those directions is open.

## What was counted

| Quantity | Result |
| --- | ---: |
| Vertices / distinct undirected edges / connected components | 140 / 845 / 1 |
| Independent cycle directions, m − n + c | 706 |
| Triangles enumerated | 1,893 |
| Rank of their signed edge vectors | 693 |
| Edges outside all triangles / bridges | 12 / 0 |
| Additional independent chordless four-edge loops | 13 |
| Combined rank | 706 |

[EVIDENCE] The input is the raw edge list, without supplementary background edges. Each stored orientation supplies a sign convention. Edges have no duplicates or self-loops. Exact rational row reduction gives triangle rank 693. A separate numerical rank check gave 693 for the triangle matrix and 139 for the edge-by-node incidence matrix. The exact check below also extends the triangle span with chordless four-edge loops. The graph Git blob is `9a1a6e0fdac589ce67089199dac02aaceb09a6fa`.

[INTERPRETATION] Imagine flow around 5 → 7 → 6 → 82 → 5. The edge connecting 7 and 6 occurs in no triangle. No sum of triangle boundaries can reproduce that loop. The loop itself can register on some triangles through shared edges. Only the part orthogonal to the full triangle span is invisible to *all* signed triangle sums. The 13 loops below complete one basis. They are neither unique nor 13 observed vortices.

A triangle-only observer could see zero on every triangle yet miss that orthogonal component entirely. The [dashboard routine](https://github.com/TechmanStudios/sol/blob/1d8322e8cbf05d1bd35fd7ed87a42977f91196ae/sol_dashboard_v3_8_agentic.html#L2730-L2854) samples a subset and takes absolute values, so it also loses orientation. This census concerns the specified graph only. Recompute it for a different dashboard graph, edge mask or epoch. Cycle dimension alone gives no estimate of the fraction of flux missed.

## Reproduce from the repository root

Use the Python standard library on the pinned input. The calculation only reads the graph. It never imports the simulation. If a working copy has different line endings, compare graph content as well as the byte hash.

```python
import json, hashlib
from fractions import Fraction
from itertools import combinations
from pathlib import Path

raw = Path("tools/sol-core/default_graph.json").read_bytes()
print("sha256", hashlib.sha256(raw).hexdigest())
g = json.loads(raw)
V = sorted(n["id"] for n in g["rawNodes"])
E = [(e["from"], e["to"]) for e in g["rawEdges"]]
def key(a, b):
    return min(a, b), max(a, b)
idx = {key(a,b): i for i,(a,b) in enumerate(E)}
assert len(set(V)) == len(V) and len(idx) == len(E)
A = {a: set() for a in V}
for a,b in E:
    assert a != b
    A[a].add(b)
    A[b].add(a)

def components(skip=None):
    unseen, count = set(V), 0
    while unseen:
        count += 1
        stack = [unseen.pop()]
        while stack:
            a = stack.pop()
            for b in A[a] & unseen:
                if key(a,b) != skip:
                    unseen.remove(b)
                    stack.append(b)
    return count

pivots = {}
def extend(loop):
    row = {}
    for a,b in zip(loop, loop[1:]+loop[:1]):
        i = idx[key(a,b)]
        row[i] = Fraction(1 if E[i] == (a,b) else -1)
    while row:
        j = min(row)
        f = row[j]
        if j not in pivots:
            pivots[j] = {k:v/f for k,v in row.items()}
            return True
        for k,v in pivots[j].items():
            row[k] = row.get(k,0) - f*v
            if row[k] == 0:
                del row[k]
    return False

cc = components()
dim = len(E) - len(V) + cc
out = [e for e in idx if not A[e[0]] & A[e[1]]]
print("nodes, edges, components, cycle rank", len(V), len(E), cc, dim)
print("edges outside triangles, bridges", len(out), sum(components(e)>cc for e in out))
nt = 0
for a,b in sorted(idx):
    for c in sorted(A[a] & A[b]):
        if b < c:
            extend((a,b,c))
            nt += 1
print("triangles, rank, gap", nt, len(pivots), dim-len(pivots))
extra = []
for a,c in combinations(V,2):
    if c in A[a]:
        continue
    for b,d in combinations(sorted(A[a] & A[c]),2):
        if b < a or d in A[b]:
            continue
        if extend((a,b,c,d)):
            extra.append((a,b,c,d))
print("rank after chordless 4-cycles, gap", len(pivots), dim-len(pivots))
print("additional independent 4-cycles", extra)
```

Expected output on the pinned bytes

```text
sha256 d0a80462d2b9389160502b097aca1932bb014941adf6e4b77799997283e4a1bc
nodes, edges, components, cycle rank 140 845 1 706
edges outside triangles, bridges 12 0
triangles, rank, gap 1893 693 13
rank after chordless 4-cycles, gap 706 0
additional independent 4-cycles [(5, 7, 6, 82), (12, 13, 15, 79), (13, 54, 107, 71), (13, 68, 138, 103), (21, 71, 107, 82), (21, 44, 119, 97), (31, 34, 93, 138), (33, 79, 129, 106), (49, 79, 59, 138), (49, 79, 68, 138), (49, 82, 93, 138), (49, 66, 94, 138), (49, 79, 116, 138)]
```

## Use in the observer

Let `T` have one oriented triangle per row and `B` one oriented edge per row. Verify `T B = 0`. For the full recorded edge set, project a flux vector onto the full cycle space to obtain `r`. In Euclidean coordinates take `h = r − Q(Qᵀr)`, with orthonormal columns of `Q` spanning the columns of `Tᵀ`. Check `Bᵀh ≈ 0` and `Th ≈ 0`. Use a rank-revealing solver. Summing squared values of overlapping loop measurements double-counts directions.

For a positive diagonal transport metric `W`, whiten the residual with $W^{-1/2}$ and build the orthonormal triangle basis from $W^{-1/2}T^\top$. Map the remainder back with $W^{1/2}$. In original units check $TW^{-1}h\approx 0$. The dashboard's raw triangle sums and this weighted diagnostic answer distinct questions. Explicitly filling all triangles as faces is an analysis convention. The underlying graph alone supplies no unique choice of faces.

Return to the [study](README.md).
