"""Verify the two four-mark certificates by pairing stubs *before* colouring.
Slot 4v+i has local number i. The three transition partners are i XOR 1, 2, 3.
"""
from pathlib import Path
from functools import lru_cache

if not __debug__:
    raise SystemExit("Assertions must be enabled")

def read(beta):
    terms = []
    src = Path(__file__).with_name(f"beta{beta}.txt")
    for line in src.read_text().splitlines():
        vs,code = line.split()
        marks = tuple(map(int,vs.split(',')))
        assert len(marks)==len(set(marks))==4 and set(marks)<={0,1,2,4,5,7,8,9}
        k = int(code)
        assert 0<=k<256
        terms.append(tuple((v,1 << ((k>>(2*j+1))&1),1+((k>>(2*j))&1))
                           for j,v in enumerate(marks)))
    assert len(set(terms))==len(terms)==[110,72][beta]
    return terms

def match(s):
    if not s:
        yield ()
    else:
        for i in range(1,len(s)):
            for rest in match(s[1:i]+s[i+1:]):
                yield ((s[0],s[i]),)+rest

# Every edge, including a loop from compression, has two distinct slots.
fixed = [(4*i+1,4*i+4) for i in range(9)]
for a,b,c in [(0,2,4),(5,7,9)]:
    fixed.extend((4*x+2,4*y+3) for x,y in ((a,b),(b,c),(c,a)))

def colour(link):
    # Each node chooses the colour of its four slots with exactly two black.
    # Assign the other end simultaneously. Fix edge 4--5 black.
    c = [-1]*40
    c[17]=c[20]=1
    def rec(v):
        if v==10:
            yield tuple(c)
            return
        j = 4*v
        for m in (3,5,6,9,10,12):
            fresh = []
            for i in range(j,j+4):
                t = (m>>(i-j))&1
                if c[i]>=0:
                    if t!=c[i]:
                        break
                else:
                    c[i]=c[link[i]]=t
                    fresh.append(i)
            else:
                yield from rec(v+1)
            for i in fresh:
                c[i]=c[link[i]]=-1
    yield from rec(0)

def length(link,p,i):
    start = i
    for n in range(1,21):
        j = link[i]
        i = j ^ p[j//4]
        if i==start:
            return n
    raise AssertionError("broken pairing")

def planted(link):
    if link[0]!=37:
        return False
    # Follow Z from slot 2 at vertex 1. It must first return after four
    # steps and enter vertex 8 at slot 3. No restrictions at 3 and 6.
    i = 6
    for step in range(1,5):
        j = link[i]
        if j==34:
            return False
        i = j^1
        if i==6:
            return step==4
    raise AssertionError("unclosed Z")

terms = [read(b) for b in range(2)]
@lru_cache(maxsize=4096)
def transitions(p,beta):
    out = []
    for k,term in enumerate(terms[beta]):
        q = list(p)
        for v,bit,t in term:
            if not p[v]&bit:
                break
            q[v]=t
        else:
            out.append((k,tuple(q)))
    return out

def check():
    bad = [0,0]
    leaks = [0,0]
    planted_count = [0,0]
    mutant = total = 0
    for pairs in match((0,37,6,7,14,15,26,27,34,35)):
        link = [-1]*40
        for i,j in (*fixed,*pairs):
            assert i!=j and link[i]==link[j]==-1
            link[i],link[j] = j,i
        assert min(link)>=0
        plant = planted(link)
        for c in colour(link):
            total += 1
            p = tuple(next(i for i in (1,2,3) if c[v]==c[v+i]) for v in range(0,40,4))
            base = plant and all(x==int(i%4<2) for i,x in enumerate(c))
            for beta in range(2):
                good = not c[7] and not c[34+beta] and length(link,p,17)==10
                if not good:
                    bad[beta]+=1
                elif not base:
                    continue
                parity = last = 0
                for k,q in transitions(p,beta):
                    if length(link,q,17)==20:
                        parity ^= 1
                        if k==len(terms[beta])-1:
                            last=1
                if base:
                    assert good and parity==1
                    planted_count[beta]+=1
                else:
                    leaks[beta]+=parity
                    if beta:
                        mutant += parity^last
    for b in range(2):
        print("beta",b,"terms",len(terms[b]),"total",total,"good",total-bad[b],
              "bad",bad[b],"bad nonzero",leaks[b],"planted ones",planted_count[b])
        assert (total,bad[b],leaks[b],planted_count[b])==(41520,35736,0,24)
    assert mutant==1616
    print("Removing the final beta=1 term gives",mutant,"bad nonzero values.")

if __name__=='__main__':
    check()
