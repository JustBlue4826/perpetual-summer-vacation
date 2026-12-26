# Card art for "Wrath of Hell": an armband modelled in Blender over a painted swirl with bolts. Original design, no emblem.
# pip install bpy numpy opencv-python-headless pillow ; python tools/blender/armband_card.py OUT.webp
import bpy,sys,math,random,numpy as np,cv2,os
from mathutils import Vector,noise
from PIL import Image
OUT=sys.argv[-1];ROOT=os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))));W,H=392*2,582*2;TMP='/tmp/armband.png'
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
def mat(n,c,r=.6,m=0,e=None,es=0):
  M=bpy.data.materials.new(n);M.use_nodes=True;b=M.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*c,1);b.inputs['Roughness'].default_value=r;b.inputs['Metallic'].default_value=m
  if e:b.inputs['Emission Color'].default_value=(*e,1);b.inputs['Emission Strength'].default_value=es
  return M
cloth=mat('cloth',(.022,.016,.036),.62);trim=mat('trim',(.30,.09,.72),.4,0,(.38,.10,1),1.5);lin=mat('lining',(.17,.055,.36),.7);met=mat('pin',(.86,.84,.94),.22,1)
b=cloth.node_tree.nodes['Principled BSDF'];b.inputs['Sheen Weight'].default_value=.55;b.inputs['Sheen Tint'].default_value=(.62,.45,1,1)
# band: a soft ring, a little flattened, with folds near the back and the lower rim
def band(r,z0,z1,t,m,N=220,Z=26,name='band',wr=1):
  v,f=[],[]
  for side in(0,1):
    for j in range(Z+1):
      q=j/Z;z=z0+(z1-z0)*q
      for i in range(N):
        a=2*math.pi*i/N;fold=wr*(.030*math.sin(a*5+q*2.2)*(.35+.65*abs(q-.5)*2)+.026*noise.noise(Vector((math.cos(a)*2.4,math.sin(a)*2.4,q*2.6))))
        R=r+fold+.045*math.cos(math.pi*(q-.5))-(t if side else 0);v.append((R*1.06*math.cos(a),R*.94*math.sin(a),z+wr*.03*math.sin(a*2+.8)))
  n=(Z+1)*N
  for side in(0,1):
    for j in range(Z):
      for i in range(N):
        A=side*n+j*N+i;B=side*n+j*N+(i+1)%N;f.append((A,B,B+N,A+N) if not side else (A,A+N,B+N,B))
  for i in range(N):
    k=(i+1)%N;f.append((i,n+i,n+k,k));f.append((Z*N+i,Z*N+k,n+Z*N+k,n+Z*N+i))
  me=bpy.data.meshes.new(name);me.from_pydata(v,[],f);o=bpy.data.objects.new(name,me);S.collection.objects.link(o);me.materials.append(m);me.materials.append(lin)
  for p in me.polygons:
    p.use_smooth=True
    if Z*N<=p.index<2*Z*N:p.material_index=1
  return o
O=[band(1,-.46,.46,.05,cloth),band(1.022,.33,.385,.03,trim,Z=4,name='t1'),band(1.022,-.385,-.33,.03,trim,Z=4,name='t2')]
# a glowing crack across the front
pts=[(-2.30,.30),(-2.12,.10),(-2.04,.19),(-1.82,-.07),(-1.70,.05),(-1.45,-.20),(-1.36,-.10),(-1.14,-.31)]   # one jagged diagonal, not a zigzag
cu=bpy.data.curves.new('crack','CURVE');cu.dimensions='3D';cu.bevel_depth=.03;sp=cu.splines.new('POLY');sp.points.add(len(pts)-1)
for i,(t,z) in enumerate(pts):
  R=1.075;sp.points[i].co=(R*1.06*math.cos(t),R*.94*math.sin(t),z,1);sp.points[i].radius=.35+1.0*math.sin(math.pi*i/(len(pts)-1))
o=bpy.data.objects.new('crack',cu);S.collection.objects.link(o);cu.materials.append(mat('crack',(.8,.6,1),.3,0,(.66,.36,1),5));O.append(o)
# safety pin
def tube(P,r,m):
  c=bpy.data.curves.new('pin','CURVE');c.dimensions='3D';c.bevel_depth=r;s=c.splines.new('NURBS');s.points.add(len(P)-1);s.use_endpoint_u=True;s.order_u=3
  for i,p in enumerate(P):s.points[i].co=(*p,1)
  q=bpy.data.objects.new('pin',c);S.collection.objects.link(q);c.materials.append(m);O.append(q)
