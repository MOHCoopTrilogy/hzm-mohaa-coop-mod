"""the house's window panes as the map has them: polygons cut from the facade by texture rectangle -> one entry per window"""
import numpy as np,bspgeo,pickle
LO,HI=np.array((-7300,-3000,-6720)),np.array((-5950,-1780,-5650))
def polys():
    for i,nm,typ,v,idx,lm,wh in bspgeo.surfs(LO,HI):
        if 'textures/common/' in nm or typ==2 or 'TAnat' in nm or 'treeline' in nm: continue
        for q in idx:
            q=list(q); yield nm,v['p'][q].astype(float),v['uv'][q].astype(float),v['n'][q[0]].astype(float)
def cut(poly,ax,val,sg):
    out=[]
    for k in range(len(poly)):
        a,b=poly[k],poly[(k+1)%len(poly)]; da=sg*(a[1][ax]-val); db=sg*(b[1][ax]-val)
        if da>=0: out.append(a)
        if (da>0)!=(db>0) and abs(da-db)>1e-9: s=da/(da-db); out.append((a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s))
    return out
R={'strctrset_1d':(.418,.612,.005,.53),'window32_p1':(0,1,0,1),'wndwset_1':(0,1,0,1)}
def windows():
    W=[]
    for nm,P,UV,N in polys():
        k=nm.split('/')[-1].lower()
        if k not in R or max(N[0],N[1])<.85: continue
        u0,u1,v0,v1=R[k]; lo=np.floor(UV.min(0)-1e-3); hi=np.ceil(UV.max(0)+1e-3)
        for i in range(int(lo[0]),int(hi[0])):
            for j in range(int(lo[1]),int(hi[1])):
                p=[(P[c],UV[c]-np.array((i,j))) for c in range(3)]
                for a,v,s in ((0,u0,1),(0,u1,-1),(1,v0,1),(1,v1,-1)):
                    if len(p)>2: p=cut(p,a,v,s)
                if len(p)<3: continue
                c=np.mean([q[0] for q in p],0)
                for w in W:
                    if w['k']==k and np.dot(w['N'],N)>.99 and abs((c-w['c'])@N)<3 and (k!='strctrset_1d' and np.linalg.norm(c-w['c'])<75 or k=='strctrset_1d' and np.linalg.norm(c-w['c'])<70): w['p'].append(p); A=np.array([q[0] for r in w['p'] for q in r]); w['c']=(A.min(0)+A.max(0))/2; break
                else: W.append(dict(k=k,N=N,c=c,p=[p]))
    for w in W: A=np.array([q[0] for r in w['p'] for q in r]); w['lo'],w['hi']=A.min(0),A.max(0); w['c']=(w['lo']+w['hi'])/2
    return [w for w in W if (w['hi']-w['lo']).max()>25]
if __name__=="__main__":
    W=windows(); pickle.dump(W,open('win.pkl','wb'))
    for w in sorted(W,key=lambda w:(-w['N'][0].round(),w['c'][1])): print(w['k'][:8],w['N'].round(2),w['lo'].round(),(w['hi']-w['lo']).round(),len(w['p']))
    from collections import defaultdict
    D=defaultdict(list)
    for nm,P,UV,N in polys():
        if 'shngl' in nm and N[2]>.2 and N[0]>.2: D[tuple(N.round(2)),int(round(P[0]@N))].append(P)
    for k,L in sorted(D.items(),key=lambda t:-len(t[1])):
        A=np.array(L); ar=np.linalg.norm(np.cross(A[:,1]-A[:,0],A[:,2]-A[:,0]),axis=1).sum()/2
        if ar>15000: print(k,len(L),int(ar),A.reshape(-1,3).min(0),A.reshape(-1,3).max(0))
