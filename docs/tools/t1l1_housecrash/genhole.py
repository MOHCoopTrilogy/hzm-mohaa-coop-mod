"""Builds the ruined-corner models of the t1l1 farmhouse (BSP brushwork) for gags/coop_t1l1_housecrash.scr.
 hole1 = the corner below the second storey gone, hole2 = the whole corner with the roof; drop = what falls in between."""
import sys,os,math,numpy as np,pickle
sys.path.insert(0,"H:/hzm_work/sh_drop/root/docs/proposals/c96_model_2026-10-18/tools")
import skx,rast
from bspgeo import surfs,terrain,B
O=np.array((-6060.,-1740.,-6540.))          # the models' origin: open air outside the corner
EYE=np.array((-2900.,-2600.,-6650.))        # far to near order for the pieces drawn without a depth test
OUT=r"H:\hzm_work\wt_t1l1crash"; MD=OUT+r"\models\static\coop_hc"
rng=np.random.default_rng(107)
XF,YN=-6196.,-1832.
ZK=[-6700,-6600,-6540,-6430,-6382,-6240,-6174,-6094,-5990,-5900,-5830,-5770,-5700]
WK=[ 170, 180,  190, 205, 228, 250, 262, 270, 262, 235, 165,  60, -20]     # along the front, from the corner
UK=[ 110, 120,  130, 150, 190, 240, 225, 290, 320, 325, 320, 300, 250]     # along the north side
def h1(i,s): 
    v=math.sin(i*127.1+s*311.7)*43758.5453; return v-math.floor(v)
def vn(x,s):
    i=np.floor(x); f=x-i; f=f*f*(3-2*f); a=np.vectorize(lambda k:h1(k,s))(i); b=np.vectorize(lambda k:h1(k+1,s))(i); return a+(b-a)*f
def F(P):
    P=np.atleast_2d(np.asarray(P,float)); z=P[:,2]
    s=np.maximum(0,YN-P[:,1]); t=np.maximum(0,XF-P[:,0])
    n=1+.16*(vn(z/34,1)-.5)*2+.10*(vn(z/11,2)-.5)*2+.10*(vn((P[:,0]+P[:,1])/27,3)-.5)*2+.06*(vn((P[:,0]-P[:,1]*1.3)/9,4)-.5)*2
    W=np.interp(z,ZK,WK)*n; U=np.interp(z,ZK,UK)*n
    bad=(W<=1)|(U<=1); W=np.maximum(W,1);U=np.maximum(U,1)
    W=np.minimum(W,274+6*(vn(z/13,7)-.5)*2)
    r=((s/W)**2.2+(t/U)**2.2)**(1/2.2)-1
    r[bad]=1
    return r
from poly import region
def clip(tri,fn,keep,depth=0,mx=20.): return region(tri,fn,keep,mx)
NW_LO=np.array((-6950,-2300,-6700)); NW_HI=np.array((-6100,-1780,-5690))
def wing():
    for i,nm,typ,v,idx,lm,wh in surfs(NW_LO,NW_HI):
        if 'textures/common/' in nm or 'TAnat' in nm or typ==2: continue
        if 'stonewl1' in nm: continue                    # the chimneys stay
        for q in idx:
            q=list(q); yield nm,v['p'][q].astype(float),v['uv'][q].astype(float),v['n'][q[0]].astype(float)
def cutwing(zmax):
    fn=lambda P:np.where(np.atleast_2d(P)[:,2]>zmax,1.0,F(P))
    rem={};edges=[]
    for nm,P,UV,N in wing():
        if F(P).min()>2.5 and np.linalg.norm(P-np.roll(P,-1,0),axis=1).max()<60: continue
        t,c=clip([(P[k],UV[k]) for k in range(3)],fn,1)
        for x in t: rem.setdefault(nm,[]).append((x,N))
        for x in c: edges.append((nm,x,N))
    return rem,edges
