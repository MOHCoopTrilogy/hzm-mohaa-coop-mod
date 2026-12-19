import pickle,numpy as np,sys,rast
from PIL import Image
from mats import M
R=pickle.load(open('hole.pkl','rb')); H,HL,G,F=pickle.load(open('house.pkl','rb')); n=sys.argv[1]; K,I,D,rem=R[n]
B=2.2
FIRE=len(sys.argv)>3; STG=int(sys.argv[2]) if len(sys.argv)>2 else 0
def tint(k): return (np.array((1.,1,1)) if k in('soot','crack','dust') else np.array(M[k][1],float))*B
def T(g,keys,mode=0): return [(np.array([x[0] for x in t]),np.array([x[1] for x in t]),M[k][0],np.tile(tint(k),(3,1)),mode) for k in keys for t in g[k]]
rast._T['$whiteimage']=np.full((4,4,4),255,np.uint8); key='__key__'; rast._T[key]=np.full((4,4,4),(255,0,255,255),np.uint8)
def glow(g,k,s): return [(np.array([x[0] for x in t]),np.array([x[1] for x in t]),M[k][0]+'_g',np.full((3,3),s),3) for t in g[k]]
def shot(eye,yaw,pitch,fov,out,W=1500,Hh=950,stage=0):
    ks=sorted((k for k in I if M[k][2]),key=lambda k:M[k][2])
    base=np.zeros((Hh,W,3),np.uint8); base[:]=(26,34,58)
    for k in ks:
        L=T(I,[k]); a=np.asarray(rast.render(L,eye,yaw,pitch,fov,W,Hh,(255,0,255))); m=~((a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255)); base[m]=a[m]
        if M[k][3]=='bake':
            b=np.asarray(rast.render([(p,u,t,np.full((3,3),B*.7),0) for p,u,t,_,_ in glow(I,k,1)],eye,yaw,pitch,fov,W,Hh,(0,0,0))); base[m]=np.minimum(255,base[m].astype(int)+b[m])
    wl=[(p,u,t,c*B*.8*.5,al) for p,u,t,c,al in HL+G]+T(D,[k for k in D if k not in('soot','dust','crack')])+[(np.array([x[0]+np.array((.5,0,0)) for x in t]),np.zeros((3,2)),key,np.ones((3,3)),0) for t in K['mask'] if np.dot(np.cross(t[1][0]-t[0][0],t[2][0]-t[0][0]),np.array(eye)-t[0][0])<0]
    wl+=T(D,[k for k in('dust','crack','soot') if k in D],2)
    if stage:
        import burnread; wl+=burnread.stage(stage,B)
    a=np.array(rast.render(wl,eye,yaw,pitch,fov,W,Hh,(26,34,58))); m=(a[...,0]>200)&(a[...,1]<40)&(a[...,2]>200); a[m]=base[m]; Image.fromarray(a).save(out)
CAM=(((-4900,-1500,-6450),190,-8,42),((-5500,-1250,-6500),218,-10,75),((-4300,-2900,-6560),158,-9,32),((-3800,-2250,-6500),183,-5,34))
for i,(e,y,p,f) in enumerate(CAM): shot(e,y,p,f,'pv%s_%d.png'%(n,i),stage=STG)
