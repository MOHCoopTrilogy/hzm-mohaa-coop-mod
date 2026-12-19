import numpy as np, math
from collections import defaultdict
def earclip(P):
    n=len(P); idx=list(range(n)); T=[]
    def cr(a,b,c): return (b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
    A=sum(P[i][0]*P[(i+1)%n][1]-P[(i+1)%n][0]*P[i][1] for i in range(n))
    if A<0: idx.reverse()
    g=0
    while len(idx)>3 and g<len(idx)*2+5:
        m=len(idx); best=None
        for k in range(m):
            a,b,c=idx[k-1],idx[k],idx[(k+1)%m]
            if cr(P[a],P[b],P[c])<=1e-12: continue
            ok=True
            for j in idx:
                if j in (a,b,c): continue
                p=P[j]
                if cr(P[a],P[b],p)>=-1e-12 and cr(P[b],P[c],p)>=-1e-12 and cr(P[c],P[a],p)>=-1e-12: ok=False;break
            if ok: best=k;break
        if best is None:
            # degenerate: drop the flattest corner
            best=min(range(m),key=lambda k:abs(cr(P[idx[k-1]],P[idx[k]],P[idx[(k+1)%m]])))
            idx.pop(best); g+=1; continue
        T.append((idx[best-1],idx[best],idx[(best+1)%m])); idx.pop(best)
    if len(idx)==3: T.append(tuple(idx))
    return T
def region(tri,fn,keep=1,mx=14.,minarea=30.):
    """tri: 3 x (pos,uv). part where fn<0 (keep) as triangles, and the cut edges [(pos,uv),(pos,uv)]"""
    P=np.array([c[0] for c in tri],float); U=np.array([c[1] for c in tri],float)
    L=np.linalg.norm(P-np.roll(P,-1,0),axis=1).max(); n=max(1,int(math.ceil(L/mx)))
    IJ=[(i,j) for i in range(n+1) for j in range(n+1-i)]; bc=np.array([(1-(i+j)/n,i/n,j/n) for i,j in IJ]); f=fn(bc@P); f=f if keep else -f
    if (f>=0).all(): return [],[]
    if (f<0).all(): return [tri],[]
    ID={q:k for k,q in enumerate(IJ)}; pts={}
    for k in range(len(IJ)): pts[k]=bc[k]
    E=set()
    def add(a,b):
        if (b,a) in E: E.discard((b,a))
        else: E.add((a,b))
    for i in range(n):
        for j in range(n-i):
            S=[(ID[i,j],ID[i+1,j],ID[i,j+1])]
            if i+j<n-1: S.append((ID[i+1,j],ID[i+1,j+1],ID[i,j+1]))
            for s in S:
                poly=[]
                for k in range(3):
                    a,b=s[k],s[(k+1)%3]
                    if f[a]<0: poly.append(a)
                    if (f[a]<0)!=(f[b]<0):
                        key=('x',min(a,b),max(a,b))
                        if key not in pts: t=f[a]/(f[a]-f[b]); pts[key]=bc[a]+(bc[b]-bc[a])*t
                        poly.append(key)
                for k in range(len(poly)): add(poly[k],poly[(k+1)%len(poly)])
    nx=defaultdict(list)
    for a,b in E: nx[a].append(b)
    loops=[]
    while nx:
        a=next(iter(nx)); lp=[a]; c=a
        while True:
            b=nx[c].pop()
            if not nx[c]: del nx[c]
            if b==a: break
            lp.append(b); c=b
            if c not in nx: break
        loops.append(lp)
    ar2=np.linalg.norm(np.cross(P[1]-P[0],P[2]-P[0])); T=[];cut=[]
    for lp in loops:
        q=[pts[k] for k in lp]; Q=[(b[1],b[2]) for b in q]; m=len(Q)
        A=sum(Q[i][0]*Q[(i+1)%m][1]-Q[(i+1)%m][0]*Q[i][1] for i in range(m))/2*ar2
        if A<minarea: continue
        # straight runs to one edge
        keepi=[i for i in range(m) if abs((Q[i][0]-Q[i-1][0])*(Q[(i+1)%m][1]-Q[i][1])-(Q[i][1]-Q[i-1][1])*(Q[(i+1)%m][0]-Q[i][0]))>1e-9]
        W=[(b@P,b@U) for b in q]
        for i in range(m):
            if isinstance(lp[i],tuple) and isinstance(lp[(i+1)%m],tuple): cut.append([W[i],W[(i+1)%m]])
        if len(keepi)<3: continue
        for t in earclip([Q[i] for i in keepi]): T.append([W[keepi[k]] for k in t])
    return T,cut
