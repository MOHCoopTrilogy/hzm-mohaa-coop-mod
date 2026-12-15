# offline renderer: triangles (N,3,3), uv (N,3,2), texture id, colour mult -> image. z up, camera pos/yaw/pitch
import os, numpy as np, struct, io, re
from numba import njit
from PIL import Image
import paks
_T={}
def tex(name):
    n=name.lower().replace('\\','/'); n=re.sub(r'\.(tga|jpg|dds)$','',n)
    if n in _T: return _T[n]
    for e in ('.tga','.jpg'):
        q='H:/hzm_work/wt_t1l1crash/'+n+e
        if os.path.exists(q): _T[n]=np.asarray(Image.open(q).convert('RGBA'),dtype=np.uint8); return _T[n]
    I=paks.index(); a=None
    for e in ('.tga','.jpg','.dds'):
        if n+e in I:
            try: a=np.asarray(Image.open(io.BytesIO(paks.read(n+e))).convert('RGBA'),dtype=np.uint8); break
            except Exception as x: print('tex',n+e,x)
    if a is None: a=np.full((8,8,4),[255,0,255,255],np.uint8); print('missing tex',n)
    _T[n]=a; return a
_S=None
def shaders():
    global _S
    if _S is None:
        _S={}
        for k in paks.index():
            if k.startswith('scripts/') and k.endswith('.shader'):
                t=re.sub(r'//[^\n]*','',paks.read(k).decode('latin-1'))
                for m in re.finditer(r'(?m)^\s*([^\s{}]+)\s*\n\s*\{((?:[^{}]|\{[^{}]*\})*)\}',t): _S[m.group(1).lower()]=m.group(2)
    return _S
def shader_tex(nm):
    b=shaders().get(nm.lower())
    if b:
        for m in re.finditer(r'(?i)\b(?:map|clampmap|animmap\s+\S+)\s+(\S+)',b):
            if not m.group(1).startswith('$'): return m.group(1)
    return nm
@njit(cache=True)
def _ras(P,UV,C,T0,TW,TH,TX,W,H,img,zb,alpha):
    for t in range(P.shape[0]):
        a,b,c=P[t,0],P[t,1],P[t,2]
        d=(b[0]-a[0])*(c[1]-a[1])-(b[1]-a[1])*(c[0]-a[0])
        if abs(d)<1e-9: continue
        x0=max(0,int(np.floor(min(a[0],b[0],c[0])))); x1=min(W-1,int(np.ceil(max(a[0],b[0],c[0]))))
        y0=max(0,int(np.floor(min(a[1],b[1],c[1])))); y1=min(H-1,int(np.ceil(max(a[1],b[1],c[1]))))
        w=TW[t]; h=TH[t]
        for y in range(y0,y1+1):
            for x in range(x0,x1+1):
                px=x+.5; py=y+.5
                l1=((px-a[0])*(c[1]-a[1])-(py-a[1])*(c[0]-a[0]))/d
                l2=((b[0]-a[0])*(py-a[1])-(b[1]-a[1])*(px-a[0]))/d
                l0=1-l1-l2
                if l0<-1e-6 or l1<-1e-6 or l2<-1e-6: continue
                iz=l0*a[2]+l1*b[2]+l2*c[2]
                if iz<=zb[y,x]: continue
                u=(l0*a[2]*UV[t,0,0]+l1*b[2]*UV[t,1,0]+l2*c[2]*UV[t,2,0])/iz
                v=(l0*a[2]*UV[t,0,1]+l1*b[2]*UV[t,1,1]+l2*c[2]*UV[t,2,1])/iz
                q=T0[t]+(int(np.floor(v*h))%h)*w+(int(np.floor(u*w))%w)
                m=alpha[t]
                if m==1 and TX[q,3]<100: continue
                if m>=2:
                    e=1. if m==3 else TX[q,3]/255.
                    for k in range(3): img[y,x,k]=min(255.,img[y,x,k]*(1. if m==3 else 1-e)+e*TX[q,k]*(l0*C[t,0,k]+l1*C[t,1,k]+l2*C[t,2,k]))
                    continue
                zb[y,x]=iz
                for k in range(3): img[y,x,k]=min(255.,TX[q,k]*(l0*C[t,0,k]+l1*C[t,1,k]+l2*C[t,2,k]))
