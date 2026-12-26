# Bakes the particle sprite sheet used by the FX engine in index.html (assets/fx/atlas.webp).
# 8 x 4 cells of 256 px, white on transparent (the engine tints them). python fx_atlas.py out.webp
import numpy as np,cv2,sys,math
from PIL import Image
N=256;SS=4;M=N*SS;rng=np.random.default_rng(8)
yy,xx=np.mgrid[0:N,0:N].astype(np.float32);X=(xx-127.5)/128;Y=(yy-127.5)/128;R=np.hypot(X,Y);A=np.arctan2(Y,X)
st=lambda a,b,t:(lambda q:q*q*(3-2*q))(np.clip((t-a)/(b-a),0,1))
def nz(s,seed=0):
  r=np.random.default_rng(seed);n=cv2.resize(r.random((int(N/s)+3,int(N/s)+3)).astype(np.float32),(N,N),interpolation=cv2.INTER_CUBIC);return np.clip(n,0,1)
def poly(P,blur=0,val=1):
  im=np.zeros((M,M),np.float32);[cv2.fillPoly(im,[np.int32((np.array(p)*.5+.5)*M)],val) for p in P];im=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA)
  return cv2.GaussianBlur(im,(0,0),blur) if blur else im
bl=lambda im,s:cv2.GaussianBlur(im,(0,0),s)
C={}
C[0]=np.clip(np.exp(-(R*2.35)**2)*(1-st(.82,1,R)),0,1)
C[1]=np.clip(1-st(.80,.86,R),0,1)*.97+.35*np.exp(-((R-.84)/.07)**2)*(1-st(.9,1,R))
C[2]=np.clip(1/(1+(np.abs(Y)*60)**1.6)*(1-np.abs(X))**2.2+1/(1+(np.abs(X)*60)**1.6)*(1-np.abs(Y))**2.2+np.exp(-(R*7)**2)*.9,0,1)*(1-st(.93,1,np.maximum(abs(X),abs(Y))))
C[3]=np.exp(-((R-.80)/.030)**2)+.28*np.exp(-((R-.80)/.085)**2)*(1-st(.92,1,R))
def swirl(turn,w0,seed,streak):
  o=np.zeros((N,N),np.float32)
  for base,span,rad,w,am in turn:
    t=((A-base)%(2*math.pi))/span; ok=t<=1; prof=np.clip(np.sin(np.clip(t,0,1)*math.pi),0,1)**.75*(1-.35*t); r0=rad*(1-.10*t); d=(R-r0)/(w0*w*prof+1e-3)
    s=1-streak*(.5+.5*np.sin(d*7+3*np.sin(t*6+seed)))*st(.15,.7,t); o=np.maximum(o,np.where(ok,np.exp(-np.abs(d)**2.6)*s*am*st(0,.06,t),0))
  return o*(1-st(.95,1,R))
C[4]=swirl([(0,4.6,.80,1,1),(3.4,3.0,.62,.6,.9)],.20,1,.42)
C[5]=swirl([(0.3,2.0,.86,.5,1),(2.4,1.7,.74,.45,.9),(4.3,1.8,.88,.4,.95),(1.4,1.5,.58,.4,.8),(5.2,1.6,.62,.35,.8)],.17,3,.3)
def spikes(n,r0,r1,seed,j=.35):
  r=np.random.default_rng(seed);p=[]
  for i in range(n):
    a=(i+r.uniform(-j,j)*.5)*2*math.pi/n;L=r1*r.uniform(.55,1);b=a+math.pi/n;p+=[(L*math.cos(a),L*math.sin(a)),(r0*r.uniform(.8,1.15)*math.cos(b),r0*r.uniform(.8,1.15)*math.sin(b))]
  return p
