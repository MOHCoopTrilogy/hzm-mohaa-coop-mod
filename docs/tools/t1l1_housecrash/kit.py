import rast,numpy as np,pickle
from scipy.spatial import cKDTree
from scipy.spatial.transform import Rotation as R
from scipy.optimize import least_squares
ref,_,_=rast.posed('models/vehicles/c47_damage_tail/c47_damage_tail.skd','models/vehicles/c47_damage_tail/c47_damage_tail.skc')
# sample the intact C47 mesh (model space: nose -y, right? wing +-x, up z)
o2,_,_=rast.posed('models/vehicles/c47/c47.skd','models/vehicles/c47/c47.skc')
def samp(o,n=60000,names=None):
    P=[];A=[]
    for s,g in o.items():
        if names and s not in names: continue
        for p,N,uv,I in g: P.append(p[I])
    P=np.concatenate(P); a=np.linalg.norm(np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]),axis=1); r=np.random.default_rng(1); k=r.choice(len(P),n,p=a/a.sum()); u=r.random((n,2)); m=u.sum(1)>1; u[m]=1-u[m]
    return P[k,0]+(P[k,1]-P[k,0])*u[:,:1]+(P[k,2]-P[k,0])*u[:,1:]
print({k:[g[0].min(0).round().tolist()+g[0].max(0).round().tolist() for g in v] for k,v in o2.items()})
full=samp(o2,200000); T=cKDTree(full)
base=np.array([[0,1,0],[0,0,1],[1,0,0]],float)   # X=y Y=z Z=x
out={}
for m,off in [('front',(0,144,-40)),('middle',(0,200,-40)),('tail',(0,60,0)),('wing',(-250,0,0))]:
    k,_,_=rast.posed(f'models/vehicles/c47_destroyed_{m}/c47_destroyed_{m}.skd',None); P=samp(k,4000)
    best=None
    for flip in (np.eye(3),np.diag([-1,1,-1.]),np.diag([-1,-1,1.]),np.diag([1,-1,-1.])):
      for dy in (-400,-200,0,200,400):
        B=flip@base; p0=P@B.T; c=p0.mean(0); t0=np.array(off)+(0,dy,0)
        x=np.zeros(6); x[3:]=t0
        for it in range(40):
            q=R.from_rotvec(x[:3]).apply(p0-c)+c+x[3:]; d,i=T.query(q); w=d<np.quantile(d,.7)
            f=lambda y: np.clip((R.from_rotvec(y[:3]).apply(p0[w]-c)+c+y[3:]-full[i[w]]),-200,200).ravel()
            s=least_squares(f,x,x_scale=[.01]*3+[10]*3); 
            if np.abs(s.x-x).max()<.05: x=s.x; break
            x=s.x
        q=R.from_rotvec(x[:3]).apply(p0-c)+c+x[3:]; d,_=T.query(q); sc=np.quantile(d,.7)
        if best is None or sc<best[0]:
            M=R.from_rotvec(x[:3]).as_matrix(); best=(sc,np.median(d),M@B,c-M@c+x[3:],np.degrees(x[:3]).round(1),x[3:].round(),np.diag(flip),dy)
    print(m,best[0].round(1),best[1].round(1),best[4:]); out[m]=(best[2],best[3])
pickle.dump(out,open('kit.pkl','wb'))
