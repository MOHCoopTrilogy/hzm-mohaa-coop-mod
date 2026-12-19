"""the house burns down: window glow / burst windows / soot / roof holes / char on the map's own facade, the fire effects, sounds, and the
time table gags/coop_t1l1_housefire_table.scr (played by gags/coop_t1l1_housefire.scr)"""
import numpy as np,pickle,io,os,math,re
from PIL import Image,ImageFilter,ImageDraw
import paks,win,bspgeo
from genhole import F,vn,ground,O,clip
from skdout import write as write0
ALL={}
def write(n,g,d): ALL[n]=g; write0(n,g,d)
from bake import fbm,noise
W_=os.environ.get("HZM_T1L1_OUT",r"H:\hzm_work\wt_t1l1crash"); TX=W_+r"\textures\coop_fx\housecrash"; os.makedirs(TX,exist_ok=True)
def stock(n):
    for e in ('.tga','.jpg'):
        try: return Image.open(io.BytesIO(paks.read('textures/mohcommon/'+n+e))).convert('RGB')
        except KeyError: pass
def save(a,n,al=None):
    a=(np.clip(a,0,1)*255).astype(np.uint8)
    if al is None: Image.fromarray(a).save(TX+'\\'+n+'.jpg',quality=92)
    else: Image.fromarray(np.dstack([a,(np.clip(al,0,1)*255).astype(np.uint8)])).save(TX+'\\'+n+'.tga')
xx,yy=lambda W,H:np.meshgrid(np.arange(W)+.5,np.arange(H)+.5),None
KEY={'strctrset_1d':'a','window32_p1':'b','wndwset_1':'c'}
# [user .108 "the flames inside in the windows ... arent animated"] the fire seen in a room was ONE still picture with only a brightness
# flicker on it. It is now a looping flipbook (NF frames at FPS): the same noise, rising, the loop closed by cross-blending two copies of
# the field one loop length apart (contrast restored so the mid-loop frame is not flatter than the rest), and a slow sway.
NF,FPS=16,12
def fbm_loop(X,Y,s,seed,p,L):
    a=fbm(X,Y+p*L,s,seed); b=fbm(X,Y+(p-1)*L,s,seed); n=(1-p)*a+p*b; return .5+(n-.5)/np.sqrt((1-p)**2+p**2)
def fire(W,H,seed,hgt=1.,ph=None):
    """a piece of fire as seen in a room: bright at the bottom, tongues above (ph 0..1 = a frame of the rising loop)"""
    X,Y=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); y=1-Y/H
    n=fbm(X,Y*.55+37,W/2.6,seed) if ph is None else fbm_loop(X+5*np.sin(2*np.pi*ph+Y/37),Y*.55+37,W/2.6,seed,ph,.62*H)
    t=np.clip(1.02*hgt-y*1.0+(n-.5)*1.7,0,.86); t=t**1.5
    return np.stack([np.clip(t*1.5,0,1),np.clip(t*t*.95,0,1),np.clip(t**4*.45,0,1)],-1)