s6=poly([spikes(7,.36,.97,4)]);C[6]=s6*(.55+.45*st(.1,.8,R))
C[7]=np.clip(poly([spikes(13,.40,.97,9)],1.2)*.85+np.exp(-(R*2.6)**2)*.6,0,1)
C[8]=poly([[(0,-.95),(.26,-.28),(.12,.95),(-.12,.95),(-.26,-.28)]])*.62+poly([[(0,-.95),(.26,-.28),(.02,.95),(-.04,-.3)]])*.38
C[9]=poly([[(0,-.78),(.74,.56),(-.74,.56)]],.8)
C[10]=np.clip(poly([[(-.24,-.8),(.24,-.8),(.24,.8),(-.24,.8)],[(-.8,-.24),(.8,-.24),(.8,.24),(-.8,.24)]],1.5)+.35*bl(poly([[(-.24,-.8),(.24,-.8),(.24,.8),(-.24,.8)],[(-.8,-.24),(.8,-.24),(.8,.24),(-.8,.24)]]),12),0,1)
C[11]=poly([[(-.62,-.62),(.62,-.62),(.62,.62),(-.62,.62)]],1.5)*.75+bl(poly([[(-.62,-.62),(.62,-.62),(.62,.62),(-.62,.62)]]),14)*.3
C[12]=np.exp(-(np.abs(Y)/(.16*(1-.55*np.abs(X))+.01))**2.4)*(1-st(.45,1,np.abs(X)))
u=np.clip((1-Y)/2,0,1);C[13]=np.exp(-(np.abs(X)/(.05+.34*(u)))**3)*(1-st(.35,1,u))*st(0,.04,u)
def tongues(seed,n=9,sp=.8,h0=.6,h1=1.75):
  r=np.random.default_rng(seed);P=[]
  for i in range(n):
    x=(-1+2*(i+.5)/n)*sp*.6;h=r.uniform(h0,h1)*(1-abs(x)*.6);lean=x*.75+r.uniform(-.1,.1);w=r.uniform(.07,.14);y=[.95-h*q for q in(0,.35,.7,1)]
    P.append([(x-w,.95),(x-w*1.15+lean*.2,y[1]),(x+lean*.6-w*.45,y[2]),(x+lean,max(-.97,y[3])),(x+lean*.55+w*.5,y[2]),(x+w*1.1+lean*.2,y[1]),(x+w,.95)])
  return P
f=poly(tongues(3),.8);C[14]=np.clip(f*(.35+.65*st(-1,.8,Y))+.8*np.exp(-((X/.5)**2+((Y-.75)/.35)**2)),0,1)*(1-st(.94,1,Y)*.6)
puff=np.zeros((N,N),np.float32)
for i in range(16):
  a=rng.uniform(0,6.28);d=rng.uniform(0,.46);r=rng.uniform(.2,.42);puff=np.maximum(puff,np.exp(-(np.hypot(X-d*math.cos(a),Y-d*math.sin(a))/r)**3)*rng.uniform(.6,1))
C[15]=puff*(.6+.4*nz(20,5))*(1-st(.85,1,R))
g=13.0;hx=np.minimum(np.hypot((xx%g)-g/2,(yy%g)-g/2),np.hypot(((xx+g/2)%g)-g/2,((yy+g/2)%g)-g/2));ds=4.6*np.clip(1.15-R*1.12,0,1)**.7;C[16]=np.clip(ds-hx+.5,0,1)*(R<.98)
q=np.abs(X)**.55+np.abs(Y)**.55;C[17]=np.clip((1-q)/.06,0,1)*.95+np.exp(-(R*4.5)**2)*.5
def rbox(hw,hh,r):
  dx=np.abs(X)-hw+r;dy=np.abs(Y)-hh+r;return np.hypot(np.maximum(dx,0),np.maximum(dy,0))+np.minimum(np.maximum(dx,dy),0)-r
d=rbox(.473,.70,.05);C[18]=np.clip(1-st(-.004,.012,d),0,1)+.55*np.exp(-np.clip(d,0,None)/.075)*(d>0)*(1-st(.85,1,np.maximum(abs(X),abs(Y))))
C[19]=np.exp(-(d/.014)**2)+.45*np.exp(-np.abs(d)/.055)*(1-st(.85,1,np.maximum(abs(X),abs(Y))))
def bolt(seed,forks):
  r=np.random.default_rng(seed);im=np.zeros((M,M),np.float32)
  def go(p,q,w,dep):
    n=9;P=[np.array(p)]
    for i in range(1,n+1):
      t=i/n;b=np.array(p)*(1-t)+np.array(q)*t;nrm=np.array([-(q[1]-p[1]),q[0]-p[0]]);b=b+nrm*r.uniform(-.13,.13)*(1 if i<n else 0);P.append(b)
      ww=max(1,int(w*(1-.72*t)*M/100));cv2.line(im,tuple(np.int32((P[-2]*.5+.5)*M).tolist()),tuple(np.int32((b*.5+.5)*M).tolist()),1.0,ww,cv2.LINE_AA)
      if dep and 1<i<n-1 and r.random()<.55: e=b+(np.array(q)-np.array(p))*r.uniform(.22,.42)+nrm*r.choice([-1,1])*r.uniform(.12,.3);go(b,np.clip(e,-.95,.95),w*(1-.72*t)*.6,dep-1)
  for a,b,w in forks: go(a,b,w,2)
  i=cv2.resize(im,(N,N),interpolation=cv2.INTER_AREA);return np.clip(i+bl(i,5)*.55+bl(i,14)*.35,0,1)
