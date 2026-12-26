# Draw pile + discard pile for the battle board. python piles.py deck|disc out.png [samples]
import bpy,sys,math,random,numpy as np,cv2,tempfile,os
from mathutils import Vector
KIND,OUT=sys.argv[1],sys.argv[2]; SPP=int(sys.argv[3]) if len(sys.argv)>3 else 64; random.seed(4)
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene
# ---- card back: pearl sheen, double frame, a little fan-shell mark (drawn 2x, then shrunk)
def back(w=1100,h=820):
  yy,xx=np.mgrid[0:h,0:w].astype(np.float32); t=(xx/w*.75+yy/h*.6); top,mid,bot=[np.array(c,np.float32) for c in((226,246,250),(150,216,228),(206,240,246))]
  q=(.5+.5*np.sin(t*7.2+.8*np.sin(yy/h*3)))[...,None]; im=top*q+mid*(1-q); pk=(.5+.5*np.sin(t*11+2))[...,None]**3; im=im*(1-.22*pk)+np.array([244,226,250],np.float32)*.22*pk
  im=im.copy(); W=(255,255,255); T=(74,170,190)
  def rr(x0,y0,x1,y1,r,c,th):
    pts=[]; 
    for cx,cy,a0 in((x1-r,y0+r,-90),(x1-r,y1-r,0),(x0+r,y1-r,90),(x0+r,y0+r,180)):
      pts+=[(cx+r*math.cos(math.radians(a0+a)),cy+r*math.sin(math.radians(a0+a))) for a in range(0,91,6)]
    cv2.polylines(im,[np.int32(np.array(pts)*8)],True,c,th,cv2.LINE_AA,3)
  rr(14,14,w-14,h-14,56,W,30); rr(64,64,w-64,h-64,40,W,7); rr(82,82,w-82,h-82,34,T,3)
  c=(w/2,h*.62); n=9; out=[c]
  for i in range(n*8+1):
    a=math.radians(-158+136*i/(n*8)); r=200*(1+.05*abs(math.sin(math.pi*i/8))); out.append((c[0]+r*math.cos(a)*1.08,c[1]+r*math.sin(a)))
  cv2.fillPoly(im,[np.int32(np.array(out)*8)],W,cv2.LINE_AA,3)
  for i in range(1,n): a=math.radians(-158+136*i/n); cv2.line(im,(int(c[0]*8),int((c[1]-12)*8)),(int((c[0]+190*math.cos(a)*1.08)*8),int((c[1]+190*math.sin(a))*8)),T,5,cv2.LINE_AA,3)
  cv2.ellipse(im,(int(c[0]*8),int((c[1]+4)*8)),(52*8,20*8),0,0,360,W,-1,cv2.LINE_AA,3)
  for x,y,r in((210,190,16),(250,150,8),(w-220,h-190,16),(w-262,h-150,8)): cv2.circle(im,(x,y),r,W,-1,cv2.LINE_AA)
  f=os.path.join(tempfile.mkdtemp(),'back.png'); cv2.imwrite(f,np.clip(im,0,255).astype(np.uint8)[...,::-1]); return f
def mat(n,col=None,img=None,rough=.35,coat=0):
  m=bpy.data.materials.new(n); m.use_nodes=True; N=m.node_tree; b=N.nodes['Principled BSDF']; b.inputs['Roughness'].default_value=rough; b.inputs['Coat Weight'].default_value=coat; b.inputs['Coat Roughness'].default_value=.12
  if img: t=N.nodes.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img); N.links.new(t.outputs[0],b.inputs['Base Color'])
  else: b.inputs['Base Color'].default_value=(*col,1)
  return m