for k,(u0,u1,v0,v1) in win.R.items():
    s=stock(k); w,h=s.size; c=s.crop((int(u0*w),int(v0*h),int(math.ceil(u1*w)),int(math.ceil(v1*h)))).resize((128,256),Image.LANCZOS); a=np.asarray(c,float)/255
    g=a.mean(-1); sat=a.max(-1)-a.min(-1)
    pane=(g>.30)&(sat<.17) if k=='strctrset_1d' else (g<.16)
    pane=np.asarray(Image.fromarray((pane*255).astype(np.uint8)).filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(.8)),float)/255
    X,Y=np.meshgrid(np.arange(128)+.5,np.arange(256)+.5); y=1-Y/256
    for z in (1,2):   # two differing rooms
        F_=[fire(128,256,90+z*7+ord(KEY[k]),.95,q/NF) for q in range(NF)]; f=F_[0]
        glow=np.stack([np.ones_like(y),np.full_like(y,.46),np.full_like(y,.12)],-1)*(.30+.55*np.exp(-((X/128-.3-.4*(z-1))**2+(y-.15)**2)*3.2))[...,None]
        curtain=np.clip(g*1.4,.35,1) if k=='strctrset_1d' else np.clip(.7+.5*(fbm(X,Y,40,z)-.5),0,1)
        for q,f in enumerate(F_): save((glow*.55+f*.65)*curtain[...,None]*pane[...,None],'win_%s%d_%02d'%(KEY[k],z,q))
        # burst: what is left of the bars is black, the rest is fire over dark
        miss=fbm(X,Y,34,z*13+5)>.50; bars=(1-pane)*np.where(miss&(np.minimum(X,128-X)>10)&(np.minimum(Y,256-Y)>9),0,1); bars=np.asarray(Image.fromarray((bars*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(.7)),float)/255
        save(a*.16*bars[...,None]+.012,'out_%s%d'%(KEY[k],z))
        for q,f in enumerate(F_): save(f*(1-bars)[...,None]*1.1+bars[...,None]*np.array((.10,.035,.008))*np.clip(1.3-y,0,1)[...,None],'out_%s%d_g_%02d'%(KEY[k],z,q))
# soot plume above a window, and tiling soot
X,Y=np.meshgrid(np.arange(128)+.5,np.arange(256)+.5); y=1-Y/256; x=(X/128-.5)*2
n=fbm(X,Y*.5,30,301); wd=.34+.46*y; al=np.clip(1.25-np.abs(x)/wd-.9*(n-.45),0,1)*np.clip(y*9,0,1)*np.clip((1.03-y)*1.6,0,1)*np.clip((1-np.abs(x))*5,0,1); save(np.zeros((256,128,3))+.022,'plume',al*.93)
X,Y=np.meshgrid((np.arange(256)+.5)/256*8,(np.arange(256)+.5)/256*8); T=0
for o in range(4):
    q=2**o; r=np.random.default_rng(500+o).random((8*q,8*q)); a,b=X*q,Y*q; i,j=np.floor(a).astype(int),np.floor(b).astype(int); f,g=a-i,b-j; f=f*f*(3-2*f); g=g*g*(3-2*g); m=8*q; T=T+((r[j%m,i%m]*(1-f)+r[j%m,(i+1)%m]*f)*(1-g)+(r[(j+1)%m,i%m]*(1-f)+r[(j+1)%m,(i+1)%m]*f)*g)*.5**(o+1)
save(np.stack([.020+.018*T]*3,-1),'sootwall',np.clip(.40+1.15*(T/.9375-.30),.25,.97))
# a hole burnt through the roof: ragged, rafters in it, fire below
def roofhole(name,seed,W=256,H=256):
    X,Y=np.meshgrid(np.arange(W)+.5,np.arange(H)+.5); x=(X/W-.5)*2; y=(Y/H-.5)*2; r=(np.abs(x)**3.4+np.abs(y*1.12+.12*np.sin(x*3+seed))**3.4)**(1/3.4); n=fbm(X,Y,52,seed); m=r+1.5*(n-.5)+.9*(fbm(X,Y,120,seed+21)-.5); tile=((np.floor(Y/11)%2)*7+X)%14
    m+=.03*np.sin(X*.45+np.floor(Y/11)*2.4); hole=np.clip((.70-m)*16,0,1); ch=np.clip((.97-m)*3.4,0,1)
    raf=np.zeros((H,W)); q=np.random.default_rng(seed)
    for c in np.arange(14,W,31): w=4.2; e=q.uniform(.25,1.05); raf=np.maximum(raf,((np.abs(X-c-2*np.sin(Y/40+c))<w)&((Y/H<e)|(Y/H>e+q.uniform(.1,.4)))).astype(float))
    for c in (66,150): raf=np.maximum(raf,((np.abs(Y-c-(X-W/2)*.03)<2.6)&(fbm(X,Y,60,seed+9)>.45)).astype(float))
    f=fire(W,H,seed+3,1.25); base=np.stack([.016+.02*(1-hole)]*3,-1); save(base*(1-raf*hole)[...,None]+.02*(raf*hole)[...,None],name,np.clip(hole+ch*.92,0,1))
    rim=np.exp(-((m-.72)/.045)**2)*(n>.40); f=f*.8*(.45+.9*fbm(X,Y,46,seed+33))[...,None]; save((f*hole[...,None]*(1-raf*.93)[...,None])+rim[...,None]*np.array((.75,.22,.03)),name+'_g')
roofhole('roofa',41); roofhole('roofb',67)
# ---- geometry
OO=O
def grp(L):
    P=[];N=[];U=[];T=[]
    for p,n,u in L:
        i=len(P); P+=list(np.asarray(p)-OO); N+=[n]*len(p); U+=list(u); T+=[(i,i+k,i+k+1) for k in range(1,len(p)-1)]
    return [(np.array(P),np.array(N),np.array(U),T)]
WN=[w for w in win.windows() if max(w['N'][0],w['N'][1])>.985 and (w['hi']-w['lo']).max()>70 and np.sort(w['hi']-w['lo'])[1]>60 and w['c'][0]>(-6300 if w['N'][0]>.9 else -6700) and not (w['N'][1]>.9 and w['c'][1]<-1860) and F(w['c'])[0]>.12]
H0=np.array((-6230.,-1950.,-6330.)); WN.sort(key=lambda w:np.linalg.norm((w['c']-H0)*np.array((.6,1,1)))); print(len(WN),'windows'); G=[[] for _ in range(4)]
for i,w in enumerate(WN): w['g']=min(3,i*4//len(WN)); w['t']=1+i%2; G[w['g']].append(w); print(i,w['g'],w['k'],w['c'].round(),(w['hi']-w['lo']).round(),w['N'].round(1))
MAT={}; HOLE=set()
def facing(w,d): return [([q[0]+w['N']*d for q in p],w['N'],[((q[1][0]-win.R[w['k']][0])/(win.R[w['k']][1]-win.R[w['k']][0]),(q[1][1]-win.R[w['k']][2])/(win.R[w['k']][3]-win.R[w['k']][2])) for q in p]) for p in w['p']]
# [user .108 "the flames inside in the windows dont spread realistically they sorta just pop in and appear"] one glow and one open model
# per window (hc_wglow<j> / hc_wopen<j>, j = the window's place in WN, nearest the impact first) so each room catches on its own clock.
# The open model sits at 1.2 (in front of the crash hole's 1.0) because it now fades in over it instead of replacing it in one frame.
for j,w in enumerate(WN):
    for pre,d in (('win',.7),('out',1.2)):
        m='hf_%s_%s%d_%d'%(pre,KEY[w['k']],w['t'],j)
        write('hc_%s%d'%({'win':'wglow','out':'wopen'}[pre],j),{m:grp(facing(w,d))},'the farmhouse burns: window %d (group %d)'%(j,w['g']+1)); MAT[m]=0
for g,L in enumerate(G,1):
    S={}
    for w in L:
        if w['N'][0]>.9: S.setdefault('hf_hole_%s%d'%(KEY[w['k']],w['t']),[]).extend(facing(w,1.0))
    if S: write('hc_hole%d'%g,{m:grp(x) for m,x in S.items()},'the farmhouse: windows blown out by the crash, group %d'%g); MAT.update({m:0 for m in S}); HOLE.add(g)
    S=[]
    for w in L:
        n=w['N']; e=np.array((n[1],-n[0],0.)); e=np.array((0,1.,0)) if n[0]>.9 else np.array((-1.,0,0)); hw=max((w['hi']-w['lo'])[:2])/2; zt=w['hi'][2]-10; top=zt+(w['hi'][2]-w['lo'][2])*1.25; c=w['c'].copy()
        # on the wall only: not higher than the storey's eave
        top=min(top,{True:-6246.}.get(zt<-6246 and n[0]>.9 and w['c'][1]<-2300,top)) if zt<-6240 else top
        q=[c+e*s*hw*1.35+n*1.4 for s in (-1,1)]; p=[np.array((*q[0][:2],zt)),np.array((*q[1][:2],zt)),np.array((*q[1][:2],top)),np.array((*q[0][:2],top))]; fr=1-min(1,(top-zt)/((w['hi'][2]-w['lo'][2])*1.25)); S.append((p,n,[(0,1),(1,1),(1,fr*.6),(0,fr*.6)]))
    write('hc_soot%d'%g,{'hf_plume':grp(S)},'the farmhouse burns: soot over the windows, group %d'%g)
# facade and roof polygons
fac=[];roof=[]
for nm,P,UV,N in win.polys():
    if N[0]<-.2 or N[1]<-.5 or N[2]<-.3: continue
    (roof if 'shngl' in nm else fac).append((nm,P,UV,N))
def slope_patch(name,mat,yc,hw,z0,z1,d):
    S=[]
    for nm,P,UV,N in roof:
        if N[0]<.5 or abs(N[1])>.2: continue
        p=[(P[k],np.array(((yc+hw-P[k][1])/(2*hw),(z1-P[k][2])/(z1-z0)))) for k in range(3)]
        for a,v,s in ((0,0,1),(0,1,-1),(1,0,1),(1,1,-1)):
            if len(p)>2: p=win.cut(p,a,v,s)
        if len(p)<3: continue
        S.append(([q[0]+N*d for q in p],N,[q[1] for q in p]))
    A=np.concatenate([np.array(s[0]) for s in S]); print(name,len(S),A.min(0).round(),A.max(0).round()); write(name,{mat:grp(S)},'the farmhouse burns: the roof is through'); return A.mean(0)
RA=slope_patch('hc_roofa','hf_roofa',-2395,118,-6215,-5945,1.6); RB=slope_patch('hc_roofb','hf_roofb',-2570,110,-6225,-5965,1.8)
S=[]
for nm,P,UV,N in fac+roof:
    if max(abs(N))<.2: continue
    L=clip([(P[k],P[k]) for k in range(3)],lambda q:F(q)-.02,0)[0] if F(P).min()<.4 else [[(P[k],P[k]) for k in range(3)]]
    for t in L:
        p=[c[0] for c in t]; a=0 if abs(N[1])>abs(N[0]) else 1; S.append(([q+N*.5 for q in p],N,[(q[a]/230,(q[2]+(q[1-a] if 'shngl' in nm else 0)*.0)/230) for q in p]))
write('hc_charred',{'hf_char':grp(S)},'the farmhouse burns: walls and roof go black')
# ---- shaders
B='textures/coop_fx/housecrash/'; o=["// HZM coop [house fire 2026-12-14] t1l1: the farmhouse burns down after the C-47 (gags/coop_t1l1_housefire.scr). GENERATED by","// docs/tools/t1l1_housecrash/mkburn.py",""]
def sh(n,b): o.extend(["coop_hc_"+n,"{"]+["\t"+x for x in b]+["}",""])
ph=0
for m in sorted(MAT):
    ph+=.23; t=m[3:]
    if t.startswith('hole'): sh(m,["polygonOffset","{","\tmap %sout_%s.jpg"%(B,t[5:]),"\trgbGen identity","}"]); continue
    t,j=t.rsplit('_',1); j=int(j); rot=lambda nm:" ".join("%s%s_%02d.jpg"%(B,nm,(q+j*5)%NF) for q in range(NF))
    if t.startswith('win'): sh(m,["polygonOffset","{","\tanimMap %d %s"%(FPS,rot(t)),"\tblendFunc GL_SRC_ALPHA GL_ONE","\trgbGen wave noise 0.72 0.24 %.2f 5"%(ph%1),"\talphaGen entity","}"])
    else: sh(m,["polygonOffset","{","\tmap %s%s.jpg"%(B,t),"\tblendFunc blend","\trgbGen identity","\talphaGen entity","}","{","\tanimMap %d %s"%(FPS,rot(t+'_g')),"\tblendFunc GL_SRC_ALPHA GL_ONE","\trgbGen wave noise 0.80 0.20 %.2f 6"%(ph%1),"\talphaGen entity","}"])
for n,t in (('plume','plume'),('char','sootwall')): sh('hf_'+n,["polygonOffset","{","\t%s %s%s.tga"%("clampmap" if n=='plume' else "map",B,t),"\tblendFunc blend","\trgbGen identity","\talphaGen entity","}"])
for n in ('roofa','roofb'): sh('hf_'+n,["polygonOffset","{","\tclampmap %s%s.tga"%(B,n),"\tblendFunc blend","\trgbGen identity","}","{","\tclampmap %s%s_g.tga"%(B,n),"\tblendFunc add","\trgbGen wave noise 0.80 0.20 0.4 6","}"])
0 and sh('hf_yard',["polygonOffset","{","\tclampmap %syard.tga"%B,"\tblendFunc GL_SRC_ALPHA GL_ONE","\trgbGen wave noise 0.70 0.22 0.1 4","\talphaGen entity","}"])
open(W_+r"\scripts\coop_hcfire.shader","w",newline="\n").write("\n".join(o))
# ---- effects (the replica fire's own sprites)
HEAD="TIKI\n// HZM coop [house fire 2026-12-14] t1l1: %s. GENERATED by docs/tools/t1l1_housecrash/mkburn.py\nsetup\n{\n\tscale 1.0\n\tpath models/fx/dummy\n\tskelmodel dummy3.skd\n}\n\ninit\n{\n\tserver\n\t{\n\t\tclassname effectentity\n\t\tnotsolid\n\t\trendereffects +dontdraw\n\t}\n\tclient\n\t{\n"
def tik(n,desc,em,once=None):
    b=HEAD%desc
    for i,e in enumerate(em): b+="\t\toriginemitter e%d\n\t\t(\n\t\t\t%s\n\t\t)\n"%(i,"\n\t\t\t".join(e))
    b+="\t}\n}\n\nanimations\n{\n\tidle dummy3.skc\n\tstart dummy3.skc\n\t{\n\t\tclient\n\t\t{\n"+"".join("\t\t\tenter emitteron e%d\n"%i for i in range(len(em)))
    for e in once or []: b+="\t\t\tenter originspawn\n\t\t\t(\n\t\t\t\t%s\n\t\t\t)\n"%"\n\t\t\t\t".join(e)
    b+="\t\t}\n\t}\n\tstop dummy3.skc\n\t{\n\t\tclient\n\t\t{\n"+"".join("\t\t\tenter emitteroff e%d\n"%i for i in range(len(em)))+"\t\t}\n\t}\n}\n"; open(W_+r"\models\fx\coop_hf_%s.tik"%n,"w",newline="\n").write(b)
FS=["cfxe_flamerrt30_97.spr","cfxe_flamerrs25_73.spr"]; PS="cfxe_puff_a.spr cfxe_puff_b.spr cfxe_puff_c.spr"
def fl(rate,life,s0,s1,off,vel,spr=0,al=.55,acc="0 4 26"): return ["spawnrate %g"%rate,"model "+FS[spr],"color 0.95 0.62 0.36","alpha %.2f"%al,"life %.2f %.2f"%(life,life*.25),"scalemin %.2f"%s0,"scalemax %.2f"%s1,"scalerate -0.25","offsetalongaxis "+off,"randvelaxis "+vel,"accel "+acc,"angles 0 0 crandom 34","avelocity 0 0 crandom 22","fadein %.2f"%(life*.16),"fadedelay %.2f"%(life*.55),"fade"]
def sm(rate,life,s0,s1,grow,off,vel,al=.5,col="0.085 0.078 0.078",acc="3 2 5"): return ["spawnrate %g"%rate,"model "+PS,"color "+col,"alpha %.2f"%al,"life %.1f %.1f"%(life,life*.2),"scalemin %.2f"%s0,"scalemax %.2f"%s1,"scalerate %.2f"%grow,"offsetalongaxis "+off,"randvelaxis "+vel,"accel "+acc,"angles 0 0 crandom 180","avelocity 0 0 crandom 12","fadein %.2f"%(life*.14),"fadedelay %.1f"%(life*.45),"fade"]
def em(rate,off,up,life=3.4): return ["spawnrate %g"%rate,"model cfx_ember.spr","color 1 0.66 0.30","alpha 1","life %.1f %.1f"%(life,life*.35),"scalemin 0.04","scalemax 0.12","offsetalongaxis "+off,"randvelaxis crandom 55 crandom 55 range %d %d"%up,"accel 16 9 14","fadein 0.1","fadedelay %.1f"%(life*.5),"fade"]
glow=lambda s0,s1,off,al=.16:["spawnrate 0.5","model cfxe_glow_a.spr","color 0.9 0.42 0.12","alpha %.2f"%al,"life 3.0","scalemin %g"%s0,"scalemax %g"%s1,"offsetalongaxis "+off,"fadein 0.9","fadedelay 2.0","fade"]
tik('win','flames out of a window: forward = out of the wall',[fl(12,1.15,.85,1.7,"range 0 8 crandom 24 range 4 22","range 16 26 crandom 9 range 46 60"),fl(8,1.5,1.1,2.4,"range 4 8 crandom 18 range 30 34","range 6 16 crandom 10 range 58 74",1,.55),sm(1.6,5.0,.5,.9,.38,"range 14 8 crandom 18 range 92 20","range 5 12 crandom 9 range 44 34",.42,"0.30 0.15 0.07"),em(4,"range 10 8 crandom 20 range 40 30",(80,170),2.6)])
tik('winfar','flames out of a window, the small one',[fl(10,1.2,.9,1.8,"range 0 8 crandom 22 range 4 26","range 12 20 crandom 8 range 46 58"),em(2,"range 10 8 crandom 16 range 40 26",(70,150),2.4),sm(1.0,4.4,.5,.8,.40,"range 14 8 crandom 16 range 80 20","range 5 10 crandom 8 range 40 30",.45)])
tik('roof','flames through the roof, as high as a storey',[fl(14,1.45,1.9,3.8,"crandom 46 crandom 74 range -6 40","crandom 14 crandom 18 range 78 90"),fl(8,1.75,2.4,4.6,"crandom 34 crandom 58 range 44 50","crandom 16 crandom 20 range 92 96",1,.46),sm(2.4,7.5,1.5,2.5,.42,"crandom 40 crandom 60 range 150 50","crandom 18 crandom 18 range 72 46",.62),em(13,"crandom 60 crandom 80 range 20 60",(110,210)),glow(7,11,"0 0 90")])
tik('winsmoke','smoke out of a window before the flames reach it',[sm(1.5,4.6,.40,.70,.48,"range 8 6 crandom 18 range 70 34","range 6 12 crandom 8 range 30 22",.40,"0.12 0.11 0.10")])
tik('eaves','smoke pressed out under the eaves',[sm(3.4,3.8,.45,.8,.55,"range 0 10 crandom 150 range -6 8","range 12 22 crandom 12 range 18 24",.42,"0.11 0.10 0.10")])
tik('column','the smoke over the burning house, lit from below',[sm(1.5,15,3.2,5.0,.40,"crandom 70 crandom 190 range 260 340","crandom 14 crandom 16 range 62 34",.40,"0.22 0.17 0.14","7 4 2"),sm(2.6,5.5,2.8,4.6,.35,"crandom 80 crandom 200 range 180 260","crandom 12 crandom 12 range 70 30",.55,"0.80 0.36 0.11","5 3 2"),em(16,"crandom 90 crandom 210 range -20 80",(100,230),4.6)])
# [main 2026-12-15] the ground in front stood as a hot orange band at T60-T120: the corner and front lights sit higher (a
# flatter angle onto the ground, the walls keep theirs) and the front light reaches less far
tik('light1','the light of the fire: the broken corner and the fuel round it',[["firelight 1.15 0.58 0.19 1600 0.30","offset 0 0 0"]]); tik('light2','the light of the fire: the front of the house',[["firelight 1.50 0.78 0.25 1700 0.28","offset 0 0 0"]]); tik('light3','the light of the fire: through the roof, on the trees and the smoke',[["firelight 1.45 0.74 0.22 2100 0.26","offset 0 0 0"]])
burst=["model cfx_ember.spr","color 1 0.70 0.34","alpha 1","life 2.8 1.2","scalemin 0.05","scalemax 0.16","offset crandom 70 crandom 100 range 0 40","randvel crandom 190 crandom 220 range 150 520","accel 14 8 -120","fadein 0.04","fadedelay 1.2","fade"]
def wr(L): return ["count %d"%L[0]]+L[1]
tik('fall','part of the roof goes in: sparks, dust, a ball of flame',[],[wr([110,burst]),wr([12,["model "+FS[0],"color 1 0.66 0.36","alpha 0.7","life 1.3 0.4","scalemin 3.0","scalemax 6.0","scalerate 0.3","offset crandom 80 crandom 100 range 0 40","randvel crandom 60 crandom 70 range 70 220","angles 0 0 crandom 60","fadein 0.06","fadedelay 0.5","fade"]]),wr([12,["model "+PS,"color 0.15 0.125 0.11","alpha 0.7","life 5.0 1.4","scalemin 1.6","scalemax 2.8","scalerate 0.5","offset crandom 90 crandom 110 range 0 40","randvel crandom 90 crandom 100 range 40 190","angles 0 0 crandom 180","fadein 0.1","fadedelay 1.6","fade"]])])
tik('pane','a window bursts',[],[wr([16,["model cfx_ember.spr","color 1 0.75 0.4","alpha 1","life 1.0 0.4","scalemin 0.04","scalemax 0.1","offset crandom 20 crandom 20 crandom 26","randvelaxis range 60 220 crandom 110 range -20 150","accel 0 0 -500","fade"]]),wr([4,["model "+FS[0],"color 1 0.66 0.36","alpha 0.75","life 0.6 0.2","scalemin 1.0","scalemax 2.2","scalerate 0.8","offset crandom 14 crandom 14 crandom 16","randvelaxis range 40 90 crandom 30 range 10 70","angles 0 0 crandom 60","fadein 0.03","fadedelay 0.2","fade"]])])
tik('blow','a window blown out by the blast: glass, splinters of the frame, dust and smoke out of it',[],[
 wr([30,["model glass_small.spr","color 1 1 1","alpha 1","life 1.6 0.5","scalemin 0.08","scalemax 0.40","offset crandom 18 crandom 22 crandom 30","randvelaxis range 260 620 crandom 170 range 40 260","accel 0 0 -700","collision","bouncefactor 0.3","randomroll","fadedelay 1.1","fade"]]),
 wr([6,["model models/fx/crates/crate-jib-splinter.tik","life 2.6 0.6","offset crandom 18 crandom 24 crandom 30","randvelaxis range 200 460 crandom 140 range 60 240","accel 0 0 -800","collision","bouncefactor 0.3","avelocity crandom 500 crandom 500 crandom 500","scalemin 0.5","scalemax 0.9","fadedelay 2.0","fade"]]),
 wr([3,["model "+PS,"color 0.36 0.31 0.27","alpha 0.55","life 2.6 0.6","scalemin 0.8","scalemax 1.4","scalerate 0.9","offset crandom 10 crandom 16 crandom 20","randvelaxis range 120 220 crandom 50 range 20 70","angles 0 0 crandom 180","fadein 0.05","fadedelay 0.6","fade"]])])
# ---- the time table (seconds after the house is hit)
E=[]; add=lambda t,*a:E.append((t,)+a)
v=lambda p:"( %.0f %.0f %.0f )"%tuple(p)
# [user 2026-12-15 "to be clear the crash caused it, shouldn't it be more on fire?"] hundreds of gallons of fuel into a timber house:
# the impact side goes at once, the rest is engulfed within ~45 s
ST={1:(1,4),2:(14,30),3:(34,56),4:(58,82)}   # group: glow from, panes out at (east windows: already blown out at the hit)
BLOW=sorted([w for w in WN if w['N'][0]>.9],key=lambda w:np.linalg.norm((w['c']-H0)*np.array((.6,1,1))))
for k,w in enumerate(BLOW):   # the shock wave runs along the wall, nearest the corner first, over 0.35 s
    tb=.05+.35*k/max(1,len(BLOW)-1); add(tb,'fx','blow',w['c']+w['N']*6,0,4); add(tb,'snd','coop_house_pane',w['c'])
for g in sorted(HOLE): add(.05,'model','hole%d'%g,0)
FLAME={}; fi=0
# [user .108 pop-in] per window: the room's fire grows behind the glass (or in the dark of a window the crash already blew in), smoke comes
# out first, a pane bursts, and the flame that pours out starts small and grows (GROW s). The flame START times are the old ones, so the
# house is engulfed on the same schedule; what changed is that nothing appears at full size in one frame any more.
GROW=8.0
for g in (1,2,3,4):
    a,b=ST[g]; add(b+12,'model','soot%d'%g,30); hole_end=b
    for i,w in enumerate(G[g-1]):
        j=next(q for q,x in enumerate(WN) if x is w); p=w['c'].copy(); p[2]=w['lo'][2]+6; p+=w['N']*4; yaw=0 if w['N'][0]>.9 else 90
        tf=b+i*1.6+2.5+.8*i                      # the flame starts to come out (as before)
        if w['N'][0]<=.9:                          # glass: glow behind it, smoke round the frame, the pane bursts, the flame follows
            tb=tf-1.0; tc=min(a+3.0*i,tb-4.0); add(tc,'model','wglow%d'%j,max(3.0,min(14.0,tb-tc-.5)))
            add(tb-3.5,'fx','winsmoke',p,yaw,3.5+GROW); add(tb,'fx','pane',w['c']+w['N']*5,yaw,4); add(tb,'snd','coop_house_pane',w['c'])
            add(tb,'model','wopen%d'%j,1.0); add(tb+1.3,'drop','wglow%d'%j)
        else:                                      # blown in by the crash: smoke out of the dark hole, then the room lights up in it
            tc=max(a,tf-8.0); add(tc,'fx','winsmoke',p,yaw,(tf-tc)+GROW); add(tc+1.0,'model','wopen%d'%j,max(2.0,tf-tc-1.0)); hole_end=max(hole_end,tf+.3)
        add(tf,'grow','win' if fi%3!=2 else 'winfar',p,yaw,GROW); fi+=1   # every window pours flame, room after room
    if g in HOLE: add(hole_end,'drop','hole%d'%g)
add(2,'sound','coop_house_crackle'); add(0.3,'light','light1',(-6040,-1830,-6300)); add(30,'light','light2',(-6160,-2330,-6170))
add(40,'stay','eaves',(-6150,-2600,-6250),0); add(28,'stay','eaves',(-6205,-2290,-6190),0)
add(50,'sound','coop_house_roar'); add(88,'sound','coop_house_blaze')   # the roar grows with the fire: crackle, roar, the whole house
# the house works in the heat: beams cracking, snaps (variants drawn at random by the alias), more as more of it burns
_r=np.random.default_rng(77); _t=6.0
while _t<300:
    _t+=_r.uniform(2.5,7.0) if _t<120 else _r.uniform(5,12)
    _p=np.array((-6200.,-2250.,-6300.))+_r.uniform((-120,-380,-60),(120,300,120)); add(round(_t,1),'snd','coop_house_creak' if _r.random()<.55 else 'coop_house_snap1',_p)
TA=115;TB=150
# the roof catches well before it goes in
add(6,'stay','column',(-6150,-1900,-6000),0)
# [hb8 QA] the broken corner itself burns hard from the hit: flames a storey high in the hole, every floor (it stood black)
add(.4,'stay','roof',(-6075,-1770,-6500),0); add(.9,'stay','roof',(-6120,-1840,-6340),0); add(1.6,'stay','roof',(-6090,-1760,-6180),0); add(40,'stay','roof',(-6400,-2000,-5990),0); add(62,'stay','roof',RA+np.array((-14,0,-6)),0); add(64,'light','light3',(-6260,-2250,-6020)); add(84,'stay','roof',RB+np.array((-14,0,-6)),0)
add(54,'stay','eaves',(RA+np.array((14,0,10))),0); add(TA,'fall',RA); add(TA+.35,'model','roofa',0); add(70,'stay','column',(-6380,-2260,-5880),0)
add(95,'model','charred',90); add(TB,'fall',RB); add(TB+.35,'model','roofb',0)
for t,p in ((200,(-6330,-2480,-6100)),(270,(-6380,-2020,-6060)),(360,(-6330,-2640,-6120))): add(t,'fall',p)
from voxtab import TAB
for i,(t,w) in enumerate(TAB): add(3+t*.55,'snd','coop_house_'+w,(-6190,-2690 if i%3 else -2610,-6290))   # the fire is fast now: the voices end by ~80 s
add(95,'furrow','')
E.sort(key=lambda e:e[0]); s=["//-------------------------------------------------------------------","// HZM coop [house fire 2026-12-14] what happens when, seconds after the C-47 hits the farmhouse. GENERATED by","// docs/tools/t1l1_housecrash/mkburn.py; played by coop_t1l1_housefire.scr","//   k kind, n name, o place, a yaw or fade time (s), l life","//-------------------------------------------------------------------","main:"]
for i,e in enumerate(E,1):
    t,k=e[:2]; a=e[2:]; n=a[0] if isinstance(a[0],str) else ''; p=next((x for x in a if not isinstance(x,(str,int,float))),None); nums=[x for x in a if isinstance(x,(int,float))]
    s.append('\tlevel.hfT[%d] = %.1f'%(i,t)); s.append('\tlevel.hfK[%d] = "%s"'%(i,k)); s.append('\tlevel.hfN[%d] = "%s"'%(i,n))
    if p is not None: s.append('\tlevel.hfO[%d] = %s'%(i,v(p)))
    if nums: s.append('\tlevel.hfA[%d] = %g'%(i,nums[0]))
    if len(nums)>1: s.append('\tlevel.hfL[%d] = %g'%(i,nums[1]))
s+=['\tlevel.hfN0 = %d'%len(E),'end']; open(W_+r"\gags\coop_t1l1_housefire_table.scr","w",newline="\n").write("\n".join(s)+"\n"); print(len(E),'events'); pickle.dump(E,open('events.pkl','wb'))
pickle.dump(ALL,open('burn.pkl','wb'))
