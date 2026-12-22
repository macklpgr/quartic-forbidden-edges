"""Test the profile-to-event and opposite-experiment steps in small path/cycle models.

Each bit of a truth table below represents one possible bit assignment.
The argument is local to one indexed set. No regularity assumptions are used.
"""
from itertools import combinations
from loads import words

if not __debug__:
    raise SystemExit("Assertions must be enabled")

def sample(n, parity, k):
    path = n%2
    # If n is odd the omitted position is 0. Otherwise arithmetic wraps.
    V = set(range(path,n))
    B = {x for x in V if x%2==parity}
    A = V-B
    adj = {i:{(i-1)%n,(i+1)%n}&V for i in V}
    nums = list(range(1<<len(B)))
    universe = (1<<len(nums))-1
    one = {x:sum(1<<r for r in nums if r>>j&1) for j,x in enumerate(sorted(B))}
    def union(L):
        u = 0
        for x in L:
            u |= x
        return u
    selected = dict(one)
    selected.update({x:universe ^ union(one[b] for b in adj[x]) for x in A})
    more = {b:universe ^ union(selected[x] for x in adj[b]) for b in B}
    assert all(not one[b] & ~more[b] for b in B)
    def decompose(D, bits):
        zeros = D&bits
        demands = {x:adj[x]-zeros for x in D-bits}
        if any(not h for h in demands.values()):
            return None
        forced = {next(iter(h)) for h in demands.values() if len(h)==1}
        edges = {x:h for x,h in demands.items() if not h&forced}
        assert len(forced)<=2*len(zeros)+path
        graph = {v:set() for v in bits}
        for a,b in edges.values():
            graph[a].add(b)
            graph[b].add(a)
        blocks=[]
        for v in sorted(bits):
            if len(graph[v])!=1:
                continue
            seq=[v]
            while graph[seq[-1]]:
                x=seq[-1]
                y=graph[x].pop()
                graph[y].remove(x)
                seq.append(y)
            blocks.append(seq)
        assert sum(len(b)-1 for b in blocks)==len(edges)
        return zeros,forced,blocks

    def mask(seq):
        cases = 0
        for word in words(len(seq)-1):
            atom=universe
            for b,s in zip(seq,word):
                if s!='*':
                    atom &= one[b] if s=='1' else universe ^ one[b]
            assert not cases&atom
            cases |= atom
        return cases

    count=possible=flags=0
    for C in combinations(range(n),k):
        count+=1
        D=set(C)&V
        miss=universe ^ union(selected[x] for x in D)
        actual=miss & ~union(more[b] for b in D&B)
        profile=decompose(D,B)
        if profile is None:
            assert not miss
            continue
        possible+=1
        zeros,forced,blocks=profile
        event=universe ^ union(one[x] for x in zeros)
        for x in forced:
            event &= one[x]
        for seq in blocks:
            assert mask(seq)==mask(seq[::-1])
            event &= mask(seq)
        assert event==miss and event
        if path and set(C)&{0,2,n-2}:
            continue
        opp=decompose(D,A)
        if not opp or opp[1]:
            continue
        for pair in opp[2]:
            if len(pair)!=2:
                continue
            # In the original model the singleton demand of the other
            # assignment is the intervening B vertex, a prescribed zero.
            x, = adj[pair[0]]&adj[pair[1]]
            assert x in zeros
            a,b=(x-2)%n,(x+2)%n
            assert a in B-zeros and b in B-zeros
            for seq in blocks:
                assert a not in seq[1:-1] and b not in seq[1:-1]
                assert not {a,b}<=set(seq)
            assert not actual & one[a] & one[b]
            flags+=1
    return count, possible, flags

if __name__=='__main__':
    for n,k in ((12,3),(13,3),(14,4),(15,4)):
        assert n>2*k+4
        counts = [sample(n,b,k) for b in (0,1)]
        print("selection n",n,"k",k,"sets / possible / opposite singleton tests",
              *map(sum,zip(*counts)))
