from genhole import *
import pickle
import genhole
R={}
for n,z in (("1",-6215.),("2",-5600.)):
    genhole.bake_on=(n=="2"); K,M,D,rem=hole(z); write("hc_mask"+n,K); write("hc_room"+n,M); write("hc_rub"+n,D); R[n]=(K.g,M.g,D.g,rem)
pickle.dump(R,open("hole.pkl","wb"))
