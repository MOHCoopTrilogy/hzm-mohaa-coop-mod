"""the rooms' walls: own textures, stock material with light from the gap, soot and firelight baked in. jpg 512 wide + a glow map"""
import numpy as np,io,math,os
from PIL import Image
import paks
OUT=r"H:\hzm_work\wt_t1l1crash\textures\coop_fx\housecrash"
rng=np.random.default_rng(3)
def tex(n):
    for e in ('.jpg','.tga'):
        try: return np.asarray(Image.open(io.BytesIO(paks.read('textures/'+n+e))).convert('RGB'),float)/255
        except KeyError: pass
    raise KeyError(n)
def tile(n,x,y,sx,sy=None):
    t=tex(n); h,w=t.shape[:2]; sy=sy or sx; u=(x/sx*w)%w; v=(y/sy*h)%h; i=u.astype(int);j=v.astype(int); fu=(u-i)[...,None];fv=(v-j)[...,None]; i1=(i+1)%w;j1=(j+1)%h
    return (t[j,i]*(1-fu)+t[j,i1]*fu)*(1-fv)+(t[j1,i]*(1-fu)+t[j1,i1]*fu)*fv
def noise(x,y,s,seed):
    r=np.random.default_rng(seed).random((64,64)); a,b=x/s,y/s; i=np.floor(a).astype(int);j=np.floor(b).astype(int); f=a-i;g=b-j; f=f*f*(3-2*f);g=g*g*(3-2*g); R=lambda p,q:r[q%64,p%64]
    return (R(i,j)*(1-f)+R(i+1,j)*f)*(1-g)+(R(i,j+1)*(1-f)+R(i+1,j+1)*f)*g
def fbm(x,y,s,seed): return sum(noise(x,y,s/2**k,seed+k)*.5**(k+1) for k in range(4))/.9375
def bake(name,o,u,v,kind,room,k):
    """o corner, u,v edge vectors (world); kind back/side/gab/ceil; room dict z0,z1,xf,y1"""
    o,u,v=(np.asarray(a,float) for a in (o,u,v)); lu,lv=np.linalg.norm(u),np.linalg.norm(v); W=512; H=512 if lv>240 else 256
    a,b=np.meshgrid((np.arange(W)+.5)/W,(np.arange(H)+.5)/H); P=o+a[...,None]*u+b[...,None]*v; n=np.cross(u,v); n/=np.linalg.norm(n)
    c=np.array((-6380,-1980,(room['z0']+room['z1'])/2)); n=n if np.dot(c-o,n)>0 else -n
    X=a*lu; Z=b*lv; h=room['z1']-room['z0']
    if kind=='ceil': A=tile('algiers/jh_woodwall_1',P[...,1],P[...,0],150)*.75
    elif k=='s0':
        A=tile('mohtest/plasterwal1brk',X,Z,190,-190); m=fbm(X,Z,60,11)>.60; A[m]=tile('algiers/jh_brick3',X,Z,90,-90)[m]*.8; A*=np.where(Z<34,.62,1)[...,None]
    elif k=='s1':
        A=tile('mohtest/wlppr_red' if kind!='gab' else 'mohtest/wlpprbg1_tan',X,Z,46,-46)*np.array((.72,.62,.55)); g=A.mean(-1,keepdims=True); A=A*.55+g*.45*np.array((1.15,.95,.8))
        m=(fbm(X,Z,44,21)>.63); A[m]=(tile('general_structure/plaster_wall1',X,Z,170)*.9)[m]
        w=Z<46; A[w]=(tile('algiers/jh_woodwall_1',X,Z,110)*np.array((.75,.55,.42)))[w]; A[(Z>43)&(Z<49)]*=.55
        for x0,z0,ww,hh in ((lu*.30,78,30,38),(lu*.62,84,24,24)):
            e=np.maximum(abs(X-x0)/ww*2,abs(Z-z0)/hh*2); A[e<1]=np.array((.62,.52,.40)); A[(e<1)&(e>.86)]*=.55
    else:
        A=tile('algiers/jh_woodwall_1',X,Z,130)*np.array((.95,.85,.78)); A[(X%62)<7]*=.45; m=fbm(X,Z,70,31)>.58; A[m&((X%62)>=7)]=(tile('general_structure/plaster_wall1',X,Z,150)*.85)[m&((X%62)>=7)]
    if kind=='side' and k!='s2':   # a door to the next room, half open on the dark
        x0=lu*.52; m=(abs(X-x0)<25)&(Z<96); A[m]=.03; f=(abs(X-x0)<31)&(Z<102)&~m; A[f]=np.array((.36,.26,.18)); m=(X-x0>-25)&(X-x0<-9)&(Z<96); A[m]=np.array((.30,.21,.15))
    # light through the gap: the front (x=xf) and the north side (y=y1), patches seen from every point
    L=np.zeros((H,W)); G=np.zeros((H,W)); z0,z1=room['z0'],room['z1']; ws,us=room['ws'],room['us']
    S=[(np.array((room['xf']+6,room['y1']-y,z)),np.array((-1.,0,0)),ws*(z1-z0)/24) for y in (np.arange(6)+.5)/6*ws for z in z0+(np.arange(4)+.5)/4*(z1-z0)]
    S+=[(np.array((room['xf']-x,room['y1']+6,z)),np.array((0,-1.,0)),us*(z1-z0)/24) for x in (np.arange(6)+.5)/6*us for z in z0+(np.arange(4)+.5)/4*(z1-z0)]
    if k=='s2': S+=[(np.array((x,y,-5900+(-6330-x)*.6)),np.array((.5,0,-.86)),1500) for x in (-6250,-6330,-6420,-6500) for y in (-1860,-1930,-2000)]
    for p,m,ar in S:
        d=p-P; r2=(d*d).sum(-1)+90; r=np.sqrt(r2); L+=np.clip((d@n)/r,0,1)*np.clip(-(d@m)/r,0,1)*ar/(math.pi*r2)
    for p,q in room['fire']:
        d=np.asarray(p,float)-P; r2=(d*d).sum(-1)+500; G+=q*np.clip((d@n)/np.sqrt(r2)+.15,0,1.15)*2600/r2
    ao=1-.55*np.exp(-np.minimum(X,lu-X)/22)-.35*np.exp(-np.minimum(Z,lv-Z)/18); ao=np.clip(ao,.15,1)
    dh=np.minimum(np.maximum(room['xf']-P[...,0],0)/us,9)+np.minimum(np.maximum(room['y1']-P[...,1],0)/ws,9)
    up=np.clip((P[...,2]-z0)/(z1-z0),0,1); s=np.clip(1.15-.55*dh+.55*up+1.1*(fbm(X,Z,80,41)-.5),0,1); s=s**1.4*.80
    if kind=='ceil': s=np.clip(s+.25,0,.9)
    A=A*(1-s[...,None])+np.array((.035,.030,.028))*s[...,None]
    A=A*(.82+.36*fbm(X,Z,26,51))[...,None]
    I=A*(ao*(.030+1.05*np.minimum(L,.60)))[...,None]*np.array((.86,.93,1.12))
    E=A*(ao*np.minimum(G,1.5))[...,None]*np.array((1.5,.72,.27))+s[...,None]*np.minimum(G,1)[...,None]*np.array((.05,.02,.005))
    os.makedirs(OUT,exist_ok=True)
    for q,t in ((I,''),(E,'_g')): Image.fromarray((np.clip(q,0,1)*255).astype(np.uint8)).save(OUT+'\\'+name+t+'.jpg',quality=91)
