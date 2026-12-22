// Fixed red polygon, labelled vertices 0,...,n-1. C++17, one thread.
// A bit in a Mask refers to one chord (at most 135 for n <= 18).
#include <algorithm>
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstdlib>
#ifdef NDEBUG
#error Keep assertions enabled.
#endif
using namespace std;
using Bits = uint64_t;
struct Mask {
    Bits w[3]{};
    void add(int i) { w[i/64] |= Bits(1) << (i%64); }
    Mask& operator|=(const Mask &m) {
        for (int i=0;i<3;i++) w[i] |= m.w[i];
        return *this;
    }
};

int n, all, nchords, limit, id[18][18], u[135], v[135], len[135], red[18];
int deg[18], chosen[18], adj[18], path[18];
int binom[136][4], moves[5], added[4];
Mask single[135], pairBan[9045], tripleBan[400995], symmetry[135];
long long nodes, leaves;
int first(int x) { return __builtin_ctz(x); }
int sizeOf(int x) { return __builtin_popcount(x); }

// Validate every recorded obstruction independently of the path recursion.
// At each vertex the chord degree must equal the number of red cuts there.
// Guess the last red cut and propagate the remaining red decisions.
bool simpleExchange(const int *a,int k) {
    if (k==0 || 2*k>=n) return false;
    int bits[18]={};
    for (int i=0;i<k;i++) {
        if (i && a[i-1]>=a[i]) return false;
        int x=u[a[i]],y=v[a[i]];
        if (y-x<=1 || y-x>=n-1) return false;
        bits[x] |= 1<<y;
        bits[y] |= 1<<x;
    }
    for (int guess : {0,1}) {
        int edges[18], cut=guess;
        copy(bits,bits+n,edges);
        bool valid=true;
        for (int i=0;i<n;i++) {
            cut=sizeOf(bits[i])-cut;
            if (cut<0 || cut>1) { valid=false; break; }
            if (!cut) {
                int j=(i+1)%n;
                edges[i] |= 1<<j;
                edges[j] |= 1<<i;
            }
        }
        if (!valid || cut!=guess) continue;
        int seen=0,open=1;
        while (open) {
            int i=first(open);
            seen |= 1<<i;
            open=(open | edges[i]) & ~seen;
        }
        if (seen==all) return true;
    }
    return false;
}

// Sort a set of k<=4 chords. For every deletion of one chord, record
// the deleted chord as forbidden once all the others have been chosen.
void record(int k) {
    int a[4];
    copy(added,added+k,a);
    sort(a,a+k);
    assert(simpleExchange(a,k));
    moves[k]++;
    for (int i=0;i<k;i++) {
        int rank=0,j=1;
        for (int t=0;t<k;t++) if (i!=t) rank+=binom[a[t]][j++];
        (k==2 ? single : k==3 ? pairBan : tripleBan)[rank].add(a[i]);
    }
}

// Enumerate oriented spanning cycles from vertex 0 in the complete graph.
// The red closing edge, if present, costs nothing.
void exchanges(int x,int unused,int k) {
    if (!unused) {
        if (!(red[x]&1)) {
            if (k==limit) return;
            added[k++]=id[x][0];
        }
        if (k>=2) record(k);
        return;
    }
    int next=unused & (k<limit ? all : red[x]);
    for (;next;next&=next-1) {
        int y=first(next);
        if (red[x]>>y&1) exchanges(y,unused^(1<<y),k);
        else {
            added[k]=id[x][y];
            exchanges(y,unused^(1<<y),k+1);
        }
    }
}

// Over both directions and all origins, minimize the sorted pair of
// clockwise offsets of the green neighbours at the origin, obtaining (d,t).
void orderBans(int d,int t) {
    fill(symmetry,symmetry+nchords,Mask{});
    for (int x=0;x<n;x++) for (int sign : {-1,1}) {
        int e=id[x][(x+sign*d+n)%n];
        for (int r=2;r<t;r++) if (r!=d) {
            int f=id[x][(x+sign*r+n)%n];
            symmetry[e].add(f);
            symmetry[f].add(e);
        }
    }
}

// Check the output path from scratch against the selected chord list.
bool witness() {
    int seen=0,green=0;
    for (int i=0;i<n;i++) {
        int x=path[i],y=path[(i+1)%n];
        if (x<0 || x>=n || y<0 || y>=n || (seen>>x&1)) return false;
        seen |= 1<<x;
        if (abs(x-y)==1 || abs(x-y)==n-1) continue;
        green++;
        bool found=false;
        for (int j=0;j<n;j++) {
            int e=chosen[j];
            if (u[e]==min(x,y) && v[e]==max(x,y)) found=true;
        }
        if (!found) return false;
    }
    return seen==all && green>0 && 2*green<n;
}

