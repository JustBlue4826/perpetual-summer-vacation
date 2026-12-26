# Short Rest scene: a quiet evening-gold beach camp, same models and ink style as the map. python rest.py out.webp
import sys,os;HERE=os.path.dirname(os.path.abspath(__file__));_o=sys.argv[1];sys.argv=['map.py','/tmp','1'];_s=open(os.path.join(HERE,'map.py')).read();exec(_s[:_s.index('# ---- layout')])
from mathutils import Vector
W,H=1680,960;SS=2;P.update(sandA='#fbe9d2',sandB='#f3d6b8',wet='#e9b9a2',foam='#fffdf8',sea1='#9ee0dc',sea2='#6fcaca',sea3='#4fb0ba',sea4='#3f9bab')
def strip(y0,y1,c,z=0,amp=0,f=1.3,ph=0,x=60):
  o=O(0,0);n=90;V=[]
  for i in range(n+1): a=-x+2*x*i/n;V+=[(a,y0+amp*math.sin(a*f+ph)+amp*.5*math.sin(a*f*2.7+ph),z),(a,y1+amp*.6*math.sin(a*f*.8+ph+1),z)]
  o.add(V,[(2*i,2*i+2,2*i+3,2*i+1) for i in range(n)],c);o.done()
strip(-20,400,'sea4',-.05,x=400);strip(-20,34,'sea3',-.04,.5,.5,x=90);strip(-20,17,'sea2',-.03,.4,.6,1);strip(-20,10.5,'sea1',-.02,.3,.8,2);strip(-20,8.6,'foam',-.01,.22,.9,2.2);strip(-20,8.1,'wet',0,.22,.9,2.4);strip(-20,7.2,'sandA',.01,.2,.9,2.3)
def at(f,x,y,*a,**k): f(x*100,-y*100*SE,*a,**k)   # world units: x right, y away from the camera
SEED=rnd;at(fire,1.75,.7,1.35);at(cabana,4.6,4.2,'coral',1.35,-18);at(parasol,-1.9,4.6,'yel','white',1.25);at(surf,2.9,4.9,1.2);at(cart,-4.6,4.4,1.2,14);at(castle,3.55,1.6,.95);at(ring,.1,3.4,'coral',1.1);at(crab,.55,1.6,1.3);at(lifeguard,.8,6.4,1.15,-8);at(lamp,3.5,3.0,1.35);at(boat,-3.2,15.5,2.2,-8,'coral');at(boat,8.5,22,2.4,12,'teal');at(rocks,9.0,9.8,1.7);at(rocks,-10.5,10,1.8)
for x,y,h,s in((6.2,2.6,2.6,1.35),(6.9,4.6,2.3,1.3),(5.9,6.6,2.6,1.25),(-6.3,3.4,2.6,1.35),(-7.2,5.4,2.4,1.3),(8.6,3.6,2.8,1.4),(-5.4,6.8,2.2,1.2),(8.2,6.4,2.4,1.3)): at(palm,x,y,h,s)
for x,y in((5.6,1.9),(7.2,2.0),(-5.6,2.6),(5.2,5.9),(-6.6,2.3)): at(bush,x,y,1.4)
def log(x,y,rot,L=1.25,r=.15):
  o=O(x*100,-y*100*SE,1.1,rot);n=12;V=[(e*L/2,r*math.cos(2*math.pi*i/n),r+r*math.sin(2*math.pi*i/n)) for e in(-1,1) for i in range(n)];o.add(V,[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],[P['trunk' if i%3 else 'trunk2'] for i in range(n)]);o.add(V,[tuple(range(n)),tuple(range(n,2*n))],'wood');o.done()
