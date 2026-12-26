# Bakes the see-through wave that slides over the sand (assets/bg/wave.webp). python wave.py out.png
import numpy as np,cv2,sys
from scipy.spatial import cKDTree
W,H,S=1760,380,1.25; w,h=int(W*S),int(H*S); rng=np.random.default_rng(11)
X,Y=np.meshgrid(np.arange(w)/S,np.arange(h)/S); X=X.astype(np.float32);Y=Y.astype(np.float32)
def nz(sx,sy):
  n=cv2.resize(rng.standard_normal((int(H/sy)+3,int(W/sx)+3)).astype(np.float32),(w,h),interpolation=cv2.INTER_CUBIC); return n/n.std()
x=X[0]; e=300+16*np.sin(x/210+.6)+9*np.sin(x/83+2)+22*np.sin(x/520+1.2); e=e+np.interp(x,np.linspace(0,W,60),rng.standard_normal(60))*2.6
D=(e[None]-Y)                                            # px behind the water's edge
def vor(cell,wp,sq):                                      # lacy foam = gaps between cells
  u=X+nz(60,40)*wp+nz(22,16)*wp*.4; v=(Y+nz(60,40)*wp)*sq; pts=np.stack(np.meshgrid(np.arange(-2*cell,W+2*cell,cell),np.arange(-2*cell,H*sq+2*cell,cell)),-1).reshape(-1,2)+rng.uniform(-.48,.48,(int(np.ceil((W+4*cell)/cell))*int(np.ceil((H*sq+4*cell)/cell)),2))*cell
  d,_=cKDTree(pts).query(np.stack([u,v],-1).reshape(-1,2),k=2,workers=-1); return ((d[:,1]-d[:,0])/cell).reshape(h,w).astype(np.float32)
st=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
v1=vor(34,7,1.25); v2=vor(15,4,1.2); v3=vor(95,16,1.7); br=.5+.5*np.tanh(nz(130,46))
a=st(0,3,D)
sh=np.array([176,232,226]); md=np.array([104,211,214]); dp=np.array([58,176,196]); t1=st(10,120,D)[...,None]; t2=st(110,300,D)[...,None]
C=sh*(1-t1)+md*t1; C=C*(1-t2)+dp*t2; alpha=a*(.30+.42*st(0,130,D)+.22*st(130,300,D))
cau=(1-st(0,.10,v3))*.30*st(30,120,D); C=C+(255-C)*cau[...,None]
near=np.exp(-np.clip(D-4,0,None)/34); foam=np.maximum((1-st(.05,.30+.45*near,v1))*(.18+.82*np.exp(-D/80))*(.35+.65*br),(1-st(.10,.50,v2))*near*.95)
b2=np.exp(-((D-128-14*np.sin(X/150))/20)**2)*br; foam=np.maximum(foam,(1-st(.05,.42,v1))*b2*.8)
lip=st(0,2,D)*(1-st(5+4*br,12+8*br,D)); foam=np.clip(np.maximum(foam,lip*.97),0,1)*a
C=C*(1-foam[...,None])+np.array([255,254,250])*foam[...,None]; A=np.maximum(alpha,foam)
sd=np.clip(1-np.abs(D+7)/13,0,1)**1.4*.30*(D<2)              # wet, shaded sand right under the lip
wet=np.exp(np.clip(D,None,0)/26)*.16*(D<=0); s_=np.maximum(sd,wet)*(1-A); A2=A+s_; C=(C*A[...,None]+np.array([120,84,58])*s_[...,None])/np.maximum(A2,1e-4)[...,None]
A2*=st(0,26,H-Y)
cv2.imwrite(sys.argv[1],np.dstack([np.clip(C[...,::-1],0,255),np.clip(A2,0,1)*255]).astype(np.uint8))