bool findTour(int x,int unused,int k) {
    path[n-1-sizeOf(unused)]=x;
    if (2*k>=n) return false;
    if (!unused) return (adj[x]&1) && witness();
    for (int a=adj[x]&unused;a;a&=a-1) {
        int y=first(a);
        if (findTour(y,unused^(1<<y),k+int(!(red[x]>>y&1)))) return true;
    }
    return false;
}

void search(int k,Mask bans) {
    nodes++;
    if (k==n) {
        leaves++;
        copy(red,red+n,adj);
        for (int i=0;i<k;i++) {
            int e=chosen[i];
            adj[u[e]] |= 1<<v[e];
            adj[v[e]] |= 1<<u[e];
        }
        assert(findTour(0,all-1,0));
        return;
    }
    int left=0, allowed[18]={};
    for (int i=0;i<n;i++) if (deg[i]<2) left |= 1<<i;
    for (int i=0;i<3;i++) for (Bits b=~bans.w[i];b;b&=b-1) {
        int e=64*i+__builtin_ctzll(b);
        assert(e<nchords);
        allowed[u[e]] |= 1<<v[e];
        allowed[v[e]] |= 1<<u[e];
    }
    int best=1000,x=-1;
    for (int a=left;a;a&=a-1) {
        int y=first(a),d=sizeOf(left&allowed[y]),need=2-deg[y];
        if (d<need) return;
        int choices=need==2 ? d*(d-1)/2 : d;
        if (choices<best) {best=choices; x=y;}
    }
    assert(x>=0);
    // Branch on the least remaining neighbour of x in a completion.
    for (int a=left&allowed[x];a;a&=a-1) {
        int y=first(a),e=id[x][y];
        bans.add(e);  // also exclude this choice from all later siblings
        Mask go=bans;
        go |= single[e];
        go |= symmetry[e];
        for (int i=0;i<k;i++) {
            int lo=min(e,chosen[i]),hi=max(e,chosen[i]);
            go |= pairBan[lo+binom[hi][2]];
            for (int j=0;j<i;j++) {
                int t=chosen[j], l=min(t,lo),h=max(t,hi),m=lo+hi+t-l-h;
                go |= tripleBan[l+binom[m][2]+binom[h][3]];
            }
        }
        chosen[k]=e;
        deg[x]++; deg[y]++;
        search(k+1,go);
        deg[y]--; deg[x]--;
    }
}

int main(int argc,char** argv) {
    if (argc!=2 || (n=atoi(argv[1]))<5 || n>18) return 2;
    all=(1<<n)-1;
    limit=min(4,(n-1)/2);
    for (int i=0;i<=135;i++) {
        binom[i][1]=i;
        binom[i][2]=i*(i-1)/2;
        binom[i][3]=i*(i-1)*(i-2)/6;
    }
    for (int i=0;i<n;i++) {
        red[i]=(1<<((i+1)%n))|(1<<((i+n-1)%n));
        for (int j=i+2;j<n && j-i<n-1;j++) {
            id[i][j]=id[j][i]=nchords;
            u[nchords]=i; v[nchords]=j;
            len[nchords++]=min(j-i,n-j+i);
        }
    }
    assert(nchords==n*(n-3)/2 && nchords<=135);
    // Verify that the three rank computations have no collisions.
    int count=0;
    for (int z=2;z<nchords;z++) for (int y=1;y<z;y++) for (int x=0;x<y;x++)
        assert(count++==x+binom[y][2]+binom[z][3]);
    count=0;
    for (int y=1;y<nchords;y++) for (int x=0;x<y;x++)
        assert(count++==x+binom[y][2]);
    const int duplicate[]={0,0};
    assert(!simpleExchange(duplicate,2));
    exchanges(0,all-1,0);
    assert(moves[2]==n*(n-3));
    for (int d=2;d<=n/2;d++) {
        Mask base;
        for (int i=0;i<192;i++) if (i>=nchords || len[i]<d) base.add(i);
        for (int t=d+1;t<=n-d;t++) {
            orderBans(d,t);
            int e=id[0][d], f=id[0][t];
            assert(e<f);
            Mask go=base;
            go.add(e); go.add(f);
            go |= single[e]; go |= single[f];
            go |= symmetry[e]; go |= symmetry[f];
            go |= pairBan[e+binom[f][2]];
            chosen[0]=e; chosen[1]=f;
            deg[0]=2; deg[d]=deg[t]=1;
            search(2,go);
            deg[0]=deg[d]=deg[t]=0;
        }
    }
    printf("n=%d oriented moves=%d,%d,%d nodes=%lld leaves=%lld all witnessed\n",
           n,moves[2],moves[3],moves[4],nodes,leaves);
}
