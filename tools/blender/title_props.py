# Used by beach.py when SCENE=title: an open ring binder (the album pages sit on it), loose cards tucked under it, sunglasses.
def pm_(name,c,rough=.5,coat=0,bump=0,scale=60,alpha=1,spec=.5):
  m=bpy.data.materials.new(name);m.use_nodes=True;b=m.node_tree.nodes['Principled BSDF'];b.inputs['Base Color'].default_value=(*hx(c),1);b.inputs['Roughness'].default_value=rough;b.inputs['Coat Weight'].default_value=coat;b.inputs['Specular IOR Level'].default_value=spec;b.inputs['Alpha'].default_value=alpha
  if bump:
    N=m.node_tree;t=N.nodes.new('ShaderNodeTexNoise');t.inputs['Scale'].default_value=scale;t.inputs['Detail'].default_value=5;q=N.nodes.new('ShaderNodeBump');q.inputs['Strength'].default_value=bump;q.inputs['Distance'].default_value=.02;c_=N.nodes.new('ShaderNodeTexCoord');N.links.new(c_.outputs['Object'],t.inputs['Vector']);N.links.new(t.outputs[0],q.inputs['Height']);N.links.new(q.outputs[0],b.inputs['Normal'])
  return m
ROT=math.radians(1.5);CX,CY=394,418
def slab(x,y,w,h,z0,z1,mat,r=.12,bev=.02,rot=ROT,about=True):
  w/=100;h/=100;pts=[]
  for sx,sy,a0 in((1,1,0),(-1,1,90),(-1,-1,180),(1,-1,270)):
    for a in range(0,91,10): q=math.radians(a0+a);pts.append((sx*(w/2-r)+r*math.cos(q),sy*(h/2-r)+r*math.sin(q)))
  n=len(pts);V=[(a,b,0) for a,b in pts]+[(a,b,z1-z0) for a,b in pts];F=[tuple(range(n,2*n)),tuple(range(n))[::-1]]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
  me=bpy.data.meshes.new('s');me.from_pydata(V,[],F);me.materials.append(mat);o=bpy.data.objects.new('s',me);S.collection.objects.link(o)
  if about: dx,dy=(x-CX)/100,-(y-CY)/100;bx,by=P(CX,CY);o.location=(bx+dx*math.cos(ROT)-dy*math.sin(ROT),by+dx*math.sin(ROT)+dy*math.cos(ROT),z0)
  else: bx,by=P(x,y);o.location=(bx,by,z0)
  o.rotation_euler=(0,0,rot);b=o.modifiers.new('b','BEVEL');b.width=bev;b.segments=3;b.limit_method='ANGLE';me.polygons.foreach_set('use_smooth',[False]*len(me.polygons));return o
base=float(np.percentile(Z,99.2))+.05
cov=pm_('cover','#7d87b4',.62,.0,.5,220);cov2=pm_('cover2','#98a2cb',.6,0,.4,220);pg=pm_('page','#eef0f8',.32,.5);poc=pm_('pocket','#dfe4f3',.22,.8);rim=pm_('rim','#ffffff',.25,.6);met=pm_('metal','#e8ecf2',.18);met.node_tree.nodes['Principled BSDF'].inputs['Metallic'].default_value=1
pearl=pm_('pearl','#bfe9f1',.25,.7);line_=pm_('l','#7cc9d8',.3,.5);white_=pm_('w','#ffffff',.4,.3)
for x,y,rt,e in((716,196,-16,-.05),(742,300,8,-.028),(70,690,12,-.05)):
  slab(x,y,196,286,base+e,base+e+.012,white_,.1,.004,math.radians(rt),False);slab(x,y,176,266,base+e+.0125,base+e+.0145,line_,.09,.001,math.radians(rt),False);slab(x,y,168,258,base+e+.0148,base+e+.0168,pearl,.08,.001,math.radians(rt),False)
slab(394,418,764,584,base+.02,base+.10,cov,.20,.03);slab(394,418,736,556,base+.10,base+.115,cov2,.17,.01)
for a in range(-355,356,14):                         # stitching
  for yy in(136,700): slab(CX+a,yy,8,2.6,base+.10,base+.122,white_,.012,.002)
for b_ in range(-268,269,14):
  for xx in(22,766): slab(xx,CY+b_,2.6,8,base+.10,base+.122,white_,.012,.002)
slab(394,418,46,560,base+.10,base+.15,cov,.05,.02)
for px in(24+16+168,24+740-16-168):
  for i in range(3): slab(px+(-2 if px<394 else 2)*(3-i),397+(3-i)*1.6,336,486,base+.12+i*.02,base+.135+i*.02,pg,.09,.006)
  top_=base+.175;x0=px-168+14;y0=154+14;cw,ch=147,222
  for i in range(2):
    for j in range(2):
      cx,cy_=x0+cw/2+i*(cw+14),y0+ch/2+j*(ch+14);slab(cx,cy_,cw,ch,top_,top_+.012,rim,.09,.004);slab(cx,cy_,cw-7,ch-7,top_+.012,top_+.015,poc,.07,.001)
for i in range(6):
  yy=178+i*(608-178)/5
  for q in(-1,1): bpy.ops.mesh.primitive_torus_add(major_radius=.17,minor_radius=.026,major_segments=40,minor_segments=12);o=bpy.context.object;o.data.materials.append(met);o.data.polygons.foreach_set('use_smooth',[True]*len(o.data.polygons));dx,dy=(q*4)/100,-(yy-CY)/100;bx,by=P(CX,CY);o.location=(bx+dx*math.cos(ROT)-dy*math.sin(ROT),by+dx*math.sin(ROT)+dy*math.cos(ROT)+q*.03,base+.17);o.rotation_euler=(math.radians(90),0,ROT+math.radians(4*q))
