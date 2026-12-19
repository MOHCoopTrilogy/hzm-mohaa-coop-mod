import numpy as np,pickle,rast
from skdout import write
C=np.array([[0,-1,0],[1,0,0],[0,0,1.]])*.52      # c47 model (nose -y, left +x) -> forward +x, left +y, world units
kit=pickle.load(open('kit.pkl','rb')); out={}
o,_,_=rast.posed('models/vehicles/c47/c47.skd','models/vehicles/c47/c47.skc')
g={'hull':[],'prop':[]}
R=C/.52
for s,G in o.items():
    for P,N,UV,T in G: g['prop' if 'Prop' in s else 'hull'].append((P@C.T,N@R.T,UV,T))
# the stock file's prop discs stand at 0,0: to the two engines (nacelle noses)
for P,N,UV,T in o['C47']:
    pass
pickle.dump(g,open('plane_raw.pkl','wb'))
parts={}
for n in('front','middle','tail','wing'):
    M,t=kit[n]; k,_,_=rast.posed(f'models/vehicles/c47_destroyed_{n}/c47_destroyed_{n}.skd',None); P,N,UV,T=k['C47_Des'][0]
    parts[n]=((P@M.T+t)@C.T,N@M.T@R.T,UV,T)
for n in('engine',):
    k,_,_=rast.posed(f'models/vehicles/c47_destroyed_{n}/c47_destroyed_{n}.skd',None); P,N,UV,T=k['C47_Des'][0]; parts[n]=(P*.52,N,UV,T)
piv={}
for n,(P,N,UV,T) in parts.items():
    a=np.linalg.norm(np.cross(P[T[:,1]]-P[T[:,0]],P[T[:,2]]-P[T[:,0]]),axis=1); c=(P[T].mean(1)*a[:,None]).sum(0)/a.sum()
    if n=='front': c=np.array((250.,0.,0.))
    if n=='middle': c=np.array((c[0],0.,20.))
    piv[n]=c; write('hc_p'+n,{'wreck':[(P-c,N,UV,T)]},'the wrecked C-47, '+n+' (the stock c47_destroyed kit put together)')
    print(n,'pivot',c.round(1))
write('hc_plane',g,'the burning C-47 in flight')
pickle.dump((parts,piv,g),open('plane.pkl','wb'))
