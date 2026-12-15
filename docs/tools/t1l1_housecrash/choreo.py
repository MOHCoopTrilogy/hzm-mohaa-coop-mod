"""the crash, piece by piece: poses every 0.05 s (world origin of the piece's pivot, quake angles)"""
import numpy as np,math,pickle
from scipy.interpolate import PchipInterpolator,CubicHermiteSpline
from bspgeo import B
parts,piv,g=pickle.load(open('H:/hzm_work/t1l1crash/plane.pkl','rb'))
def gz(x,y): z=B.terrain_z(x,y); return -6700. if z is None else z
def axis(a):
    p,y,r=np.radians(a); sp,cp,sy,cy,sr,cr=math.sin(p),math.cos(p),math.sin(y),math.cos(y),math.sin(r),math.cos(r)
    f=(cp*cy,cp*sy,-sp); rt=(-sr*sp*cy+cr*sy,-sr*sp*sy-cr*cy,-sr*cp); u=(cr*sp*cy+sr*sy,cr*sp*sy-sr*cy,cr*cp)
    return np.array([f,[-v for v in rt],u]).T      # columns: forward left up
def smooth(ks):
    ks=sorted(ks); t=np.array([k[0] for k in ks]); v=np.array([k[1] for k in ks],float)
    d=np.zeros_like(v); 
    for i in range(1,len(t)-1): d[i]=(v[i+1]-v[i-1])/(t[i+1]-t[i-1])
    d[0]=(v[1]-v[0])/(t[1]-t[0]); d[-1]=0
    h=CubicHermiteSpline(t,v,d,axis=0); return lambda x:h(min(max(x,t[0]),t[-1]))
# --- flight: an arc to the left over the north of the field, down to the first touch
TD=np.array((-4300.,-1250.)); R=5000.; H1=190.; A0=155.; V=1500.
def path(d):
    """place and heading d units before the first touch"""
    L=R*math.radians(H1-A0)
    h=H1-math.degrees(min(d,L)/R); s=lambda x:math.sin(math.radians(x)); c=lambda x:math.cos(math.radians(x))
    p=TD+np.array((-R*(s(H1)-s(h)),R*(c(H1)-c(h))))
    if d>L: p=p-(d-L)*np.array((c(A0),s(A0)))
    return p,h
LEN=6150.; TF=LEN/V            # touch at TF
TW=TF-.42                      # the right wing goes in the trees
TH=TF+1.52                     # the nose at the house
END=np.array((-5785.,-1728.))
def base(t):
    """the plane (its front part): origin, angles"""
    if t<=TF:
        d=(TF-t)*V; p,h=path(d); hh=46+.115*d+3.0e-5*d*d; z=gz(*TD)+hh
        pit=math.degrees(math.atan(.115+6e-5*d))*.75; rol=-14*min(1,d/1500)+3*math.sin(t*2.6)+2*math.sin(t*5.3)
        if t>TW: rol+= 26*((t-TW)/(TF-TW))**1.6
        return np.array((*p,z)),np.array((pit,h,rol))
    return None
p1,a1=base(TF)
def slide(t):
    u=min(1,(t-TF)/(TH-TF)); v0,v1=1400*(TH-TF),800*(TH-TF); D=1.0
    n=np.linalg.norm(END-TD); s=v0*u+(n-v0)*(3*u*u-2*u**3)*0+(n-v0)*u*u   # parabola: starts at v0
    d0=np.array((math.cos(math.radians(190)),math.sin(math.radians(190)))); q=TD+d0*n*.5; w=s/n
    return (1-w)**2*TD+2*w*(1-w)*q+w*w*END, w
F=smooth([(TF,(0,)),(TF+.22,(30,)),(TF+.5,(2,)),(TF+.78,(14,)),(TF+1.05,(0,)),(TF+1.3,(6,)),(TH,(22,)),(TH+.16,(34,)),(TH+.45,(6,)),(TH+.7,(0,)),(TH+5,(0,))])
FA=smooth([(TF,tuple(a1)),(TF+.16,(-7,193,10)),(TF+.42,(5,197,-9)),(TF+.75,(-3,204,-3)),(TF+1.1,(-4,209,-10)),(TH-.12,(-11,207,-7)),(TH,(-13,206,-7)),(TH+.18,(4,203,-4)),(TH+.5,(-7,199,-11)),(TH+.85,(-8.5,198,-9.5)),(TH+1.1,(-8,198,-10)),(TH+5,(-8,198,-10))])
def zrest(xy):   # belly height along the ground under nose and tail
    a=math.radians(205); c=[gz(xy[0]+k*math.cos(a),xy[1]+k*math.sin(a)) for k in (-100,0,150,300)]; return max(np.mean(c),c[2]-10)+44
def front(t):
    if t<=TF: return base(t)
    xy,w=slide(t); 
    if t>TH: k=min(1,(t-TH)/.28); xy=END+np.array((math.cos(math.radians(204)),math.sin(math.radians(204))))*55*(1-(1-k)**2)
    return np.array((*xy,zrest(xy)+F(t)[0])),FA(t)
def att(n,t): 
    o,a=front(t); return o+axis(a)@piv[n],np.array(a)
