import sys,glob
from PIL import Image
pre,out=sys.argv[1],sys.argv[2];box=sys.argv[3] if len(sys.argv)>3 else None
fs=sorted(glob.glob(pre+'*.png'),key=lambda f:int(f[len(pre):-4]))
ims=[Image.open(f) for f in fs]
if box:x0,y0,x1,y1=map(int,box.split(','));ims=[im.crop((x0,y0,x1,y1)) for im in ims]
w,h=ims[0].size;sc=min(1,640/w);ims=[im.resize((int(w*sc),int(h*sc))) for im in ims];w,h=ims[0].size
cols=2;rows=(len(ims)+1)//2;s=Image.new('RGB',(w*cols,h*rows),'white')
for i,im in enumerate(ims):s.paste(im,((i%cols)*w,(i//cols)*h))
s.save(out)
