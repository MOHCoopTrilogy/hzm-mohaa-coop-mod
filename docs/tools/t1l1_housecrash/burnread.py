import pickle,numpy as np
A=None
def stage(st,B):
    """what stands at stage 1..5 as overlay triangles"""
    global A
    if A is None: A=pickle.load(open('burn.pkl','rb'))
    P='textures/coop_fx/housecrash/'; out=[]
    def put(n,al=1.):
        for mat,G in A[n].items():
            t=mat[3:]; 
            for Pp,N,U,T in G:
                for q in T:
                    p=Pp[list(q)]+np.array((-6060.,-1740.,-6540.)); u=U[list(q)]
                    if t.startswith('win') or t=='yard': out.append((p,u,P+t,np.full((3,3),B*.55),3))
                    elif t.startswith('out') : out.append((p,u,P+t,np.full((3,3),B),0)); out.append((p+N[q[0]]*.2,u,P+t+'_g',np.full((3,3),B*.55),3))
                    elif t.startswith('roof'): out.append((p,u,P+t,np.full((3,3),B),2)); out.append((p,u,P+t+'_g',np.full((3,3),B*.55),3))
                    else: out.append((p,u,P+{'plume':'plume','char':'sootwall'}[t],np.full((3,3),B),2))
    if st>=5: put('hc_charred')
    for g in (1,2,3,4):
        if st==1 and g<3 or st==2 and g>2: put('hc_glow%d'%g)
        if st==2 and g<3 or st>=3: put('hc_soot%d'%g); put('hc_open%d'%g)
    if st>=4: put('hc_roofa')
    if st>=5: put('hc_roofb')
    return out
