import sys,glob
from PIL import Image,ImageEnhance
d,a,b,n,w=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5]); g=float(sys.argv[6]) if len(sys.argv)>6 else 1
fs=sorted(glob.glob('out/%s/0_shot*.jpg'%d))[a:b]; ims=[Image.open(f).convert('RGB') for f in fs]; h=int(w*ims[0].height/ims[0].width)
S=Image.new('RGB',(n*w,((len(ims)+n-1)//n)*h))
for i,m in enumerate(ims): S.paste(m.resize((w,h)).point(lambda v:int(min(255,(v/255)**(1/g)*255))),((i%n)*w,(i//n)*h))
S.save('sheet.png')