C[20]=bolt(3,[((0,.92),(.05,-.92),3.2)]);C[21]=bolt(12,[((0,.92),(-.1,-.92),2.8)]);C[22]=bolt(27,[((0,0),(.8,-.5),2),((0,0),(-.75,-.6),2.2),((0,0),(-.6,.7),1.8),((0,0),(.65,.72),2)])
dr=np.hypot(X/.62,(Y-.18)/.62);body=np.where(Y>.05,1-st(.94,1.02,dr),1-st(.94,1.02,np.abs(X)/(.60*np.clip((Y+.95),0,1)**1.25+.001)));C[23]=body*(.55+.45*st(.35,1,dr))+np.exp(-(((X+.2)/.14)**2+((Y+.05)/.2)**2))*.6
uj=np.clip((1-Y)/2,0,1);wj=(.05+.17*uj**1.6)*np.sqrt(np.clip(1-((uj-.80)/.195)**2*(uj>.80),0,1));ej=np.abs(X)/(wj+1e-3);C[24]=(1-st(.86,1.05,ej))*(.5+.5*np.exp(-((ej-.1)/.35)**2))*st(0,.5,uj)*(uj<.99)
cr=np.zeros((N,N),np.float32)
for i in range(13):
  a=math.radians(-168+i*13);L=rng.uniform(.5,.95);w=rng.uniform(.030,.055);ca,sa=math.cos(a),math.sin(a);al=X*ca+(Y-.35)*sa;pe=-X*sa+(Y-.35)*ca;t=np.clip(al/L,0,1);cr=np.maximum(cr,(np.abs(pe)<w*(1.5-t))*(al>0)*(al<L)*1.0);cr=np.maximum(cr,(np.hypot(X-ca*L,Y-.35-sa*L)<w*1.35)*1.0)
C[25]=np.clip(bl(cr,1.1)+.6*np.exp(-((X/.62)**2+((Y-.38)/.14)**2)**2),0,1)
C[26]=np.clip(st(0,.03,.86-R)*st(0,.05,np.hypot(X-.30,Y-.12)-.70),0,1)
C[27]=np.exp(-((R-.8)/.05)**2)*.8+.14*(R<.8)+np.exp(-(((X+.38)/.16)**2+((Y+.38)/.12)**2))*.9
C[28]=poly([[(-.5,-.85),(.5,-.75),(.42,.85),(-.45,.78)]],.7)
ray=np.zeros((N,N),np.float32)
for i in range(30):
  a=rng.uniform(-math.pi,math.pi);w=rng.uniform(.012,.05);da=np.abs((A-a+math.pi)%(2*math.pi)-math.pi);r1=rng.uniform(.65,1);ray=np.maximum(ray,np.exp(-(da/w)**2)*st(.10,.34,R)*(1-st(r1-.35,r1,R)))
C[29]=ray
C[30]=np.exp(-((R-.8)/(.10*np.clip(np.cos(A/2),0,1)**1.3+.004))**2)*(1-st(.95,1,R))*np.clip(np.cos(A/2),0,1)**.6
C[31]=np.ones((N,N),np.float32)
out=np.zeros((4*N,8*N,4),np.uint8);out[...,:3]=255
for k,im in C.items():
  im=np.clip(im,0,1).copy()
  if k!=31: im[:2]=im[-2:]=0;im[:,:2]=im[:,-2:]=0
  y,x=divmod(k,8);out[y*N:y*N+N,x*N:x*N+N,3]=np.round(im*255)
Image.fromarray(out).save(sys.argv[1],quality=82,alpha_quality=88,method=6)
if len(sys.argv)>2: g=out[...,3];Image.fromarray(g).resize((1600,800)).save(sys.argv[2])