def render(tris,eye,yaw,pitch,fov,W=1600,H=900,bg=(30,34,48)):
    """tris: list of (P(3,3), uv(3,2), texname, col(3,3), alphatest)"""
    P=np.array([t[0] for t in tris],float); UV=np.array([t[1] for t in tris],float); C=np.array([t[3] for t in tris],float)
    names=sorted({t[2] for t in tris}); off={};L=[];o=0
    for n in names: a=tex(n); off[n]=(o,a.shape[1],a.shape[0]); L.append(a.reshape(-1,4)); o+=a.shape[0]*a.shape[1]
    TX=np.concatenate(L); T=np.array([off[t[2]] for t in tris]); al=np.array([int(t[4]) for t in tris])
    y,p=np.radians(yaw),np.radians(pitch)
    f=np.array([np.cos(y)*np.cos(p),np.sin(y)*np.cos(p),-np.sin(p)]); r=np.array([np.sin(y),-np.cos(y),0]); u=np.cross(r,f)
    q=P-np.array(eye); X=q@r; Y=q@u; Z=q@f
    # near clip
    n=4.0; oP,oUV,oC,oT,oA=[],[],[],[],[]
    V=np.stack([X,Y,Z],-1)
    keep=(Z>n).all(1); part=(Z>n).any(1)&~keep
    oP=[V[keep]];oUV=[UV[keep]];oC=[C[keep]];oT=[T[keep]];oA=[al[keep]]
    for i in np.where(part)[0]:
        poly=[np.concatenate([V[i,k],UV[i,k],C[i,k]]) for k in range(3)]; out=[]
        for k in range(3):
            a,b=poly[k],poly[(k+1)%3]
            if a[2]>n: out.append(a)
            if (a[2]>n)!=(b[2]>n): s=(n-a[2])/(b[2]-a[2]); out.append(a+(b-a)*s)
        for k in range(1,len(out)-1):
            t=np.array([out[0],out[k],out[k+1]]); oP.append(t[None,:,:3]);oUV.append(t[None,:,3:5]);oC.append(t[None,:,5:]);oT.append(T[i:i+1]);oA.append(al[i:i+1])
    V=np.concatenate(oP);UV=np.concatenate(oUV);C=np.concatenate(oC);T=np.concatenate(oT);al=np.concatenate(oA)
    F=W/2/np.tan(np.radians(fov/2)); S=np.empty_like(V); S[...,0]=W/2+V[...,0]/V[...,2]*F; S[...,1]=H/2-V[...,1]/V[...,2]*F; S[...,2]=1/V[...,2]
    img=np.zeros((H,W,3)); img[:]=bg; zb=np.zeros((H,W))
    _ras(S,UV,C,T[:,0],T[:,1],T[:,2],TX,W,H,img,zb,al)
    return Image.fromarray(img.clip(0,255).astype(np.uint8))
# ---- skd
def skd(path,skc=None):
    b=paks.read(path) if not hasattr(path,'read') else path.read()
    ver,=struct.unpack_from('<i',b,4); ns,nb,ob,os_,oe=struct.unpack_from('<5i',b,72); S=[];o=os_
    for s in range(ns):
        nm=b[o+4:o+68].split(b'\0')[0].decode(); nt,nv,_,ot,ov,oc,oend,oci=struct.unpack_from('<8i',b,o+68); V=[];p=o+ov
        for v in range(nv):
            n=struct.unpack_from('<3f',b,p); uv=struct.unpack_from('<2f',b,p+12); nw,nm2=struct.unpack_from('<2i',b,p+20); p+=28+16*nm2
            W=[struct.unpack_from('<if3f',b,p+20*k) for k in range(nw)]; p+=20*nw; V.append((n,uv,W))
        S.append((nm,V,[struct.unpack_from('<3i',b,o+ot+12*k) for k in range(nt)])); o+=oend
    bones=[]; p=ob
    for i in range(nb):
        bn=b[p:p+32].split(b'\0')[0].decode(); pa=b[p+32:p+64].split(b'\0')[0].decode(); ty,ob2,oc2,ob3,oe2=struct.unpack_from('<5i',b,p+64); bones.append((bn,pa)); p+=oe2
    return ver,S,bones
def skcpose(path,frame=0):
    b=paks.read(path)
    if b[4] not in (13,14): return {}
    _,ver,fl,end,ft=struct.unpack_from('<4s3if',b,0); nc,oc,nf=struct.unpack_from('<3i',b,36)
    if b[4]==13: ov,=struct.unpack_from('<i',b,48+48*frame+44)
    else: ov=48+48*nf+16*nc*frame   # v14: channels packed after the frames (skeletor ConvertSkelFileToGame)
    return {b[oc+32*i:oc+32*i+32].split(b'\0')[0].decode():struct.unpack_from('<4f',b,ov+16*i) for i in range(nc)}
def qmat(q):
    x,y,z,w=q; return np.array([[1-2*(y*y+z*z),2*(x*y-w*z),2*(x*z+w*y)],[2*(x*y+w*z),1-2*(x*x+z*z),2*(y*z-w*x)],[2*(x*z-w*y),2*(y*z+w*x),1-2*(x*x+y*y)]])
def posed(skdp,skcp,scale=1.0):
    ver,S,bones=skd(skdp); ps=skcpose(skcp) if skcp else {}; M={}
    for bn,pa in bones:
        R=qmat(ps.get(bn+' rot',(0,0,0,1))); t=np.array(ps.get(bn+' pos',(0,0,0,0))[:3]);
        if pa in M: Rp,tp=M[pa]; t=Rp@t+tp; R=Rp@R
        M[bn]=(R,t)
    out={}
    for nm,V,T in S:
        P=[];N=[]
        for n,uv,W in V:
            P.append(sum(w*(M[bones[bi][0]][0]@np.array((x,y,z))+M[bones[bi][0]][1]) for bi,w,x,y,z in W)); N.append(M[bones[W[0][0]][0]][0]@np.array(n))
        out.setdefault(nm,[]).append((np.array(P)*scale,np.array(N),np.array([v[1] for v in V]),np.array(T)))
    return out,bones,M
