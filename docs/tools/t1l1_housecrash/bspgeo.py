import sys; sys.path.insert(0,r"H:\hzm_work\t1l1dz\tools")
from ents import B
import struct,numpy as np,rast
b=B.b
def L(i):
    o,n=struct.unpack_from("<ii",b,12+i*8); return b[o:o+n]
S=L(3);V=L(4);I=np.frombuffer(L(5),'<i4');LM=np.frombuffer(L(2),np.uint8).reshape(-1,128,128,3)
VF=np.frombuffer(V,dtype=[('p','<f4',3),('uv','<f4',2),('lm','<f4',2),('n','<f4',3),('c','u1',4)])
def surfs(lo,hi):
    for i in range(len(S)//108):
        sh,fog,typ,fv,nv,fi,ni,lm=struct.unpack_from("<8i",S,i*108)
        v=VF[fv:fv+nv]
        if nv==0: continue
        P=v['p'];
        if (P.max(0)<lo).any() or (P.min(0)>hi).any(): continue
        yield i,B.shaders[sh][0],typ,v,I[fi:fi+ni].reshape(-1,3) if typ!=2 else None,lm,struct.unpack_from("<2i",S,i*108+96)
def lmcol(v,lm):
    if lm<0 or lm>=len(LM): return np.ones((len(v),3))*.5
    x=np.clip((v['lm'][:,0]*128).astype(int),0,127); y=np.clip((v['lm'][:,1]*128).astype(int),0,127)
    return LM[lm][y,x]/255.*2
def world(lo,hi,skip=lambda n:False,lit=True):
    T=[]
    for i,nm,typ,v,idx,lm,wh in surfs(np.array(lo),np.array(hi)):
        if 'nodraw' in nm or 'textures/common/' in nm or skip(nm): continue
        t=rast.shader_tex(nm); al='alphafunc' in (rast.shaders().get(nm.lower()) or '').lower(); c=lmcol(v,lm) if lit else np.ones((len(v),3))*.8
        if typ==2:
            w,h=wh; idx=[(y*w+x,y*w+x+1,(y+1)*w+x) for y in range(h-1) for x in range(w-1)]+[(y*w+x+1,(y+1)*w+x+1,(y+1)*w+x) for y in range(h-1) for x in range(w-1)]
        for q in idx: q=list(q); T.append((v['p'][q],v['uv'][q],t,c[q],al))
    return T
def terrain(lo,hi):
    T=[]
    for (x0,y0),(base,hm) in B.terrain.items():
        if x0+512<lo[0] or x0>hi[0] or y0+512<lo[1] or y0>hi[1]: continue
        z=np.array(list(hm),float).reshape(9,9)*2+base
        for j in range(8):
            for i in range(8):
                p=lambda a,b_:(x0+a*64,y0+b_*64,z[b_,a]); uv=lambda a,b_:(a/4,b_/4)
                for q in (((i,j),(i+1,j),(i,j+1)),((i+1,j),(i+1,j+1),(i,j+1))):
                    T.append((np.array([p(*k) for k in q]),np.array([uv(*k) for k in q]),'textures/wilderness/m3l3grass_1',np.full((3,3),.35),False))
    return T