def on(t,z,r=1.10):return(r*1.06*math.cos(t),r*.94*math.sin(t),z)
tube([on(-.93,.19),on(-.88,.27),on(-.80,.25),on(-.78,.05),on(-.76,-.18),on(-.80,-.24),on(-.86,-.20),on(-.87,.0),on(-.90,.19)],.017,met)
E=bpy.data.objects.new('rig',None);S.collection.objects.link(E)
for o in O:o.parent=E
E.rotation_euler=(math.radians(24),math.radians(-17),math.radians(6))
cam=bpy.data.cameras.new('c');cam.type='ORTHO';cam.ortho_scale=3.1;c=bpy.data.objects.new('c',cam);S.collection.objects.link(c);c.location=(0,-8,1.1);c.rotation_euler=(math.radians(82),0,0);S.camera=c
def light(loc,e,size,col):
  l=bpy.data.lights.new('l','AREA');l.energy=e;l.size=size;l.color=col;q=bpy.data.objects.new('l',l);S.collection.objects.link(q);q.location=loc;q.rotation_euler=(Vector((0,0,0))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
light((-3.4,-4.2,4.6),620,2.4,(1,.96,1));light((4,-2,1.2),360,1.4,(.62,.36,1));light((-1,4,3),500,2,(.70,.5,1));light((0,-4,-3),90,3,(.6,.5,1))
S.world=bpy.data.worlds.new('w');S.world.use_nodes=True;S.world.node_tree.nodes['Background'].inputs[0].default_value=(.30,.24,.42,1);S.world.node_tree.nodes['Background'].inputs[1].default_value=.55
S.render.engine='CYCLES';S.cycles.device='CPU';S.cycles.samples=96;S.cycles.use_denoising=True;S.render.film_transparent=True;S.render.resolution_x=S.render.resolution_y=900;S.view_settings.view_transform='Standard';S.render.filepath=TMP;bpy.ops.render.render(write_still=True)
# ---- the card: mint backdrop, badge with the swirl, bolts, the band as a sticker
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);hx=lambda h:np.array([int(h[i:i+2],16) for i in(1,3,5)],np.float32)
mix=lambda a,b,t:a*(1-t[...,None])+b*t[...,None];ss=lambda a,b,x:np.clip((x-a)/(b-a),0,1)**2*(3-2*np.clip((x-a)/(b-a),0,1))
C=mix(np.broadcast_to(hx('#a9f0e2'),(H,W,3)),hx('#c4f5c4'),ss(0,H*.66,yy));rs=np.random.RandomState(8)
for _ in range(34):
  x,y,r=rs.randint(0,W),rs.randint(0,int(H*.66)),rs.randint(10,24);C=mix(C,hx('#ffffff'),(np.hypot(xx-x,yy-y)<r)*.20)
C=mix(C,hx('#fffbe9'),ss(-3,3,yy-(H*.70+26*np.sin(xx/W*5.2+.6))))
cx,cy,R=W*.5,H*.555,W*.392;d=np.hypot(xx-cx,yy-cy)/R;a=np.arctan2(yy-cy,xx-cx)
def nz(s,seed):
  r=np.random.RandomState(seed).rand(s,s).astype(np.float32);return cv2.resize(r,(W,W),interpolation=cv2.INTER_CUBIC)
