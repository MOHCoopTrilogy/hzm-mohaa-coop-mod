import pickle,numpy as np,sys,rast
from PIL import Image
from mats import M
R=pickle.load(open('hole.pkl','rb')); H,HL,G,F=pickle.load(open('house.pkl','rb')); n=sys.argv[1]; K,I,D,rem=R[n]
def T(g,keys,c=None): return [(np.array([x[0] for x in t]),np.array([x[1] for x in t]),M[k][0],np.tile(M[k][1],(3,1))*B,False) for k in keys for t in g[k]]
B=2.6   # brightened preview
rast._T['\$whiteimage'.replace('\\','')]=np.full((4,4,4),255,np.uint8); key='__key__'; rast._T[key]=np.full((4,4,4),(255,0,255,255),np.uint8)
def shot(eye,yaw,pitch,fov,out,W=1500,Hh=950):
    e0=eye
    ks=sorted((k for k in I if M[k][2]),key=lambda k:M[k][2])
    base=np.zeros((Hh,W,3),np.uint8); base[:]=(40,44,60)
    for k in ks:
        a=np.asarray(rast.render(T(I,[k]),eye,yaw,pitch,fov,W,Hh,(255,0,255))); m=~((a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255)); base[m]=a[m]
    wl=[(p,u,t,c*B*.8,al) for p,u,t,c,al in HL+G]+T(D,[k for k in D if k!='soot'])+[(np.array([x[0]+np.array((.5,0,0)) for x in t]),np.zeros((3,2)),key,np.ones((3,3)),False) for t in K['mask'] if np.dot(np.cross(t[1][0]-t[0][0],t[2][0]-t[0][0]),np.array(e0)-t[0][0])<0]
    a=np.array(rast.render(wl,eye,yaw,pitch,fov,W,Hh,(90,100,130))); m=(a[...,0]==255)&(a[...,1]==0)&(a[...,2]==255); a[m]=base[m]; Image.fromarray(a).save(out)
for i,(e,y,p,f) in enumerate((((-4900,-1500,-6450),190,-8,42),((-5500,-1250,-6500),218,-10,75),((-3600,-2700,-6560),161,-7,30))): shot(e,y,p,f,'pv%s_%d.png'%(n,i))
