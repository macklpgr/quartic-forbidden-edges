"""The 15-vertex graph in Section 10 has one spanning path from 1 to 15."""
from itertools import combinations

if not __debug__:
    raise SystemExit("Assertions must be enabled")

RED = [(i, i+1) for i in range(1, 15)]
CHORDS = [(1, 10), (2, 4), (5, 11), (6, 15), (7, 9), (12, 14), (3, 8), (8, 13), (3, 13)]

def neighbours(edges):
    adj = {v: set() for v in range(1, 16)}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj

G = neighbours(RED+CHORDS)
assert len(set(RED+CHORDS)) == 23
assert {v: len(G[v]) for v in G if len(G[v]) != 3} == {1: 2, 15: 2, 3: 4, 8: 4, 13: 4}

# Direct search over every unused neighbour.
def paths(path):
    if path[-1] == 15:
        return [path] if len(path) == 15 else []
    return [p for v in sorted(G[path[-1]]-set(path)) for p in paths(path+[v])]

assert paths([1]) == [list(range(1, 16))]

# Every set of chords. Each prefix cut then determines its red edge.
degrees = connected = 0
for k in range(len(CHORDS)+1):
    for X in combinations(CHORDS, k):
        kept = [(i, j) for i, j in RED if sum(a <= i < b for a, b in X) % 2 == 0]
        adj = neighbours(kept+list(X))
        if any(len(adj[v]) != (1 if v in (1, 15) else 2) for v in adj):
            continue
        degrees += 1
        seen, stack = {1}, [1]
        while stack:
            for v in adj[stack.pop()]-seen:
                seen.add(v)
                stack.append(v)
        if len(seen) == 15:
            connected += 1
            assert not X
assert connected == 1

# The substitutions x,y used in the proof, with their stated reasons.
for x, y in ((10, 1), (6, 15), (4, 2), (9, 7), (14, 12), (5, 11)):
    assert G[x] == {x-1, x+1, y}
    if (x, y) != (5, 11):
        assert y in (1, 15) or G[y] & {x-1, x+1}
print("seed: 1 spanning path from 1 to 15.", 2**len(CHORDS), "chord sets,",
      degrees, "with path degrees,", connected, "connected")
