"""the skin of the corner in pieces that fall (and two that hang on and come down later), and the furrow"""
import numpy as np,pickle
from genhole import wing,F,h1,vn
from skdout import write
import choreo as C
rng=np.random.default_rng(5)
SHORT={'textures/mohtest/argent2d2':'cw_stone','textures/mohcommon/strctrset_1d':'cw_win','textures/mohtest/shngl1':'cw_roof'}
#  name, seed point, falls at (s after the wing's blow; >50 = hangs on), velocity, spin
SEED=[((-6168,-1850,-6110),.00,(120,90,60),(80,10,-60)),((-6168,-1950,-6120),.05,(150,20,20),(95,-12,30)),((-6168,-2050,-6130),.22,(110,-10,0),(70,14,20)),
((-6230,-1880,-6010),.02,(60,120,160),(60,30,-90)),((-6240,-1990,-6000),.10,(140,30,120),(85,-20,40)),((-6240,-2070,-6010),55,(90,-20,10),(60,8,30)),
((-6330,-1860,-5920),.06,(10,130,180),(-30,60,-100)),((-6340,-1980,-5900),.20,(70,60,70),(75,-30,-30)),((-6430,-1850,-5810),59,(40,110,20),(20,20,-70)),
((-6260,-1812,-6130),.04,(20,160,40),(10,-20,-110)),((-6380,-1812,-6060),.14,(-10,120,20),(-20,20,-80)),((-6440,-1812,-6130),.30,(0,90,0),(0,10,-60))]
Sd=np.array([s[0] for s in SEED],float); T=[[] for _ in SEED]; ZC=-6190.
for nm,P,UV,N in wing():
    if N[0]<-.3 and 'shngl' not in nm or N[1]<-.5: continue
    if 'shngl' in nm and N[2]<.2: continue
    if 'shngl' in nm and N[0]<-.2: continue
    L=np.linalg.norm(P-np.roll(P,-1,0),axis=1).max(); n=max(1,int(np.ceil(L/34.)))
    for i in range(n):
        for j in range(n-i):
            for s in ([(i,j),(i+1,j),(i,j+1)],[(i+1,j),(i+1,j+1),(i,j+1)]):
                if s[0][0]+s[0][1]+1>n-(1 if len(s)and s[1]==(i+1,j+1) else 0): continue
                b=np.array([(1-(a+c)/n,a/n,c/n) for a,c in s]); q=b@P; c=q.mean(0)
                if c[2]<ZC or F(c)[0]>-.0: continue
                w=c+12*(np.array((vn(np.array([c[2]/19]),31)[0],vn(np.array([c[1]/17]),32)[0],vn(np.array([c[0]/23]),33)[0]))-.5)*2
                T[int(np.linalg.norm(Sd-w,axis=1).argmin())].append((nm,q,b@UV,N))
out=[]
for k,tt in enumerate(T):
    if not tt: print('empty',k); continue
    c=np.mean([t[1].mean(0) for t in tt],0); G={}; E={}
    def add(m,p,n,u): G.setdefault(m,[[],[],[],[]]); g=G[m]; i=len(g[0]); g[0]+=list(p); g[1]+=[n]*len(p); g[2]+=list(u); g[3]+=[(i,i+1,i+2)]+([(i,i+2,i+3)] if len(p)==4 else [])
    for nm,q,u,N in tt:
        m=SHORT.get(nm.lower(),'cw_wall'); add(m,q-c,N,u); d=N*11
        add('r_board' if 'roof' in m else 'r_wall',q[::-1]-c-d,-N,u[::-1])
        for a in range(3):
            x,y=q[a],q[(a+1)%3]; kx,ky=tuple(x.round(1)),tuple(y.round(1))
            if (ky,kx) in E: del E[ky,kx]
            else: E[kx,ky]=(x,y,d,N)
    for (x,y,d,N) in E.values(): e=np.cross(y-x,N); L=np.linalg.norm(y-x)/50; add('o_beam' if h1(x[2],3)<.4 else 'r_wall',np.array((x,y,y-d,x-d))-c,e/(np.linalg.norm(e)+1e-9),np.array(((0,0),(L,0),(L,.2),(0,.2))))
    G={m:[tuple(map(np.array,g))] for m,g in G.items()}
    nm='hc_chunk%d'%(len(out)+1); write(nm,G,'a piece of the farmhouse corner that falls'); out.append((nm,c,SEED[k][1],SEED[k][2],SEED[k][3],G))
pickle.dump(out,open('chunks.pkl','wb'))
# ---- the furrow: from the first touch to the house, with thrown-up edges; three lengths of it
pts=[]; 
for t in np.arange(C.TF-.02,C.TH+.02,.03):
    xy,w=C.slide(max(t,C.TF)); pts.append(xy+np.array((0,0)))
pts=np.array(pts); pts=np.concatenate([[pts[0]+(120,21),pts[0]+(60,10)],pts]); D=np.gradient(pts,axis=0); D/=np.linalg.norm(D,axis=1)[:,None]; Nn=np.stack([-D[:,1],D[:,0]],1); s=np.concatenate([[0],np.cumsum(np.linalg.norm(np.diff(pts,axis=0),axis=1))])
prof=[(-118,-3),(-92,9),(-70,21),(-52,10),(-24,2.6),(0,3.4),(24,2.6),(52,11),(72,22),(94,8),(120,-3)]; row=[]
for i,(p,n) in enumerate(zip(pts,Nn)):
    e=min(1,i/5.); r=[]
    for j,(o,h) in enumerate(prof):
        k=.6+.8*h1(i*1.7,j+40); q=p+n*o*(.85+.3*vn(np.array([s[i]/90+j*7]),50)[0])*(.45+.55*e); r.append((np.array((q[0],q[1],C.gz(*q)+(h*k*e if h>0 else h))),np.array((o/128+.5,s[i]/170))))
    row.append(r)
nseg=3; cut=np.linspace(0,len(row)-1,nseg+1).astype(int); fur=[]
for g in range(nseg):
    a,b=cut[g],cut[g+1]; V=np.array([x[0] for r in row[a:b+1] for x in r]); U=np.array([x[1] for r in row[a:b+1] for x in r]); m=len(prof)
    TT=[t for i in range(b-a) for j in range(m-1) for t in ((i*m+j,i*m+j+1,(i+1)*m+j),(i*m+j+1,(i+1)*m+j+1,(i+1)*m+j))]
    N=np.zeros_like(V); 
    for t in TT: cr=np.cross(V[t[1]]-V[t[0]],V[t[2]]-V[t[0]]); cr=cr if cr[2]>0 else -cr; N[list(t)]+=cr
    N/=np.linalg.norm(N,axis=1)[:,None]; c=V.mean(0)+np.array((0,0,60)); write('hc_furrow%d'%(g+1),{'furrow':[(V-c,N,U,TT)]},'the ploughed-up earth'); fur.append((c,C.TF+(C.TH-C.TF)*(g+.55)/nseg,V,U,TT))
pickle.dump(fur,open('furrow.pkl','wb'))
