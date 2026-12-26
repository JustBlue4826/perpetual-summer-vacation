# Renders the battle board's beach (assets/bg/board_sand.png) with Blender.
# pip install bpy numpy ; python beach.py out.png [scale=1.5] [samples=64]
# 1 unit = 100 stage px. The picture covers 1680x960 stage px, centred on the 1280x720 stage.
import bpy,sys,os,math,numpy as np
from mathutils import Matrix,Vector,Euler
OUT=sys.argv[1]; SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.5; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 64
ROLL=float(sys.argv[4]) if len(sys.argv)>4 else 180; CROP=len(sys.argv)>5
W,H=1680,960; rng=np.random.default_rng(5)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
P=lambda x,y:((x-640)/100,(360-y)/100)
lin=lambda c:[(v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4) for v in c]
hx=lambda h:np.array(lin([int(h[i:i+2],16)/255 for i in(1,3,5)]))
def noise(ny,nx,fx,fy,p=2.0,rot=0):
  f=np.fft.rfft2(rng.standard_normal((ny,nx))); ky=np.fft.fftfreq(ny)[:,None]*ny; kx=np.fft.rfftfreq(nx)[None]*nx
  a=math.radians(rot); u=kx*math.cos(a)+ky*math.sin(a); v=-kx*math.sin(a)+ky*math.cos(a)
  q=np.sqrt((u/fx)**2+(v/fy)**2); n=np.fft.irfft2(f*np.exp(-.5*q**p),(ny,nx)); n-=n.mean(); return n/n.std()
def mesh(name,V,F,C,mat,smooth=True):
  me=bpy.data.meshes.new(name); me.from_pydata(V.reshape(-1,3).tolist(),[],F.tolist()); 
  at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); c=np.ones((len(me.vertices),4),np.float32); c[:,:3]=C.reshape(-1,3); at.data.foreach_set('color',c.ravel())
  me.polygons.foreach_set('use_smooth',[smooth]*len(me.polygons)); me.update(); o=bpy.data.objects.new(name,me); S.collection.objects.link(o); me.materials.append(mat); return o
def quads(n,m,wrap=False):
  i,j=np.meshgrid(np.arange(n-1),np.arange(m if wrap else m-1),indexing='ij'); k=(j+1)%m
  return np.stack([i*m+j,(i+1)*m+j,(i+1)*m+k,i*m+k],-1).reshape(-1,4)
def material(name,rough=.4,sss=0,spec=.4,bump=0,bscale=30,kind='noise'):
  m=bpy.data.materials.new(name); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']
  a=N.nodes.new('ShaderNodeVertexColor'); a.layer_name='Col'; N.links.new(a.outputs[0],b.inputs['Base Color'])
  b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec
  if sss: b.inputs['Subsurface Weight'].default_value=sss; b.inputs['Subsurface Radius'].default_value=(.12,.06,.04); b.inputs['Subsurface Scale'].default_value=.6
  if bump:
    tc=N.nodes.new('ShaderNodeTexCoord'); t=N.nodes.new('ShaderNodeTexVoronoi' if kind=='vor' else 'ShaderNodeTexNoise'); t.inputs['Scale'].default_value=bscale; N.links.new(tc.outputs['Object'],t.inputs['Vector'])
    if kind!='vor': t.inputs['Detail'].default_value=6
    bp=N.nodes.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=bump; bp.inputs['Distance'].default_value=.02; bp.invert=(kind=='vor')
    N.links.new(t.outputs[0],bp.inputs['Height']); N.links.new(bp.outputs[0],b.inputs['Normal'])
  return m
