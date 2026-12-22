"""Independent rational verification for the load note, using only the standard library."""
from fractions import Fraction as Q
from functools import lru_cache
from itertools import product
from math import prod

if not __debug__:
    raise SystemExit("Assertions must be enabled")

@lru_cache(None)
def words(m):
    if m < 3:
        return [('*',), ('1*', '01'), ('*1*', '101')][m]
    return tuple(s + w for s, d in (('*1', 2), ('101', 3)) for w in words(m-d))

def covers():
    # Expand each cube completely. Require exact partition for the default covers.
    for m in range(16):
        seen = set()
        for w in words(m):
            assert len(w) == m+1
            for t in product(*['01' if x == '*' else x for x in w]):
                x = ''.join(t)
                assert '00' not in x and x not in seen
                seen.add(x)
        assert seen == {x for i in range(2**(m+1))
                        if '00' not in (x := format(i, '0%db' % (m+1)))}
    assert {s for s in ('00','01','10','11') if s[0]=='1' or s[1]=='1'} == {'01','10','11'}
    print("Default covers m=0..15 partition all admissible strings. W15 words", len(words(15)))

@lru_cache(None)
def partitions(n, low=1):
    if not n:
        return ((),)
    return tuple((x,)+r for x in range(low,n+1) for r in partitions(n-x,x))