log(.8,.2,-22);log(2.75,.35,22)
for i in range(46): y_=11+rnd.random()**1.7*42;a=rnd.uniform(-1.1,1.1)*y_+.6;w=rnd.uniform(.5,1.7)*(.5+y_/26);o=O(0,0);o.add([(a-w,y_,.0),(a,y_-.05*y_/14,.0),(a+w,y_,.0),(a,y_+.05*y_/14,.0)],[(0,1,2,3)],'foam');o.done()
cd=bpy.data.cameras.new('c');cd.lens=32;co=bpy.data.objects.new('c',cd);co.location=(.6,-6.2,3.3);co.rotation_euler=(Vector((.6,7.5,.75))-co.location).to_track_quat('-Z','Y').to_euler();cd.clip_end=500;S.collection.objects.link(co);S.camera=co
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(0,0,0,1)
g=ID[0];_t=_s[_s.index("S.render.engine='CYCLES'"):_s.index('gi=idc[4,4]')].replace('int(W*SC)*SS','W*SS').replace('int(H*SC)*SS','H*SS');exec(_t)
sky=idc.max(-1)==0;h_,w_=sky.shape;r=np.random.default_rng(4)
def nz(sx,sy,a=1):
  n=cv2.resize(r.standard_normal((int(H/sy)+3,int(W/sx)+3)).astype(np.float32),(w_,h_),interpolation=cv2.INTER_CUBIC);return n*a
hxa=lambda q:F32(hx(q))*255;hor=int(np.argmax(~sky[:,w_//2]));v=np.clip(np.arange(h_,dtype=np.float32)/hor,0,1)[:,None,None]
G=(hxa('#7cc7ea')*(1-v)+hxa('#ffe9cf')*v)*np.ones((h_,w_,1),np.float32)
yy,xx=np.mgrid[0:h_,0:w_].astype(np.float32);ink=np.zeros((h_,w_),np.float32)
for cx,cy,s in((.17,.55,1.1),(.47,.30,1.35),(.80,.62,1.0),(.98,.25,1.1),(.33,.80,.7),(.64,.84,.6)):
  m=np.zeros((h_,w_),np.uint8);X,Y=int(cx*w_),int(cy*hor)
  for i in range(9): q=(i-4)/4;cv2.circle(m,(int(X+q*210*s),int(Y-abs(math.cos(q*1.5))*46*s*(1+.35*math.sin(i*2.3)))),int((78-44*abs(q))*s*(1+.18*math.sin(i*5))),255,-1,cv2.LINE_AA)
  m[Y+int(8*s):]=0;a=(m>0)&sky;low=a&(yy>Y-26*s);G[a]=hxa('#fffdf8');G[low]=hxa('#f6ddd6');e=cv2.dilate(m,np.ones((3,3),np.uint8))-cv2.erode(m,np.ones((3,3),np.uint8));ink=np.maximum(ink,(e>0)*sky*.45)
L=F32([-.62,.42,.80]);L=L/np.linalg.norm(L);nl=(nrm*L).sum(-1);C=np.where(sky[...,None],G,col).astype(np.float32);shd=(~sky)&(sh<8)&(nl>.3);sd=(~sky)&(nl<.3)
C=np.where(sd[...,None],C*F32([.86,.78,.82]),C);C=np.where(shd[...,None],C*F32([.88,.79,.80]),C)
fx,fy=1.75,.7;C+=0
ii=idc.astype(np.int16);dif=lambda a,t:np.maximum(np.pad(np.abs(a[1:]-a[:-1]).max(-1),((0,1),(0,0)))>t,np.pad(np.abs(a[:,1:]-a[:,:-1]).max(-1),((0,0),(0,1)))>t)
oe=dif(ii,3).astype(np.uint8);ne=((dif(nrm,.42)|dif(col.astype(np.int16),14))&~sky).astype(np.uint8);K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n));far=np.clip((yy/h_-.36)/.3,.35,1)
line=np.maximum(cv2.dilate(oe,K(5)).astype(np.float32),cv2.dilate(ne,K(3))*.6)*far;line=np.maximum(line,ink)*np.clip(.86+nz(14,14,.16),.45,1);C=C*(1-line[...,None]*.9)+hxa('#a06a64')*line[...,None]*.9
gl=np.exp(-(((xx/w_-.60)/.16)**2+((yy/h_-.80)/.22)**2))[...,None];C=C+(hxa('#ffca7a')-C)*gl*.30
mx,my=xx,yy;C=cv2.remap(C.astype(np.float32),mx+nz(34,34,1.5),my+nz(34,34,1.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);C=cv2.resize(C,(W,H),interpolation=cv2.INTER_AREA)
C=C*F32([.86,.848,.83])+F32([255,240,224])*.14+cv2.GaussianBlur(r.standard_normal((H,W)).astype(np.float32),(0,0),.8)[...,None]*2.4;Image.fromarray(np.clip(C,0,255).astype(np.uint8)).save(_o,quality=84,method=6)