# ---- surfaces: name -> list of triangles [(pos,uv)x3]
class Mesh:
    def __init__(s): s.g={}
    def tri(s,m,a,b,c): s.g.setdefault(m,[]).append([a,b,c])
    def quad(s,m,p,uv):
        s.tri(m,(p[0],uv[0]),(p[1],uv[1]),(p[2],uv[2])); s.tri(m,(p[0],uv[0]),(p[2],uv[2]),(p[3],uv[3]))
    def grid(s,m,o,u,v,tu,tv,fn=None,keep=0,st=90.):
        """a plane o+a*u+b*v (0..1), texture size tu,tv units, optionally clipped"""
        o,u,v=map(lambda x:np.asarray(x,float),(o,u,v)); lu,lv=np.linalg.norm(u),np.linalg.norm(v); nu,nv=max(1,int(lu/st)),max(1,int(lv/st)); ed=[]
        for i in range(nu):
            for j in range(nv):
                c=[(i/nu,j/nv),((i+1)/nu,j/nv),((i+1)/nu,(j+1)/nv),(i/nu,(j+1)/nv)]
                q=[(o+u*a+v*b,np.array((a*lu/tu,b*lv/tv))) for a,b in c]
                for t in ([q[0],q[1],q[2]],[q[0],q[2],q[3]]):
                    if fn is None: s.tri(m,*t)
                    else:
                        T,E=clip(t,fn,keep,mx=26.); [s.tri(m,*x) for x in T]; ed+=E
        return ed
    def box(s,m,c,ax,h,tu=64.,uo=None):
        """oriented box: centre, 3x3 axes rows, half sizes"""
        c=np.asarray(c,float); ax=np.asarray(ax,float); uo=rng.random(2) if uo is None else np.asarray(uo)
        for k in range(3):
            i,j=(k+1)%3,(k+2)%3
            if h[j]>h[i]: i,j=j,i
            for sg in (1,-1):
                p=[c+ax[k]*h[k]*sg+ax[i]*h[i]*a+ax[j]*h[j]*b for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                # long side along v: the timber textures' grain
                uv=[uo+np.array((h[j]*b/tu,h[i]*a/tu)) for a,b in ((-1,-1),(1,-1),(1,1),(-1,1))]
                s.quad(m,p,uv)
    def beam(s,m,a,b,w,h,tu=48.):
        a,b=np.asarray(a,float),np.asarray(b,float); d=b-a; L=np.linalg.norm(d); d/=L
        up=np.array((0,0,1.)) if abs(d[2])<.9 else np.array((0,1.,0)); r=np.cross(d,up); r/=np.linalg.norm(r); u=np.cross(r,d)
        s.box(m,(a+b)/2,(d,r,u),(L/2,w/2,h/2),tu)
def rot(ax,deg):
    ax=np.asarray(ax,float);ax/=np.linalg.norm(ax);a=math.radians(deg);K=np.array([[0,-ax[2],ax[1]],[ax[2],0,-ax[0]],[-ax[1],ax[0],0]]); return np.eye(3)+math.sin(a)*K+(1-math.cos(a))*K@K
def far2near(T): T.sort(key=lambda t:-np.linalg.norm(sum(c[0] for c in t)/3-EYE)); return T
def ragged(fn,off,s):
    return lambda P:fn(P)-off-.10*(vn(np.atleast_2d(P)[:,1]/17,s)-.5)-.10*(vn(np.atleast_2d(P)[:,0]/13,s+1)-.5)
# the rooms behind the corner (painter's order: the top one first)
ROOMS=[dict(k='s2',z0=-6176,z1=-5745,xf=-6172,y1=-1822,wall='plas2'),dict(k='s1',z0=-6384,z1=-6238,xf=-6204,y1=-1846,wall='plas1'),dict(k='s0',z0=-6624,z1=-6396,xf=-6228,y1=-1870,wall='brick')]
def sky(M,zmax):
    # the night behind a gap in the north side, seen from the south-east (nothing of the world is drawn behind the mask)
    for r in ROOMS:
        if r['z0']>zmax: continue
        M.grid('s_sky',(r['xf'],r['y1']+3,r['z0']),(-390,0,0),(0,0,r['z1']-r['z0']),64,64,(lambda P:(np.atleast_2d(P)[:,2]-(-6094+(-6168-np.atleast_2d(P)[:,0])*1.047))/60.) if r['k']=='s2' else None,1)
def interior(M,zmax):
    y0,xb=-2112,-6590
    for r in ROOMS:
        if r['z0']>zmax: continue
        k=r['k']; z0,z1,xf,y1=r['z0'],r['z1'],r['xf'],r['y1']; H=z1-z0
        if k=='s2':
            # the rear wall up to the rear slope, the slope's boards, the gable's inside (what is left of it)
            M.grid('s2_back',(xb,y0,z0),(0,y1-y0,0),(0,0,-5830-z0),128,128)
            M.grid('s2_side',(xf,y0,z0),(xb-xf,0,0),(0,0,-5750-z0),128,128)
            g=lambda P:np.maximum(-F(P),(np.atleast_2d(P)[:,2]-(-6094+(-6168-np.atleast_2d(P)[:,0])*1.047))/60.)
            M.grid('s2_gab',(xf,y1,z0),(xb-xf,0,0),(0,0,H),128,128,g,1)
            # the front slope's inside: boards and rafters, where the roof still stands
            M.grid('s2_roof',(-6168,y0,-6100),(0,y1-y0+14,0),(-336,0,352),96,96,ragged(F,0,5),0)
            M.grid('s2_roof',(xb-10,y0,-5800),(0,y1-y0+14,0),(96,0,52),96,96)
        else:
            M.grid(k+'_back',(xb,y0,z0),(0,y1-y0,0),(0,0,H),128,128 if k!='s0' else 224)
            M.grid(k+'_side',(xf,y0,z0),(xb-xf,0,0),(0,0,H),128,128 if k!='s0' else 224)
            M.grid(k+'_gab',(xf,y1,z0),(xb-xf,0,0),(0,0,H),128,128 if k!='s0' else 224,F,0)
            # the ceiling with its hole, its joists, the broken edge
            full=ROOMS[[q['k'] for q in ROOMS].index(k)-1]['z0']>zmax
            e=M.grid(k+'_ceil',(xf+20,y0,z1),(xb-xf-20,0,0),(0,y1-y0+20,0),96,96,None if full else ragged(F,.06,7),0)
            for c in e:
                a,b=c[0][0],c[1][0]; L=np.linalg.norm(b-a); M.quad(k+'_edge',(a,b,b+(0,0,20),a+(0,0,20)),((0,0),(L/32,0),(L/32,.6),(0,.6)))
            if not full:
                for i,y in enumerate(np.arange(y0+16,y1-4,31)):
                    # joists run front to back, snapped off past the floor's edge
                    X=np.linspace(xb,xf,60); f=F(np.stack([X,np.full(60,y),np.full(60,z1)],1)); ins=X[f>0.02]
                    if len(ins)==0: continue
                    x1=ins.max()
                    if x1<xf-4: x1+=rng.uniform(8,52)
                    dz=-rng.uniform(0,10) if x1<xf-4 else 0
                    M.beam(k+'_joist',(xb,y,z1-6),(min(x1,xf-6),y,z1-6+dz),7,11)
    # a burnt partition and fallen beams inside
    if zmax>-6000:
        for a,b in (((-6380,-2080,-6384),(-6300,-1930,-6250)),((-6330,-1900,-6384),(-6250,-2060,-6180)),((-6420,-1990,-6176),(-6290,-2075,-6020)),((-6460,-1880,-6176),(-6330,-1960,-5990)),((-6300,-2040,-6624),(-6240,-1900,-6400))): M.beam('s_beams',a,b,9,11)
def rims(M,edges,zmax):
    """the broken walls' thickness, seen through the hole"""
    cen=lambda P:(P[0]+P[1])/2
    for nm,(a,b),N in edges:
        a0,a1=a[0],b[0]; L=np.linalg.norm(a1-a0)
        if L<.3: continue
        roof='shngl' in nm
        if roof and N[2]<.2: continue
        if not roof and abs(N[2])>.3: continue
        if not roof and N[0]>.5 and a0[0]<-6300: continue
        if N[0]<-.3 or N[1]<-.5: continue
        d=-N*(11 if not roof else 8)
        j0,j1=[1+.9*(h1(round(p[0]*3+p[1]*5+p[2]*7),9)-.5) for p in (a0,a1)]
        M.quad('rim_roof' if roof else ('rim_stone' if 'argent' in nm else 'rim_wall'),(a0,a1,a1+d*j1,a0+d*j0),((0,0),(L/40,0),(L/40,.35),(0,.35)))
def outside(M,zmax):
    """z-tested pieces in front of the mask: snapped studs, rafters, soot, rubble"""
    f=lambda x,y,z:F((x,y,z))[0]
    if zmax>-6000:
        # rafters along the front slope, (x,z) from (-6168,-6094) to (-6504,-5742); they stick out of the broken edge
        d=np.array((-336.,0,352.)); d/=np.linalg.norm(d); n=np.array((352.,0,336.)); n/=np.linalg.norm(n)
        for y in np.arange(-2092,-1822,30):
            s=np.linspace(0,480,97); P=np.array((-6166.,y,-6096.))+s[:,None]*d; g=F(P); k=np.where(g<0)[0]
            if len(k)<4: continue
            hi=s[k.max()]; L=rng.uniform(18,120) if rng.random()<.8 else rng.uniform(120,230); L=min(L,hi)
            a=P[0]+d*hi+n*-2; tip=a-d*L+np.array((0,rng.uniform(-9,9),-rng.uniform(0,.16)*L)); M.beam('o_beam',a+d*16,tip,7,9)
        # two battens still across them
        for s,y0,y1 in ((330,-2100,-1990),(270,-2100,-2040)):
            p=np.array((-6166.,0,-6096.))+d*s+n*4; M.beam('o_beam',p+(0,y0,0),p+(0,y1,-9),5,3)
    # studs of the front and of the north side standing in the gap
    for z0,z1,xf,yn in ((-6384,-6238,-6200,-1840),(-6176,-6094,-6168,-1816)):
        if z0>zmax: continue
        for y in np.arange(yn-18,-2100,-26):
            if f(xf,y,(z0+z1)/2)<-.02 and rng.random()<.62:
                h=rng.uniform(.18,.95)*(z1-z0)
                if f(xf,y,z0+2)>-.0 or rng.random()<.45: M.beam('o_beam',(xf+1,y,z0-4),(xf+rng.uniform(-6,9),y+rng.uniform(-7,7),z0+h),7,9)
                else: M.beam('o_beam',(xf+1,y,z1+3),(xf+rng.uniform(0,22),y+rng.uniform(-8,8),z1-h*.7),7,9)
        for x in np.arange(xf-24,xf-330,-30):
            if f(x,yn,(z0+z1)/2)<-.02 and rng.random()<.55:
                h=rng.uniform(.2,.9)*(z1-z0); M.beam('o_beam',(x,yn+1,z0-4),(x+rng.uniform(-7,7),yn+rng.uniform(-4,10),z0+h),7,9)
        # the sill and the plate: long timbers hanging out over the gap
        M.beam('o_beam',(xf+2,-2110,z0+4),(xf+4,yn-60-rng.uniform(0,50),z0-rng.uniform(4,26)),11,11)
        if z1==-6238: M.beam('o_beam',(xf+2,-2110,z1),(xf+10,yn-104,z1-34),10,10)
def ground(x,y): 
    z=B.terrain_z(x,y); return -6620. if z is None else z
def rubble(M,big):
    C=np.array((-6150.,-1830.)); R=330 if big else 210; Hh=150 if big else 70
    def hm(x,y):
        r=math.hypot((x-C[0])*.95,(y-C[1])*.85); b=math.exp(-(r/(R*.45))**1.7)*Hh
        n=.75+.5*vn(np.array([x/47+3]),11)[0]*vn(np.array([y/41]),12)[0]*2; return ground(x,y)-10+b*n+9*vn(np.array([x/15.]),13)[0]*vn(np.array([y/14.]),14)[0]*(b/Hh+.1)
    st=24; X=np.arange(C[0]-200,C[0]+R+1,st); Y=np.arange(C[1]-R,C[1]+R+1,st)
    G={(i,j):(np.array((x,y,hm(x,y))),np.array((x/110,y/110))) for i,x in enumerate(X) for j,y in enumerate(Y)}
    for i in range(len(X)-1):
        for j in range(len(Y)-1):
            q=[G[i,j],G[i+1,j],G[i+1,j+1],G[i,j+1]]
            if min(math.hypot(p[0][0]-C[0],p[0][1]-C[1]) for p in q)>R: continue
            M.tri('r_mound',q[0],q[1],q[2]); M.tri('r_mound',q[0],q[2],q[3])
    N=170 if big else 70
    for i in range(N):
        a=rng.uniform(-1.9,2.3); r=R*(.12+1.0*rng.random()**.8); x,y=C[0]+r*math.cos(a),C[1]+r*math.sin(a)
        if x<-6205 and y<-1846: continue
        near=1-min(1,r/R); s=rng.uniform(5,12)*(1+1.4*near); k=rng.random(); A=rot(rng.normal(size=3),rng.uniform(0,360)); z=hm(x,y)
        if k<.42: M.box('r_stone',(x,y,z+s*.2),A,(s,s*rng.uniform(.6,.9),s*rng.uniform(.4,.7)),64)
        elif k<.62: M.box('r_wall',(x,y,z+s*.3),A,(s*1.7,s*1.3,s*.32),128)
        elif k<.80:
            A=rot((0,0,1),rng.uniform(0,360))@rot((0,1,0),rng.uniform(-26,26)); M.box('r_shingle',(x,y,z+s*.3),A.T,(s*2.1,s*1.5,2.2),100)
        else:
            L=rng.uniform(26,90)*(1 if big else .7); th=rng.uniform(0,6.28); d=np.array((math.cos(th),math.sin(th),0)); p0=np.array((x,y,0))-d*L/2; p1=p0+d*L
            p0[2]=hm(*p0[:2])+3; p1[2]=hm(*p1[:2])+3+rng.uniform(0,30)*near; M.beam('o_beam',p0,p1,7,9)
    if big:
        # the roof's front slope slid down: two slabs of it lean on the heap, rafters under them
        for c,yaw,tilt,roll,hx,hy in (((-6085,-1935,0),8,34,6,92,78),((-6040,-1745,0),62,27,-9,70,60)):
            A=(rot((0,0,1),yaw)@rot((0,1,0),tilt)@rot((1,0,0),roll)); ax=A.T; z=hm(c[0],c[1])+26; cc=np.array((c[0],c[1],z),float)
            fn=lambda P,cc=cc,ax=ax,hx=hx,hy=hy:(lambda u,v:np.maximum(np.abs(u)/(hx*(1+.22*(vn(v/9+5,21)-.5)+.2*(vn(v/31,22)-.5))),np.abs(v)/(hy*(1+.2*(vn(u/10,23)-.5)+.25*(vn(u/36,24)-.5))))-1)((np.atleast_2d(P)-cc)@ax[0],(np.atleast_2d(P)-cc)@ax[1])
            for dz,m in ((3,'r_shingle'),(-3,'r_board')): M.grid(m,cc-ax[0]*hx*1.3-ax[1]*hy*1.3+ax[2]*dz,ax[1]*hy*2.6,ax[0]*hx*2.6,100,100,fn,1)
            for k in range(5):
                v=-hy*.85+k*hy*1.7/4; M.beam('o_beam',cc+ax[1]*v-ax[0]*hx*(1+.3*rng.random())-ax[2]*8,cc+ax[1]*v+ax[0]*hx*(1.0+.35*rng.random())-ax[2]*8,7,9)
def soot(M,zmax):
    """burnt smears on the walls round the hole (alpha quads 1.5 u off the wall)"""
    L=[((-6198,-2095,-6330),(0,150,0),(0,0,150)),((-6222,-2060,-6500),(0,170,0),(0,0,150)),((-6330,-1838,-6390),(-190,0,0),(0,0,170)),((-6300,-1862,-6590),(-170,0,0),(0,0,190))]
    if zmax>-6000: L+=[((-6166,-2118,-6182),(0,160,0),(0,0,92)),((-6380,-1814,-6180),(-210,0,0),(0,0,230))]
    for o,u,v in L: M.grid('soot',np.array(o)-np.array(u)*.1,np.array(u)*1.2,v,np.linalg.norm(u)*1.2,np.linalg.norm(v),st=400)
def write(name,M,order=(),shadermap=None):
    os.makedirs(MD,exist_ok=True); S=[];allp=[]
    for m,T in M.g.items():
        if m[:2] in('s0','s1','s2','s_','ri'): T=far2near(T)
        tc=[[(0,c[0]-O,(0,0,1),c[1]) for c in t] for t in T]; allp+= [c[1] for t in tc for c in t]
        for nm,tr,vs in skx.split_surfaces(m+'_',tc): S.append((nm,tr,vs,m))
    A=np.array(allp); lo,hi=A.min(0),A.max(0); rad=float(np.abs(A).max()*1.2)
    print({k:len(v) for k,v in M.g.items()})
    assert len(S)<=31,(name,len(S))
    open(os.path.join(MD,name+'.skd'),'wb').write(skx.build_skd(name,[('origin','worldbone')],[s[:3] for s in S]))
    open(os.path.join(MD,name+'.skc'),'wb').write(skx.build_skc(['origin rot','origin pos'],[[(0,0,0,1),(0,0,0,0)]],.05,lo,hi,float(np.linalg.norm(np.maximum(abs(lo),abs(hi))))))
    t="TIKI\n// HZM coop [house crash 2026-12-14] t1l1: the farmhouse west of the field after the C-47. GENERATED by docs/tools/t1l1_housecrash/genhole.py\nsetup\n{\n\tscale 1.0\n\tpath models/static/coop_hc\n\tskelmodel %s.skd\n"%name
    for s in S: t+="\tsurface %s shader coop_hc_%s\n"%(s[0],s[3])
    t+="}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname scriptmodel\n\t\tnotsolid\n\t}\n}\n\nanimations\n{\n\tidle %s.skc\n}\n"%name
    open(OUT+r"\models\static\coop_%s.tik"%name,'w',newline='\n').write(t)
    print(name,'surfaces',len(S),'tris',sum(len(s[1]) for s in S),'verts',sum(len(s[2]) for s in S),lo.round(),hi.round())
def hole(zmax):
    rem,ed=cutwing(zmax); M=Mesh()
    for nm,T in rem.items():
        for t,N in T:
            for c in t: pass
            M.tri('mask',*[(c[0]+N*2.+(.3,0,0),c[1]) for c in t]); 
    K=Mesh(); K.g=M.g; M=Mesh(); sky(M,zmax); interior(M,zmax); rims(M,ed,zmax); D=Mesh(); outside(D,zmax); soot(D,zmax); rubble(D,zmax>-6000)
    return K,M,D,rem
if __name__=="__main__":
    pass