# ---- props: x, y, size in stage px
PROPS=dict(whelk=(226,178,58),clam1=(1134,212,36),scal=(1086,334,46),red=(224,460,46),white=(1066,548,66),clam2=(164,676,30))
TITLE=os.environ.get('SCENE')=='title'   # the title screen's version: calmer sand, a card binder and different props
if TITLE: PROPS=dict(whelk=(832,40,40),clam1=(1240,300,28),scal=(808,560,38),red=(800,662,40),white=(1262,664,54),clam2=(560,58,24))
PEB=[(700,60,6),(1230,90,8),(820,300,7),(1252,470,6),(-60,300,9),(-120,600,10),(1380,300,10),(1420,560,8),(770,120,5)] if TITLE else [(256,268,10),(270,276,5),(1212,150,9),(98,452,11),(1012,282,7),(316,640,6),(1180,440,5),(20,250,9),(-60,560,10),(1330,250,9),(60,60,6),(560,40,5),(860,24,6)]
# ---- sand
nx,ny=1500,858; X,Y=np.meshgrid(np.linspace(-8.4,8.4,nx),np.linspace(-4.8,4.8,ny))
warp=noise(ny,nx,3,4)*.35; big=noise(ny,nx,2.2,5,rot=8); mid=noise(ny,nx,5,15,rot=8); lump=noise(ny,nx,46,60)
ph=(Y+.16*X+warp)*5.2+.35*mid; rip=(np.sin(ph)*.5+.5)**1.6; mask=np.clip(.5+.5*noise(ny,nx,3,4),0,1)
Z=(.55 if TITLE else 1)*(.052*big+.0085*mid+.015*rip*mask)+.0028*lump
for k,(x,y,r) in list(PROPS.items())+[('p%d'%i,p) for i,p in enumerate(PEB)]:
  cx,cy=P(x,y); R=r/100; d=np.hypot(X-cx,Y-cy)/R; base=Z[(d<1)].mean()
  w=np.exp(-(d/1.05)**4); Z=Z*(1-w)+(base-.03*min(1,R*2))*w; Z+=.05*min(.6,R)*np.exp(-((d-1.25)/.28)**2)*(1+.35*lump*.6)
a,b_,c_,d_=hx('#f3e3cf'),hx('#fdf4e8'),hx('#e6cdb2'),hx('#efd8c9')
t=np.clip(.5+.32*big+.22*mid,0,1)[...,None]; u=np.clip(.5+.4*noise(ny,nx,3,5),0,1)[...,None]
C=(c_*(1-t)+a*t); C=C*(1-.45*u)+d_*.45*u; C=C*(1-.55*(rip*mask)[...,None])+b_*.55*(rip*mask)[...,None]
wet=np.clip((Y+.22*np.sin(X*.7+1)+.12*warp-3.1)/.5,0,1)[...,None]; C=C*(1-wet*.24)*np.array([1,1-0.02,1-.03])**wet
gr=rng.random((ny,nx)); C=np.where((gr>.9978)[...,None],hx('#fffaf0'),C); C=np.where((gr<.0013)[...,None],hx('#a5795a'),C)
sm=material('sand',.92,0,.15,.55,190); sand=mesh('sand',np.stack([X,Y,Z],-1),quads(ny,nx),C,sm)
def zat(x,y): cx,cy=P(x,y); return float(Z[int((cy+4.8)/9.6*(ny-1)),int((cx+8.4)/16.8*(nx-1))])
def place(o,k,rot=(0,0,0),dz=0): x,y,r=PROPS[k]; cx,cy=P(x,y); o.location=(cx,cy,zat(x,y)+dz); o.rotation_euler=rot
shell=material('shell',.32,.25,.5,.12,14)
# ---- turban shell: one tube wound on a growing spiral
def whelk(R):
  T,M=620,72; th=np.linspace(0,2*math.pi*6.2,T); k=.082; s=np.exp(k*(th-th[-1])); f=np.linspace(0,2*math.pi,M,endpoint=False)
  rr=.47*s; cr=.36*s; zc=-1.75*s; TT,FF=np.meshgrid(th,f,indexing='ij')
  sh=1+.05*np.exp(-((FF-1.15)/.35)**2)+.014*np.sin(FF*11)+.012*np.sin(TT*22)*np.clip(np.sin(FF),0,1)
  rad=cr[:,None]+rr[:,None]*np.cos(FF)*sh; V=np.stack([rad*np.cos(TT),rad*np.sin(TT),zc[:,None]+rr[:,None]*1.08*np.sin(FF)*sh],-1)
  V[...,2]+=1.05; V*=R
  band=.5+.5*np.sin(FF*5+.6*np.sin(TT*3)); g=np.clip(1-s,0,1)[:,None]
  c=hx('#f1e9df')*(1-.3*band[...,None])+hx('#e9cdb4')*.3*band[...,None]; fl=(np.sin(TT*9+2*np.sin(FF*3))>.55)&(np.sin(FF)>-.1); c=np.where(fl[...,None],c*.78+hx('#d59f7e')*.22,c)
  c=c*(1-.35*g[...,None])+hx('#f3d3c4')*.35*g[...,None]
  o=mesh('whelk',V,quads(T,M,True),c,shell)
  # inside of the mouth
  n=14; q=np.linspace(1,.0,n)[:,None]; e=V[-1]; cen=e.mean(0); inn=cen+(e[None]-cen)*(q[...,None])+0; tang=V[-1].mean(0)-V[-12].mean(0); inn=inn-tang*((1-q[...,None])*2.2)
  cc=hx('#f2c9b2')*q[...,None]+hx('#8c5642')*(1-q[...,None]); cc=np.broadcast_to(cc,inn.shape); m=mesh('mouth',inn,quads(n,M,True),cc.copy(),shell); m.parent=o; return o
