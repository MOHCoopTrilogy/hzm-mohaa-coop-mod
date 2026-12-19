import sys,struct; sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools"); sys.path.insert(0, r"C:\mohaa-coop-dev\docs\tools\ea")
import numpy as np, discstock_vfs as V, mohskel as M
v=V.VFS(); b=v.read_name("models/human/allied_airborne/airborne.skd")
bones=M.read_skd_bones(b); names=[x[0] for x in bones]
nsurf,nb,ofsb,ofss=struct.unpack_from("<4i",b,72); off=ofss; S=[]
for _ in range(nsurf):
    name=b[off+4:off+68].split(b"\0")[0].decode("latin-1")
    ntri,nv,_sp,ofst,ofsv,ofsc,ofsend,ofsci=struct.unpack_from("<8i",b,off+68)
    tris=np.array([struct.unpack_from("<3i",b,off+ofst+i*12) for i in range(ntri)]).reshape(-1,3)
    V_=[];p=off+ofsv
    for _v in range(nv):
        nx,ny,nz,u,vv,nw,nm=struct.unpack_from("<5f2i",b,p); p+=28+16*nm
        ws=[]
        for _w in range(nw):
            bi,bw,ox,oy,oz=struct.unpack_from("<if3f",b,p); p+=20; ws.append((bw,bi,np.array([ox,oy,oz])))
        ws.sort(key=lambda w:-w[0]); V_.append((np.array([nx,ny,nz]),np.array([u,vv]),ws))
    S.append((name,tris,V_)); off+=ofsend
boxes={"US/UK centre-bottom (patch)":(0.47,0.80,0.57,0.98),"UK right group":(0.77,0.55,0.87,0.71),"centre island top":(0.45,0.60,0.6,0.7),"right island bottom":(0.75,0.85,0.9,0.97)}
for nm,(u0,v0,u1,v1) in boxes.items():
    acc={}
    for sname,tris,VV in S:
        for t in tris:
            vs=[VV[i] for i in t]; uv=np.array([x[1] for x in vs]); c=uv.mean(0)
            if not(u0<=c[0]<=u1 and v0<=c[1]<=v1): continue
            bi=vs[0][2][0][1]
            if any(x[2][0][1]!=bi for x in vs): continue
            P=np.array([x[2][0][2] for x in vs]); n=sum(x[0] for x in vs)
            dP=np.array([P[1]-P[0],P[2]-P[0]]).T; dU=np.array([uv[1]-uv[0],uv[2]-uv[0]]).T
            if abs(np.linalg.det(dU))<1e-9: continue
            J=dP@np.linalg.inv(dU); du,dv=J[:,0],J[:,1]
            key=(sname,names[bi]); a=acc.setdefault(key,[0,np.zeros(3),np.zeros(3),0.0])
            a[0]+=1; a[1]+=du/np.linalg.norm(du); a[2]+=dv/np.linalg.norm(dv); a[3]+=np.sign(np.cross(du,dv)@n)
    print("==",nm)
    for k,a in acc.items(): print("  ",k,"tris",a[0],"du",(a[1]/a[0]).round(2),"dv",(a[2]/a[0]).round(2),"handed",a[3]/a[0])
