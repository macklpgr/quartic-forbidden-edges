"""The 54-vertex example in Section 1.1. Avoiding 14 spaced green edges forces the given tour."""
from itertools import combinations

if not __debug__:
    raise SystemExit("Assertions must be enabled")

N = 54
R = (0, 23, 19, 15, 25)
S = (53, 36, 32, 28, 38)
SECTIONS = [
    (3, 1, 7), (42, 40, 46), (5, 13, 9), (44, 52, 48), (8, 4, 11),
    (47, 43, 50), (10, 6, 2, 12), (49, 45, 41, 51), (16, 14, 20),
    (29, 27, 33), (18, 26, 22), (31, 39, 35), (21, 17, 24), (34, 30, 37)]
BLOCK = [(2, 0, 6), (4, 12, 8), (7, 3, 10), (9, 5, 1, 11)]

def edge(a, b):
    assert a != b
    return min(a, b), max(a, b)

def cycle(p):
    return [edge(p[i-1], p[i]) for i in range(len(p))]

def neighbours(vertices, edges):
    adj = {v: set() for v in vertices}
    for a, b in edges:
        adj[a].add(b)
        adj[b].add(a)
    return adj

def spanning_paths(adj, start, end):
    """List every spanning path. A dead vertex away from the tip stops a branch."""
    found = []
    def extend(path, left):
        tip = path[-1]
        if tip == end:
            if not left:
                found.append(tuple(path))
            return
        for v in left:
            if len(adj[v] & (left | {tip})) < (1 if v == end else 2):
                return
        for v in sorted(adj[tip] & left):
            extend(path+[v], left-{v})
    extend([start], frozenset(adj)-{start})
    return found

# The construction, compared with translates of the 13-vertex block.
copies = [[tuple(x+t for x in p) for p in BLOCK] for t in (1, 14, 27, 40)]
A, M, L, D = copies
assert R == (0,)+M[3] and S == (53,)+L[3]
assert SECTIONS == [p for i in range(4) for p in (A[i], D[i])] + \
    [p for i in range(3) for p in (M[i], L[i])]

# A simple quartic graph with green circuits of lengths 5, 5, 44.
Z = sum(SECTIONS, ())
red = cycle(range(N))
green = cycle(R)+cycle(S)+cycle(Z)
assert sorted(R+S+Z) == list(range(N))
assert len(set(red+green)) == 2*N
G = neighbours(range(N), red+green)
assert all(len(G[v]) == 4 for v in G)

# The bans, their spacing and the red edge from R to S.
bans = {edge(p[-1], q[0]) for p, q in zip(SECTIONS, SECTIONS[1:]+SECTIONS[:1])}
marks = [i for i, f in enumerate(cycle(Z)) if f in bans]
gaps = [(b-a-1) % len(Z) for a, b in zip(marks, marks[1:]+marks[:1])]
assert len(bans) == len(marks) == 14 and min(gaps) == 2
assert edge(0, 53) in red
print("54 vertices, circuits", len(R), len(S), len(Z), "bans", len(bans),
      "least spacing", min(gaps))

# The block: direct search, then all sets of green edges. For a chosen set
# the prefix cuts determine the red edges of a path from 0 to 12.
chords = [edge(a, b) for p in BLOCK for a, b in zip(p, p[1:])]
line = [(i, i+1) for i in range(12)]
assert spanning_paths(neighbours(range(13), line+chords), 0, 12) == [tuple(range(13))]
good = []
for k in range(len(chords)+1):
    for X in combinations(chords, k):
        kept = [(i, i+1) for i in range(12) if sum(a <= i < b for a, b in X) % 2 == 0]
        if len(kept)+k != 12:
            continue
        adj = neighbours(range(13), kept+list(X))
        seen, stack = {0}, [0]
        while stack:
            for v in adj[stack.pop()]-seen:
                seen.add(v)
                stack.append(v)
        if len(seen) == 13 and max(map(len, adj.values())) <= 2:
            good.append(X)
assert good == [()]
print("block: 1 spanning path from 0 to 12, also after", 2**len(chords), "sets")

# The entire allowed graph. A tour uses two of the edges at 0. Removing each
# possible edge at 0 in turn lists every tour once in each direction.
allowed = set(red+green)-bans
H = neighbours(range(N), allowed)
tours = set()
for v in H[0]:
    J = {u: set(w) for u, w in H.items()}
    J[0].discard(v)
    J[v].discard(0)
    for p in spanning_paths(J, 0, v):
        tours.add(frozenset(cycle(p)))
assert tours == {frozenset(red)}
print("tours avoiding the bans:", len(tours), "with", len(tours-{frozenset(red)}), "different from C")

# Without the bans there is another tour, even through 53--0.
other = list(range(53, 37, -1))+[28, 29, 27, 26, 25, 24, 23, 22, 31, 32, 33, 34,
         30, 37, 36, 35]+list(range(21, -1, -1))
assert sorted(other) == list(range(N)) and set(cycle(other)) <= set(red+green)
assert edge(0, 53) in cycle(other) and set(cycle(other)) != set(red)
print("a second tour of the full graph uses", len(bans & set(cycle(other))), "of the bans")

# Closing the sections separately gives a simple quartic graph with 16 circuits.
closed = red+cycle(R)+cycle(S)+[f for p in SECTIONS for f in cycle(p)]
assert len(set(closed)) == len(closed) == 2*N
assert set(closed)-{edge(p[0], p[-1]) for p in SECTIONS} == allowed
print("closed sections: simple, circuits", 2+len(SECTIONS))