w=whelk(.62); q=Vector((-.62,.66,.42)).to_track_quat('Z','Y')@Euler((0,0,math.radians(ROLL))).to_quaternion(); place(w,'whelk',q.to_euler(),.30)
# ---- ribbed fan shells
def fan(R,ribs,c0,c1,c2,dome=.34,spread=74):
  n,m=70,360; r=np.linspace(0.02,1,n); a=np.radians(np.linspace(-spread,spread,m)); r_,a_=np.meshgrid(r,a,indexing='ij')
  q=a_/a[-1]; wv=np.cos(q*math.pi*ribs); edge=1+.045*wv-.10*np.abs(q)**3; L=r_*edge
  x=np.sin(a_*(1-.10*r_))*L; y=np.cos(a_)*L; z=dome*np.sin(np.clip(r_,0,1)**.8*math.pi*.93)*(1-.55*q**2)+.030*wv*r_**.7*(1-.5*np.abs(q)**4)+.006*np.sin(r_*46)*r_
  t=r_[...,None]; bands=(.5+.5*np.sin(r_*17+.5*np.cos(q*5)))[...,None]; c=c0*(1-t)+c1*t; c=c*(1-.38*bands)+c2*.38*bands; c=c*(.80+.20*(wv*.5+.5))[...,None]
  o=mesh('fan',np.stack([x,y-.45,z],-1)*R*1.25,quads(n,m)[:,::-1],c,shell)
  for sx in(-1,1):
    uu,vv=np.meshgrid(np.linspace(0,1,10),np.linspace(0,1,10),indexing='ij'); ex=sx*(.02+.30*uu); ey=-.02+.20*vv*(1-.35*uu)+.0*uu; ez=.10*(1-uu*.7)+.012*np.sin(vv*20)
    f=quads(10,10); e=mesh('ear',np.stack([ex,ey-.45,ez],-1)*R*1.25,f if sx<0 else f[:,::-1],np.broadcast_to(c0*.92,(10,10,3)).copy(),shell); e.parent=o
  return o