# --- the right wing: torn off in the trees, cartwheels beside the plane and comes down on the gable
w0,wa=att('wing',TW); wv=(att('wing',TW)[0]-att('wing',TW-.05)[0])/.05
TG=TH+.42
G0=np.array((-6290.,-1690.,-6010.)); ta=TG-TW; gv=900.
def wing(t):
    if t<=TW: return att('wing',t)
    if t<=TG:
        u=t-TW; v=np.array([(G0[0]-w0[0])/ta,(G0[1]-w0[1])/ta,(G0[2]-w0[2]+.5*gv*ta*ta)/ta]); p=w0+v*u+np.array((0,0,-.5*gv*u*u)); 
        k=u/ta; p=p; a=wa+np.array((-1.05*360*k,60*k,(-1.6*360-63-wa[2]-12)*k)); return p,a
    return WE(t)
gp,ga=w0*0,None
def mkWE():
    a=wa+np.array((-378,60,-1.6*360-75-wa[2])); e=np.array((-6010.,-1560.,0)); e[2]=gz(e[0],e[1])+255
    af=a+0; af=np.array((round(a[0]/360)*360-6,round((a[1]-20)/360)*360+20,round((a[2]+60)/360)*360-60))
    P=smooth([(TG,tuple(G0)),(TG+.12,(-6300,-1690,-6030)),(TG+.55,(-6190,-1640,-6080)),(TG+1.0,(-6060,-1580,-6290)),(TG+1.25,(-6020,-1562,e[2]+8)),(TG+1.42,(e[0],e[1],e[2]-4)),(TG+1.7,tuple(e)),(TG+5,tuple(e))])
    m=lambda k:tuple(a+(af-a)*k)
    A=smooth([(TG,tuple(a)),(TG+.12,m(.12)),(TG+.55,m(.45)),(TG+1.0,m(.9)),(TG+1.25,m(1.05)),(TG+1.42,m(.98)),(TG+1.7,m(1)),(TG+5,m(1))])
    return lambda t:(P(t),A(t))
WE=mkWE()
# --- the middle and the tail: break when the nose stops
TB=TH+.06; TB2=TH+.16
def part(n,tb,keys,angs):
    o,a=att(n,tb); P=smooth([(tb-.1,tuple(att(n,tb-.1)[0])),(tb,tuple(o))]+[(tb+dt,(x,y,gz(x,y)+h)) for dt,x,y,h in keys]+[(tb+6,(keys[-1][1],keys[-1][2],gz(*keys[-1][1:3])+keys[-1][3]))])
    A=smooth([(tb-.1,tuple(att(n,tb-.1)[1])),(tb,tuple(a))]+[(tb+dt,(a[0]+p,a[1]+y,a[2]+r)) for dt,p,y,r in angs]+[(tb+6,(a[0]+angs[-1][1],a[1]+angs[-1][2],a[2]+angs[-1][3]))])
    return lambda t: att(n,t) if t<=tb else (P(t),A(t))
middle=part('middle',TB,[(.18,-5690,-1590,120),(.45,-5740,-1560,135),(.75,-5735,-1590,62),(.9,-5730,-1600,68),(1.15,-5730,-1600,56)],[(.18,-14,12,-6),(.45,-20,30,-16),(.75,4,40,-22),(.9,0,41,-20),(1.15,2,42,-21)])
tail=part('tail',TB2,[(.2,-5560,-1500,250),(.5,-5540,-1530,350),(.85,-5470,-1600,290),(1.15,-5380,-1680,120),(1.32,-5365,-1690,140),(1.55,-5350,-1700,108),(1.9,-5345,-1703,104)],[(.2,28,10,-8),(.5,52,34,-26),(.85,40,62,-52),(1.15,12,78,-70),(1.32,16,80,-66),(1.55,9,82,-72),(1.9,10,82,-71)])
# --- the burning left engine: knocked off at the first touch, bounds along and stops short of the fence's side
TE=TF+.1; E0=np.array((240.,153.,5.))
def engine(t):
    if t<TE: o,a=front(t); return o+axis(a)@E0,np.array(a)
    return EN(t)
def mkE():
    o,a=front(TE); o=o+axis(a)@E0
    K=[(0,o[0],o[1],o[2]-gz(*o[:2])),(.35,-4850,-1560,190),(.7,-5130,-1700,42),(1.0,-5330,-1840,130),(1.3,-5500,-1980,44),(1.55,-5600,-2070,78),(1.85,-5680,-2150,42),(2.3,-5740,-2215,40),(2.7,-5752,-2230,38)]
    P=smooth([(TE+k[0],(k[1],k[2],gz(k[1],k[2])+k[3])) for k in K]+[(TE+7,(-5752,-2230,gz(-5752,-2230)+38))])
    A=smooth([(TE,tuple(a)),(TE+.7,(a[0]+400,a[1]+30,a[2]+60)),(TE+1.3,(a[0]+790,a[1]+70,a[2]+150)),(TE+1.85,(a[0]+1030,a[1]+100,a[2]+205)),(TE+2.7,(a[0]+1090,a[1]+108,a[2]+215)),(TE+7,(a[0]+1090,a[1]+108,a[2]+215))])
    return lambda t:(P(t),A(t))
EN=mkE()
PIECES=dict(front=lambda t:(lambda o,a:(o+axis(a)@piv['front'],np.array(a)))(*front(t)),middle=middle,tail=tail,wing=wing,engine=engine)
TEND=TH+3.2
if __name__=='__main__':
    print('TF %.2f TW %.2f TH %.2f TG %.2f'%(TF,TW,TH,TG))
    for n,f in PIECES.items():
        P=np.array([f(t)[0] for t in np.arange(0,TEND,.05)]); v=np.linalg.norm(np.diff(P,axis=0),axis=1)/.05; j=np.abs(np.diff(v)); print(n,'end',P[-1].round(),np.array(f(TEND)[1]).round(),'max dv',j.max().round(),'at',round(j.argmax()*.05,2))
