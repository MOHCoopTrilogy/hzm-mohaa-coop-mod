import sys,numpy as np,pickle,rast
from PIL import Image,ImageDraw
from bspgeo import world,terrain
import choreo as C
from mats import M
import os
if not os.path.exists('scene.pkl'):
    pickle.dump(world((-7000,-3000,-6800),(-6080,-1750,-5700))+world((-5800,-1800,-6900),(-5000,-900,-6200),lit=True)+terrain((-7400,-4600),(1700,0)),open('scene.pkl','wb'))
SC=pickle.load(open('scene.pkl','rb')); R=pickle.load(open('hole.pkl','rb'))
W1='textures/models/vehicles/c47_destroyed/c47_destroyed'
def piece(d,o,A,off,tex,c): P=(d[0]-off)@A.T+o; return [(P[t],d[2][t],tex,np.full((3,3),c),False) for t in d[3]]
BR=2.2
def frame(t,eye,yaw,pitch,fov,W,H):
    T=[(p,u,tx,c*BR,a) for p,u,tx,c,a in SC]
    if t<C.TF:
        o,a=C.front(t); A=C.axis(a)
        if t<C.TW:
            for d in C.g['hull']: T+=piece(d,o,A,0,'textures/models/vehicles/c47_damage_tail/C47',1.3)
        else:
            for n in('front','middle','tail','wing'): o,a=C.PIECES[n](t); T+=piece(C.parts[n],o,C.axis(a),C.piv[n],W1,1.8)
    else:
        for n,f in C.PIECES.items(): o,a=f(t); T+=piece(C.parts[n],o,C.axis(a),C.piv.get(n,0),W1,1.8)
    k='2' if t>C.TG+.5 else ('1' if t>C.TH+.05 else None)
    if k:
        K,I,D,rem=R[k]
        T+=[(np.array([x[0] for x in q]),np.array([x[1] for x in q]),M[m][0],np.tile(M[m][1],(3,1))*BR,False) for m in D for q in D[m] if m!='soot']
        T+=[(np.array([x[0] for x in q]),np.zeros((3,2)),'$w',np.full((3,3),.05),False) for q in K['mask']]
    return rast.render(T,eye,yaw,pitch,fov,W,H,(50,58,80))
rast._T['$w']=np.full((4,4,4),255,np.uint8)
CAM={'mill':((-2100,-3500,-6560),154,2,62),'road':((-2500,-2850,-6600),164,-1,58),'close':((-4300,-2900,-6500),150,2,75)}
if __name__=='__main__':
    cam=sys.argv[1]; t0,t1,dt=map(float,sys.argv[2:5]); e,y,p,f=CAM[cam]; fr=[]
    if len(sys.argv)>5: y=float(sys.argv[5])
    for t in np.arange(t0,t1,dt): im=frame(t,e,y,-p if 0 else p,f,640,360); ImageDraw.Draw(im).text((6,4),'%.2f'%t,fill=(255,255,0)); fr.append(im)
    n=4; S=Image.new('RGB',(n*640,((len(fr)+n-1)//n)*360)); [S.paste(x,((i%n)*640,(i//n)*360)) for i,x in enumerate(fr)]; S.save('film_%s.png'%cam)