place(fan(.36,13,hx('#e9ddd3'),hx('#fbf7f1'),hx('#d2c4bb')),'clam1',(.12,-.1,math.radians(24)))
place(fan(.49,15,hx('#f3c3a0'),hx('#d5764c'),hx('#a94c30'),.36),'scal',(.10,.05,math.radians(14)))
place(fan(.31,11,hx('#f0e2cf'),hx('#fdf6e9'),hx('#dcc3a4')),'clam2',(.1,.1,math.radians(38)))
# ---- starfish: height field around five bent arms
def star(R,w0,w1,h,rot,col,edge,tip,bump,bend):
  N=420; g=np.linspace(-1.12,1.12,N); x,y=np.meshgrid(g,g); hh=np.zeros((N,N)); al=np.zeros((N,N))
  for i in range(5):
    a=math.radians(rot+72*i+rng.uniform(-6,6)); L=rng.uniform(.93,1.05); bd=rng.uniform(-bend,bend); n=26
    for j in range(n):
      t=j/(n-1); ang=a+bd*t*t; px,py=L*t*math.cos(ang),L*t*math.sin(ang); ww=w0*(1-t)**.8+w1; d2=((x-px)**2+(y-py)**2)/ww**2; q=np.sqrt(np.clip(1-d2,0,1))*(ww*.62+.05); q=np.where(d2<1,q,0)
      al=np.where(q>hh,t,al); hh=np.maximum(hh,q)
      if j%2==0 and j<n-2:
        for off in(-.52,0,.52):
          bx,by=px-math.sin(ang)*ww*off,py+math.cos(ang)*ww*off; rb=(.030 if off==0 else .020)*(1-.5*t)*bump; b2=((x-bx)**2+(y-by)**2)/rb**2; hh+=np.where((b2<1)&(hh>0),np.sqrt(np.clip(1-b2,0,1))*rb*.8,0)
  k=hh>.004; zz=hh*h; f=quads(N,N); kv=k.ravel(); f=f[kv[f].all(1)]; H_=np.clip(hh/(w0*.7),0,1)[...,None]; A=al[...,None]
  c=edge*(1-H_**.6)+col*H_**.6; c=c*(1-.3*A)+tip*.3*A; return mesh('star',np.stack([x,y,zz],-1)*R,f,c,material('st%d'%int(R*100),.55,.18,.3,.5,34,'vor'))
place(star(.52,.30,.055,.85,97,hx('#e8603c'),hx('#a93220'),hx('#f79a70'),1.15,.22),'red')
place(star(.74,.125,.030,1.0,63,hx('#f7f2ea'),hx('#bcab9b'),hx('#fffdf8'),.9,.35),'white')
pm=material('peb',.6,0,.35,.25,8)
for i,(x,y,r) in enumerate(PEB):
  bpy.ops.mesh.primitive_uv_sphere_add(segments=40,ring_count=22,radius=1); o=bpy.context.object; me=o.data; col=[hx('#cfc3b4'),hx('#a99c8f'),hx('#e6dccb'),hx('#b98f76')][i%4]
  at=me.color_attributes.new('Col','FLOAT_COLOR','POINT'); at.data.foreach_set('color',np.tile(np.append(col,1),len(me.vertices)).astype(np.float32)); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.materials.append(pm)
  R=r/100; cx,cy=P(x,y); o.scale=(R,R*rng.uniform(.6,.85),R*.5); o.rotation_euler=(0,0,rng.uniform(0,3)); o.location=(cx,cy,zat(x,y)+R*.12)
if TITLE: exec(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'title_props.py')).read())
# ---- light + camera
su=bpy.data.lights.new('sun','SUN'); su.energy=2.75; su.angle=math.radians(7); su.color=(1,.94,.84); so=bpy.data.objects.new('sun',su); so.rotation_euler=Vector((-.62,.60,.66)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; bg=wd.node_tree.nodes['Background']; bg.inputs[0].default_value=(.80,.88,1,1); bg.inputs[1].default_value=.80
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=16.8; co=bpy.data.objects.new('c',cd); co.location=(0,0,10); S.collection.objects.link(co); S.camera=co
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.cycles.max_bounces=5; S.render.resolution_x=int(W*SC); S.render.resolution_y=int(H*SC)
S.view_settings.view_transform='Standard'
if CROP: S.render.use_border=S.render.use_crop_to_border=True; S.render.border_min_x,S.render.border_max_x,S.render.border_min_y,S.render.border_max_y=.18,.32,.62,.84
S.render.image_settings.file_format='PNG'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