n=np.zeros((H,W),np.float32);A=a+2.1*np.log(d+.12)
u=((np.cos(A)*.5+.5)*(W-1)*.5+(W*.25)+np.log(d+.1)*60).astype(np.float32)%W;v=((np.sin(A)*.5+.5)*(W-1)*.5+(W*.25)).astype(np.float32)%W
n=cv2.remap(nz(9,1)*.6+nz(22,2)*.4,u,v,cv2.INTER_LINEAR);arm=.5+.5*np.sin(A*3+n*3.4)
B=mix(np.broadcast_to(hx('#c9b3f2'),(H,W,3)),hx('#7a45d6'),ss(.15,.95,arm)*.85);B=mix(B,hx('#24103f'),ss(.45,1,arm*(.55+n*.7))*.92);B=mix(B,hx('#e9dcff'),ss(.9,1,arm)*ss(.35,.6,n)*.5);B=mix(B,hx('#efe6ff'),ss(.42,0,d)*.75)
B=mix(B,hx('#d9c8fa'),ss(.86,1.0,d)*.55);C=mix(C,B,ss(1.006,.994,d));C=mix(C,hx('#8d6fc0'),(np.abs(d-1)<.007)*.6)
im=C.astype(np.uint8).copy();rn=random.Random(11)
def bolt(x,y,g,ln,w,dep=0,out=None):
  P=[(x,y)];k=max(4,int(ln/34))
  for i in range(1,k+1):
    q=g+rn.uniform(-.7,.7);s=ln/k*rn.uniform(.7,1.3);x+=math.cos(q)*s;y+=math.sin(q)*s;P.append((x,y))
  out.append((P,w))
  if dep<1:
    for _ in range(2):
      i=rn.randint(1,len(P)-2);bolt(*P[i],g+rn.choice((-1,1))*rn.uniform(.5,1),ln*rn.uniform(.25,.4),w*.5,dep+1,out)
  return out
def poly(P,w,s):
  l,r=[],[];k=len(P)
  for i in range(k):
    p,q=P[max(0,i-1)],P[min(k-1,i+1)];nx,ny=-(q[1]-p[1]),q[0]-p[0];m=math.hypot(nx,ny) or 1;t=(w*(1-i/(k-1))**.8+.5)*s;l.append((P[i][0]+nx/m*t,P[i][1]+ny/m*t));r.append((P[i][0]-nx/m*t,P[i][1]-ny/m*t))
  return np.array([(int(a*16),int(b*16)) for a,b in l+r[::-1]],np.int32)
BL=[]
for g in(-2.55,-1.95,-1.15,-.52,.35,2.75,1.0,2.1):bolt(cx+math.cos(g)*R*.35,cy+math.sin(g)*R*.35,g,R*rn.uniform(.55,.78),rn.uniform(9,14),0,BL)
g=np.zeros((H,W),np.uint8)
for P,w in BL:cv2.fillPoly(g,[poly(P,w,2.6)],255,cv2.LINE_AA,4)
g=cv2.GaussianBlur(g,(0,0),11).astype(np.float32)/255;im=mix(im.astype(np.float32),hx('#8d3dff'),np.clip(g*.85,0,1)).astype(np.uint8)
for s,c in((1.75,(216,184,255)),(1.05,(17,5,36))):
  for P,w in BL:cv2.fillPoly(im,[poly(P,w,s)],c,cv2.LINE_AA,4)
T=Image.open(TMP).convert('RGBA');z=int(R*2.06);T=T.resize((z,z),Image.LANCZOS);t=np.zeros((H,W,4),np.float32);x0,y0=int(cx-z/2),int(cy-z/2+6);q=np.asarray(T,np.float32);X0=max(0,x0);X1=min(W,x0+z);t[y0:y0+z,X0:X1]=q[:,X0-x0:X1-x0]
al=t[...,3]/255;k=cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(17,17));st=cv2.GaussianBlur(cv2.dilate(al,k),(0,0),1.2)
f=im.astype(np.float32);f=mix(f,hx('#2a1450'),cv2.GaussianBlur(np.roll(st,(12,5),(0,1)),(0,0),9)*.42);f=mix(f,hx('#ffffff'),st);f=mix(f,t[...,:3],al)
f=cv2.resize(np.clip(f,0,255).astype(np.uint8),(W//2,H//2),interpolation=cv2.INTER_AREA)
# same outline as every other card (only its shape is used)
m=Image.open(f'{ROOT}/assets/cards/c__standoff.webp').convert('RGBA').split()[3]
A=np.asarray(m).astype(np.float32)/255;er=cv2.erode(A,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)));f=mix(f.astype(np.float32),hx('#a9cfe0'),np.clip(A-er,0,1)*.9).astype(np.uint8)
I=Image.fromarray(f);I.putalpha(m);I.save(OUT,quality=90,method=6);print('saved',OUT,I.size)