def profiles(l):
    # f and t count forced ones accounting for one and two demands.
    for z in range(l+1):
        for t in range((l-z)//2+1):
            for f in range(l-z-2*t+1):
                for blocks in partitions(l-z-f-2*t):
                    yield z, f, t, blocks

def tables(k, a, b, h):
    # Rows: normalized mass, then (charge / total mass, incident demands)
    # per position. Read all words in both directions explicitly.
    @lru_cache(None)
    def block(m, alt=Q(0)):
        assert 0 <= alt <= 1 and (m == 1 or not alt)
        mass = Q(0)
        weight = [Q(0)]*(m+1)
        for prob, cover in [(1-alt, words(m)), (alt, ('1*','*1'))]:
            if not prob:
                continue
            for s in cover:
                for w in (s, s[::-1]):
                    p = prob * a**w.count('0') * b**w.count('1') / 2
                    mass += p
                    for i,x in enumerate(w):
                        weight[i] += p*{'0':h, '1':1, '*':0}[x]
        return mass/a**m, tuple((x/mass,1+int(0<i<m)) for i,x in enumerate(weight))
    return block

def strict(a,b,h,T):
    gap = 1+h+T-a-b*h
    assert gap > 0 and gap**2 < 4*a*b*h
    return 4*a*b*h-gap**2

def local():
    a,b,h,M,L0,L,U = map(Q, ('.697','.376','.51','.55361','.03216','.032648','1.392'))
    c = 1/(1-Q('1.4')*a**15)
    cap = 15*h+30*M
    assert c > 1 and M>h>0
    block = tables(15,a,b,h)
    P = [block(m)[0] for m in range(16)]
    assert min(P[4:]) >= 1 and max(P[1:4]) <= 1
    assert P[1] < 1 and max(x for x,j in block(1)[1]) > M
    totals, ratios = [], {}
    maxmass = maxdelta = maxslope = Q(0)
    for l in (14,15):
        count = roles = 0
        for z,f,t,bl in profiles(l):
            if f+t > 2*z+1:
                continue
            count += 1
            N = sum(max(0,m-3) for m in bl)
            R = prod(P[m] for m in bl if m>=4)
            p = b**(f+t) / a**(f+2*t) * prod(P[m] for m in bl)
            maxmass = max(maxmass,p)
            assert 0 < p <= R <= 1+L*N and p < U
            if N:
                maxslope = max(maxslope, (R-1)/N)
            if l==14:
                assert (R-a)*p/R <= a*L*N + (1-a)*U
            # Test each distinct incidence, including every bit of each block.
            # Total charge includes multiplicities of equal blocks.
            charges = [(h,h)]*int(z>0)+[(1,M)]*int(f>0)+[(1,2*M)]*int(t>0)
            total = z*h + f+t
            for m in bl:
                for x,j in block(m)[1]:
                    charges.append((x,j*M))
                    total += x
            roles += len(charges)
            top = max(p*x/bound for x,bound in charges)
            assert top <= 1+L0*N and top <= R
            if N:
                maxdelta = max(maxdelta,(top-1)/N)
            if l==15 and f+t<=2*z:
                ratios[z] = max(ratios.get(z,0),p*total)
        totals.append(count)
        print("local size",l,"profiles",count,"roles",roles)
    assert sum(totals)==5552 and set(ratios)==set(range(16))
    # Balanced mixtures have mean z = 15/2 and two sets per bit.
    avg = max(((2*j-15)*ratios[i]+(15-2*i)*ratios[j])/((j-i)*cap)
              for i in range(8) for j in range(8,16))
    assert avg < Q('.866')
    print("max normalized mass, role slope, run slope, balanced average / cap",
          *(f"{float(x):.10f}" for x in (maxmass,maxdelta,maxslope,avg)))
    T = c*a**15*(cap+14*M*L0)
    print("W <= 14 squared margin",format(float(strict(a,b,h,T)),'.10g'))
    # Equal dual weights on bit inequalities alone at p=.3.
    S = Q('.866')*c*a**15*cap
    assert S < 1-h and Q('.21')*(1+S/h)<a*b
    extra = 15*(1-a)*c*U*a**14
    unit = c*a**15*L
    assert extra < Q('.04066') and unit < Q('.000146239')
    assert extra + 13398*unit < 2 <= extra + 13399*unit
    print("N=13397, 13398, 13399 miss bounds",
          *(f"{float(extra+n*unit):.10f}" for n in (13397,13398,13399)))

def ranges(k,even,odd,params):
    a,b,h,alpha,beta,gamma,d = map(Q,params.split())
    assert min(a,b,h,alpha,beta)>0 and beta<=gamma and gamma*a**k<1 and 0<=d<=1
    c = 1/(1-gamma*a**k)
    T = k*c*a**k*(2*alpha+h*beta)
    print("k",k,"squared margin",format(float(strict(a,b,h,T)),'.10g'))
    block = tables(k,a,b,h)
    def g(m):
        return block(m)[0]*a**m
    ratios = [(a,b),(Q(0),Q(1))]
    for m in range(1,k+1):
        ratios.append((a*b*g(max(0,m-2))/g(m),b*g(m-1)/g(m)))
    delta = a*(1+b)
    assert max(min(x+y*v,v+w*x) for x,y in ratios for v,w in ratios) == delta < 1
    def bounds(l):
        worst = {(m,f):Q(0) for m in range(l+1) for f in range(2)}
        count = 0
        for z,f,t,bl in profiles(l):
            count += 1
            prob = (d if z else Q(1)) if bl.count(1)==1 else Q(0)
            active = inactive = b**(f+t)/a**(f+2*t)
            r = max(Q(int(f>0)),Q(int(t>0),2))
            for m in bl:
                p,charges = block(m,prob if m==1 else Q(0))
                active *= p
                inactive *= block(m)[0]
                r = max(r,*(x/j for x,j in charges))
            H = beta if z else gamma
            u = min(Q(1), a**(k-l)*H/active)
            if r:
                u = min(u,a**(k-l)*alpha/(active*r))
            assert 0 < u <= 1 and u*active*a**l <= H*a**k
            assert u*active*a**l*r <= alpha*a**k
            key = (l-z,int(not f+t and 1 in bl))
            worst[key] = max(worst[key],(1-u)*c*a**l*inactive)
        def cost(x):
            return max((worst[m,e]*x**j+worst[l-m,j]*x**e)/2
                       for m,e in worst for j in range(2))
        p,p0 = cost(delta),cost(Q(1))
        print("  size",l,"profiles",count,"discounted / raw",
              f"{float(p):.12f}",f"{float(p0):.12f}")
        return p,p0
    p,p0 = bounds(k)
    q,q0 = bounds(k-1)
    assert 0<p<=p0<=q0 and p<=q<=q0
    correction = k*(q0-p)+2*k*(p0-p)
    assert (2*k+4)*q0 < 2
    assert even*p < 2 <= (even+2)*p
    assert odd*p+correction < 2 <= (odd+2)*p+correction
    print("  inclusive even / odd", even, odd, "miss bounds",
          *(f"{float(x):.10f}" for x in (even*p,odd*p+correction)))

if __name__ == '__main__':
    covers()
    local()
    ranges(15,3986,3921,".70507927 .36638619 .5178966 .4515293 .8826315 .90306 .8755634")
    ranges(13,492,479,".6877867 .3526938 .50122 .181359 .481035 .481035 1")
    ranges(11,184,179,".666601 .336946 .494945 .00009 .08326 .08326 0")
