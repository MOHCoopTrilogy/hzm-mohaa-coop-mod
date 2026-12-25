import sys,json,math; sys.path.insert(0,r"C:\mohaa-coop-dev\docs\tools"); import bsptrace
B=bsptrace.BSP.load("t1l2"); L=json.load(open("lanes.json"))["l"]
def seg(p,a,b):
    t=((p[0]-a[0])*(b[0]-a[0])+(p[1]-a[1])*(b[1]-a[1]))/max(1,(b[0]-a[0])**2+(b[1]-a[1])**2);t=max(0,min(1,t));return math.dist(p,(a[0]+t*(b[0]-a[0]),a[1]+t*(b[1]-a[1])))
R=[]
for x in range(-110,400,6):
    for y in range(3640,4400,6):
        if not(y>4170 or y<3860): continue
        c=min(seg((x,y),*l) for l in L)
        if c<42: continue
        if B.trace_box((x,y,10),(x,y,11),(-24,-24,10),(24,24,50)): continue
        R.append((x,y,round(c)))
print("north",[r for r in R if r[1]>4170 and r[0]<140][:40]); print("south",[r for r in R if r[1]<3860 and r[0]<100][:30],len(R))
def corners(x,y,yaw,hl,hd):
    r=math.radians(yaw);f=(math.cos(r),math.sin(r));l=(-f[1],f[0]); return [(x+f[0]*a*hd+l[0]*b*hl,y+f[1]*a*hd+l[1]*b*hl) for a in(-1,0,1) for b in(-1,-.5,0,.5,1)]
best=[]
for yaw in (300,315,330,345):
    for x in range(-110,20,5):
        for y in range(4220,4340,5):
            C=corners(x,y,yaw,26,17); c=min(seg(p,*l) for p in C for l in L)
            r=math.radians(yaw); bx,by=x-34*math.cos(r),y-34*math.sin(r)
            free=B.trace_box((bx,by,10),(bx,by,11),(-16,-16,4),(16,16,90)) is None and all(B.trace((p[0],p[1],60),(p[0],p[1],10)) is None for p in C)
            if free: best.append((round(c),x,y,yaw))
best.sort(reverse=True); print(best[:12])
for q in [(-75,4270,315),(-78,4272,315),(-75,4275,320),(-70,4275,310),(-80,4275,300)]: print(q,[b for b in best if b[1:]==q] , round(min(seg(p,*l) for p in corners(q[0],q[1],q[2],26,17) for l in L)))
for y in range(4200,4360,10): 
    h=B.trace((0,y,40),(-200,y,40)); print(y,round(-200*h[0]) if h else None,end="; ")
print()
for x in range(-110,40,15):
    h=B.trace((x,4210,40),(x,4500,40)); print(x,round(4210+290*h[0]) if h else None,end="; ")
