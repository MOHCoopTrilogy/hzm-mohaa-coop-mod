import zipfile,glob,os
GOG=r"G:\GOG\Medal of Honor - Allied Assault War Chest"
_Z=None
def index():
    global _Z
    if _Z is None:
        _Z={}
        L=[]
        for s in ("main","mainta"): L+=sorted(glob.glob(os.path.join(GOG,s,"*.pk3")),key=lambda p:os.path.basename(p).lower())
        L+=sorted(glob.glob(os.path.join(GOG,"maintt","pak*.pk3")),key=lambda p:os.path.basename(p).lower())
        M=r"H:\hzm_work\t1l1dz\run\home\maintt"
        L+=[p for p in sorted(glob.glob(M+r"\*.pk3")) if 'dz.pk3' not in p and 'mapclips' not in p]
        for p in L:
            z=zipfile.ZipFile(p)
            for n in z.namelist(): _Z[n.lower()]=(z,n,os.path.basename(p))
    return _Z
def read(n):
    z,m,_=index()[n.lower()]; return z.read(m)
def find(sub): return sorted(k for k in index() if sub.lower() in k)
