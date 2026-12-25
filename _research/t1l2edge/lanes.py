import sys,json,math; sys.path.insert(0,r"C:\mohaa-coop-dev\docs\tools"); import bsptrace,time
B=bsptrace.BSP.load("t1l2"); mi=(-15,-15,30);ma=(15,15,80); T=time.time()
N=[]
for e in B.entities():
    if e.get("classname")=="info_pathnode":
        o=[float(v) for v in e["origin"].split()]
        if -700<o[0]<1300 and 3150<o[1]<4760 and o[2]<150: N.append((o[0],o[1]))
z=0; L=[]
def gz(x,y):
    t=B.terrain_z(x,y); h=B.trace((x,y,60),(x,y,-60)); a=60-120*h[0] if h else -99
    return max(a,t if t is not None else -99)
G=[0]*len(N)
for i in range(len(N)):
    for j in range(i):
        a,b=N[i],N[j]; d=math.dist(a,b)
        if d>1100 or time.time()-T>160: continue
        if B.trace_box((*a,G[i]+2),(*b,G[j]+2),mi,ma) is None: L.append((a,b))
json.dump({"n":N,"g":G,"l":L},open("lanes.json","w")); print(len(N),len(L),round(time.time()-T),list(zip(N,[round(g) for g in G])))

import itertools
def dseg(p,a,b):
    ax,ay=a;bx,by=b;t=((p[0]-ax)*(bx-ax)+(p[1]-ay)*(by-ay))/max(1,(bx-ax)**2+(by-ay)**2);t=max(0,min(1,t));return math.dist(p,(ax+t*(bx-ax),ay+t*(by-ay)))
Y=[l for l in L if any(0<q[0]<900 and 3400<q[1]<4520 for q in l)]
print("yard lanes",len(Y)); 
for y in range(4520,3400,-40):
    print(y," ".join("%4d"%min(dseg((x,y),*l) for l in Y) if B.trace_box((x,y,10),(x,y,11),(-45,-45,25),(45,45,60)) is None else "  ##" for x in range(0,840,40)))
print("     "," ".join("%4d"%x for x in range(0,840,40)))
