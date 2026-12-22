"""Direct checks of the small graph arguments, independent of transition tracing."""
from itertools import combinations, permutations
from functools import lru_cache

if not __debug__:
    raise SystemExit("Assertions must be enabled")

def edge(x,y):
    return tuple(sorted((x,y)))

def cycle(v):
    return [edge(i,j) for i,j in zip(v,v[1:]+v[:1])]

def tours(n, extra):
    # Distinguish all edge labels, even for a digon or a red parallel.
    pairs = cycle(list(range(n)))+list(extra)
    adj = [[] for _ in range(n)]
    for i,(u,v) in enumerate(pairs):
        adj[u].append((v,i))
        adj[v].append((u,i))
    def search(x,left,path):
        for y,i in adj[x]:
            if not left and y==0 and path[0]<i:
                yield frozenset(path+[i])
            elif y in left:
                yield from search(y,left-{y},path+[i])
    return list(search(0,set(range(1,n)),[]))

def examples():
    extra = cycle([0,2,6,9,5,7,1,4])+cycle([3,8])
    ts = tours(10,extra)
    contains = [t for t in ts if 2 in t and t!=set(range(10))]
    banned = {10+extra.index(e) for e in [(6,9),(5,7),(0,4)]}
    assert len(ts)==68 and len(contains)==35 and all(t&banned for t in contains)
    print("Digon example: 68 tours, 35 alternatives through 2--3, 0 avoiding all three.")
    circuits = [[4,10,12,8],[9,7,0,2],[14,11,3,16,6,1],[5,17,15,13]]
    Q = set(sum(map(cycle,circuits),[]))
    F = {edge(i,j) for i,j in [(4,10),(5,17),(6,16),(7,9),(11,14),(12,8),(15,13)]}
    assert F<=Q and sorted(sum((list(e) for e in F),[]))==list(range(4,18))
    ts = tours(18,sorted(F))
    assert len(ts)==2 and all({0,1,2}<=t for t in ts)
    print("XYXY example: 2 tours with the indicated matching, both straight at 1 and 2.")
    # Reclose the paths 1--3 and 6--10--8 separately (one digon),
    # then compare with the two crosswise closures.
    base = cycle([0,2,4])+cycle([5,7,9])+[(1,3),(6,10),(8,10)]
    families=[]
    for closings in [[(1,3),(6,8)],[(1,6),(3,8)],[(1,8),(3,6)]]:
        families.append({t for t in tours(11,base+closings) if 4 in t and max(t)<20})
    assert len(families[0])>1 and families[0]==families[1]==families[2]
    print("Labelled switch, common tours through 4--5 including the given tour:",len(families[0]))
    # S3 examples in the two-triangle class, including coincident bans.
    cases = 0
    for n in range(10,14):
        left = [3,6,8]+list(range(10,n))
        for order in permutations(left):
            if order[0]>order[-1]:
                continue
            Z = cycle([1,*order])
            extra = cycle([0,2,4])+cycle([5,7,9])+Z
            cand = [t for t in tours(n,extra) if 4 in t and max(t)>=n]
            for f in [i for i,e in enumerate(Z,n+6) if 1 in e]:
                for g in [i for i,e in enumerate(Z,n+6) if 8 in e]:
                    assert any(not t&{f,g} for t in cand)
                    cases+=1
    print("Direct two-triangle ban choices n=10..13:",cases)

def complements(left,red):
    if not left:
        yield ()
        return
    x = min(left)
    for k in range(3,len(left)+1):
        if 0<len(left)-k<3:
            continue
        for tail in permutations(left-{x},k-1):
            if tail[0]>tail[-1]:
                continue
            z = (x,)+tail
            if red.isdisjoint(cycle(z)):
                for rest in complements(left-set(z),red):
                    yield (z,)+rest

def windows():
    for n in range(5,10):
        red = set(cycle(list(range(n))))
        graphs=triple=overlap=0
        @lru_cache(None)
        def through(F,x):
            ts = [t for t in tours(n,F) if (x-1)%n in t]
            assert len(ts)>=2 and len(ts)%2==0 and all(x in t for t in ts)
        for Q in complements(set(range(n)),red):
            graphs+=1
            greens = sum(map(cycle,Q),[])
            ts = [t for t in tours(n,greens) if max(t)>=n]
            assert any(2*sum(i>=n for i in t)<n for t in ts)
            for x in range(n):
                S={(x-1)%n,(x+1)%n}
                W=S|{x}
                if all(set(z)&W for z in Q):
                    assert any({(x-1)%n,x}<=t for t in ts)
                if any(len(z)%2 and not W.intersection(z) for z in Q):
                    continue
                if any(not len(z)%2 and W.intersection(z)=={x} for z in Q):
                    continue
                triple+=1
                F=[]
                odds=0
                for z in Q:
                    cut=[j for j,y in enumerate(z) if y in W]
                    if not cut:
                        F+=list(zip(z[::2],z[1::2]))
                        continue
                    for a,b in zip(cut,cut[1:]+[cut[0]+len(z)]):
                        path=list((z+z)[a+1:b])
                        if len(path)%2:
                            odds+=1
                            if z[a] in S:
                                F.append((z[a],path.pop(0)))
                            else:
                                assert z[b%len(z)] in S
                                F.append((z[b%len(z)],path.pop()))
                        F+=list(zip(path[::2],path[1::2]))
                F=tuple(sorted(edge(*e) for e in F))
                assert set(F)<=set(greens) and 2*len(F)==n-3+odds
                assert all(sum(y in e for e in F)==1 for y in set(range(n))-W)
                if odds<=2:
                    overlap+=1
                    assert 2*len(F)<n
                through(F,x)
        print("n",n,"complements",graphs,"triple constructions",triple,"with strict overlap",overlap)

def match(labels):
    if not labels:
        yield frozenset()
        return
    i=min(labels)
    for j in labels-{i}:
        for rest in match(labels-{i,j}):
            yield rest|{(i,j)}

def connected(P,Q):
    seen={min(min(P))}
    for _ in range(len(P|Q)):
        for i,j in P|Q:
            if i in seen or j in seen:
                seen.update([i,j])
    return len(seen)==2*len(P)

def ports():
    labels=set(range(6))
    M=list(match(labels))
    rows=[sum(int(connected(P,Q))<<i for i,Q in enumerate(M)) for P in M]+[0]
    assert len(set(rows))==16 and all(a^b in rows for a in rows for b in rows)
    tests=0
    for T in M:
        partner = {i:j for x,y in T for i,j in [(x,y),(y,x)]}
        for x,y in combinations(labels,2):
            if partner[x]==y:
                assert all(not connected(T,Q) for Q in M if (x,y) in Q)
                continue
            assert any(connected(T,Q) for Q in M if (x,y) in Q)
            pair=edge(partner[x],partner[y])
            P={e for e in T if x not in e and y not in e}|{pair}
            for Q in match(labels-{x,y}):
                assert connected(T,Q|{(x,y)})==connected(P,Q)
                tests+=1
    print("Six labels: 16 rows including zero, 256 sums, four-label splices",tests)

if __name__=='__main__':
    ports()
    examples()
    windows()