top=mat('top',img=back(),rough=.28,coat=.6); edge=mat('edge',(.86,.92,.94),rough=.6); edge2=mat('edge2',(.10,.42,.50),rough=.5)
W_,H_=1.66,1.24
def card(x,y,z,rot,th=.012,e=edge,tx=0,ty=0):
  r=.09; pts=[]
  for cx,cy,a0 in((W_/2-r,H_/2-r,0),(-W_/2+r,H_/2-r,90),(-W_/2+r,-H_/2+r,180),(W_/2-r,-H_/2+r,270)): pts+=[(cx+r*math.cos(math.radians(a0+a)),cy+r*math.sin(math.radians(a0+a))) for a in range(0,91,10)]
  n=len(pts); V=[(a,b,0) for a,b in pts]+[(a,b,th) for a,b in pts]; F=[tuple(range(n,2*n))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
  me=bpy.data.meshes.new('c'); me.from_pydata(V,[],F); uv=me.uv_layers.new()
  for l in me.loops: v=me.vertices[l.vertex_index].co; uv.data[l.index].uv=(v.x/W_+.5,v.y/H_+.5)
  me.materials.append(top); me.materials.append(e)
  for p in me.polygons[1:]: p.material_index=1
  o=bpy.data.objects.new('c',me); S.collection.objects.link(o); o.location=(x,y,z); o.rotation_euler=(tx,ty,math.radians(rot)); b=o.modifiers.new('b','BEVEL'); b.width=.004; b.segments=2; return o
if KIND=='binder':   # the closed album in the map's bottom bar
  cv_=mat('cv',(.20,.24,.46),rough=.55);wh=mat('wh',(.92,.95,1),rough=.4)
  def bx(x,y,z,w,h,t,m,rot=-8,bev=.03):
    bpy.ops.mesh.primitive_cube_add(size=1);o=bpy.context.object;o.scale=(w,h,t);bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);a=math.radians(rot);o.location=(x*math.cos(a)-y*math.sin(a),x*math.sin(a)+y*math.cos(a),z);o.rotation_euler=(0,0,a);o.data.materials.append(m);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=4;return o
  bx(0,0,.03,1.20,1.62,.06,cv_);bx(.03,0,.13,1.12,1.52,.14,wh,bev=.01);bx(0,0,.24,1.20,1.62,.06,cv_);bx(-.6,0,.13,.10,1.62,.26,cv_,bev=.05)
  bx(.05,0,.273,.92,1.32,.006,wh,bev=.003);bx(.05,0,.277,.86,1.26,.006,top,bev=.003)
elif KIND=='deck':
  n=22
  for i in range(n): card(random.gauss(0,.007),random.gauss(0,.007),i*.0165,-4+random.gauss(0,.45),.015,edge2 if i%6==0 else edge)
else:
  for i,(x,y,r,tx,ty) in enumerate(((-.20,.20,17,.01,.02),(.02,.07,-6,.02,-.01),(-.06,-.05,9,.012,.015))): card(x,y,.02+i*.035,r,.012,edge,tx,ty)
bpy.ops.mesh.primitive_plane_add(size=9); g=bpy.context.object; g.is_shadow_catcher=True
su=bpy.data.lights.new('s','SUN'); su.energy=2.35; su.angle=math.radians(9); su.color=(1,.95,.87); so=bpy.data.objects.new('s',su); so.rotation_euler=Vector((-.62,.60,.66)).to_track_quat('Z','Y').to_euler(); S.collection.objects.link(so)
wd=bpy.data.worlds.new('w'); S.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(.86,.93,1,1); b.inputs[1].default_value=.8
cd=bpy.data.cameras.new('c'); cd.type='ORTHO'; cd.ortho_scale=2.8; co=bpy.data.objects.new('c',cd); d=Vector((0,-.34,1)); co.location=d*8+Vector((0.04,-.02,.1)); co.rotation_euler=d.to_track_quat('Z','Y').to_euler(); S.collection.objects.link(co); S.camera=co
S.render.engine='CYCLES'; S.cycles.samples=SPP; S.cycles.use_denoising=True; S.render.film_transparent=True; S.render.resolution_x=616; S.render.resolution_y=512
S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; S.render.image_settings.color_mode='RGBA'; S.render.filepath=OUT; bpy.ops.render.render(write_still=True)
