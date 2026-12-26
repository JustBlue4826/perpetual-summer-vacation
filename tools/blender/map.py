# Exploration map: original beach-resort models rendered in Blender, then inked like a hand-drawn map.
# pip install bpy numpy opencv-python-headless pillow ; python map.py OUTDIR [scale=1.25]   -> map1_0.webp .. map3_3.webp (each round is cut into 4 pieces side by side)
# Coordinates are strip px (x -700..4230, y -200..920). Stage columns are at x=170+450i, lanes at y=215/362/509: keep big props in between.
import bpy,sys,math,random,numpy as np,cv2,os
from PIL import Image
OUT=sys.argv[1];SC=float(sys.argv[2]) if len(sys.argv)>2 else 1.25;SS=2;TMP='/tmp/map_pass'
X0,Y0,W,H=-700,-200,4930,1120;rnd=random.Random(21);F32=lambda a:np.array(a,np.float32);EL=math.radians(48);SE,CE=math.sin(EL),math.cos(EL)
bpy.ops.wm.read_factory_settings(use_empty=True);S=bpy.context.scene
lin=lambda v:v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4
hx=lambda h:tuple(int(h[i:i+2],16)/255 for i in(1,3,5))
P=dict(leaf='#7dbb86',leaf2='#5fa274',leaf3='#9fd09b',trunk='#dcae8c',trunk2='#c79473',wood='#eabf95',wood2='#d9a377',white='#fffaf2',cream='#fbeeda',coral='#f2917f',red='#e8756a',yel='#f8cf6d',teal='#6cc3c1',blue='#8ccbe0',pink='#f6b9b4',sand='#f0cfa6',sand2='#e2b98c',rock='#e6d5cb',rock2='#d0bcb2',dark='#8a6f6c',glass='#bfe6ea',lil='#cdb9e2',orange='#f5ab6c',flame='#ff8a5c')
ID=[0]
class O:
  def __init__(s,x,y,sc=1,rot=0): s.V=[];s.F=[];s.C=[];s.o=((x)/100,-(y)/100/SE);s.sc=sc;s.r=math.radians(rot)
  def add(s,V,F,c):
    n=len(s.V);s.V+=V;s.F+=[tuple(i+n for i in f) for f in F];s.C+=[P.get(c,c)]*len(F) if isinstance(c,str) else list(c);return s
  def box(s,x,y,z,w,d,h,c,top=None,rz=0,tz=1):
    a=math.radians(rz);V=[]
    for zz,k in((z,1),(z+h,tz)):
      for px,py in((-w/2,-d/2),(w/2,-d/2),(w/2,d/2),(-w/2,d/2)): px*=k;py*=k;V.append((x+px*math.cos(a)-py*math.sin(a),y+px*math.sin(a)+py*math.cos(a),zz))
    F=[(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)];return s.add(V,F,[P.get(c,c)]*4+[P.get(top or c,top or c)])
  def cyl(s,x,y,z,r,h,c,top=None,r2=None,n=14,cols=None,dx=0,dy=0):
    r2=r if r2 is None else r2;V=[(x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z) for i in range(n)]+[(x+dx+r2*math.cos(2*math.pi*i/n),y+dy+r2*math.sin(2*math.pi*i/n),z+h) for i in range(n)]
    F=[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]+[tuple(range(n,2*n))];cc=[P.get(cols[i%len(cols)],0) if cols else P.get(c,c) for i in range(n)]+[P.get(top or c,top or c)];return s.add(V,F,cc)
  def ball(s,x,y,z,r,c,sz=1,n=12,m=7,cols=None,half=False):
    V=[];F=[];cc=[]
    for j in range(m+1):
      a=math.pi/2*(1-j/m) if half else math.pi*(.5-j/m)
      for i in range(n): b=2*math.pi*i/n;V.append((x+r*math.cos(a)*math.cos(b),y+r*math.cos(a)*math.sin(b),z+r*sz*math.sin(a)))
    for j in range(m):
      for i in range(n): F.append((j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n));cc.append(P.get(cols[i*len(cols)//n] if cols else c,c))
    return s.add(V,F,cc)
  def quad(s,a,b,c_,d,c): return s.add([a,b,c_,d],[(0,1,2,3)],c)
  def roof(s,x,y,z,w,d,h,c,c2=None,ov=.12):
    w2,d2=w/2+ov,d/2+ov;V=[(x-w2,y-d2,z),(x+w2,y-d2,z),(x+w2,y+d2,z),(x-w2,y+d2,z),(x-w2,y,z+h),(x+w2,y,z+h)];return s.add(V,[(0,1,5,4),(2,3,4,5),(3,0,4),(1,2,5)],[P[c],P[c],P[c2 or 'white'],P[c2 or 'white']])
  def done(s,sh=True):
    ID[0]+=1;c,n=math.cos(s.r),math.sin(s.r);V=[(s.o[0]+s.sc*(x*c-y*n),s.o[1]+s.sc*(x*n+y*c),s.sc*z) for x,y,z in s.V];me=bpy.data.meshes.new('m');me.from_pydata(V,[],s.F);me.update()
    i=ID[0];idc=((i*37%251)/255,(i*91%253)/255,(i%7)/7*.8+.1)
    for nm,f in(('Col',lambda k:hx(s.C[k])),('Idc',lambda k:idc)):
      at=me.color_attributes.new(nm,'FLOAT_COLOR','CORNER');k=0
      for q in me.polygons:
        v=f(q.index)
        for _ in q.loop_indices: at.data[k].color=(*v,1);k+=1
    o=bpy.data.objects.new('m',me);S.collection.objects.link(o);me.materials.append(MAT);return o
MAT=bpy.data.materials.new('m')
# ---- things
def palm(x,y,h=1.5,sc=1):
  o=O(x,y,sc,rnd.uniform(0,360));n=6;lx=rnd.uniform(-.22,.22);px=0
  for i in range(n): dx=lx*((i+1)/n)**2-px+0;o.cyl(px,0,h*i/n,.085-.007*i,h/n*1.02,'trunk' if i%2 else 'trunk2',r2=.078-.007*i,n=8,dx=dx);px+=dx
  k=9
  for i in range(k):
    a=2*math.pi*i/k+rnd.uniform(-.15,.15);L=rnd.uniform(.62,.82);m=6;up=rnd.uniform(.10,.24);V=[];F=[];cc=[]
    for j in range(m+1):
      t=j/m;r=L*t;z=h+up*math.sin(t*2.0)*1.3-.52*t*t;w=.15*math.sin(math.pi*min(1,t*.93+.07))**.7+.004;c,s_=math.cos(a),math.sin(a);V+=[(px+c*r-s_*w,s_*r+c*w,z-.05),(px+c*r,s_*r,z),(px+c*r+s_*w,s_*r-c*w,z-.05)]
    for j in range(m): F+=[(3*j,3*j+3,3*j+4,3*j+1),(3*j+1,3*j+4,3*j+5,3*j+2)];cc+=[P['leaf' if i%3 else 'leaf3'],P['leaf2' if i%3 else 'leaf']]
    o.add(V,F,cc)
  for i in range(3): o.ball(px+.07*math.cos(i*2.1),.07*math.sin(i*2.1)-.03,h-.08,.06,'trunk2',n=8,m=5)
  o.done()
def bush(x,y,sc=1):
  o=O(x,y,sc)
  for i in range(4): o.ball((i-1.5)*.2,rnd.uniform(-.05,.05),.06,rnd.uniform(.15,.23),'leaf' if i%2 else 'leaf3',n=10,m=5,half=True)
  if rnd.random()<.6:
    for i in range(4): o.ball((i-1.5)*.18,-.17,.13+.05*(i%2),.035,'coral',n=6,m=4)
  o.done()
def parasol(x,y,c1='coral',c2='white',sc=1,lounger=True):
  if lounger:
    for q in(-1,1):
      o=O(x+q*46*sc,y+26*sc,sc,q*8);o.box(0,-.08,.12,.24,.62,.05,'white','cream');o.add([(-.12,.23,.17),(.12,.23,.17),(.12,.50,.42),(-.12,.50,.42)],[(0,1,2,3)],c1);o.box(-.09,-.33,0,.03,.03,.12,'wood2').box(.09,-.33,0,.03,.03,.12,'wood2');o.box(0,-.18,.17,.20,.26,.02,c1);o.done()
  o=O(x,y,sc,12);o.cyl(0,0,0,.022,1.05,'white',n=6);n=12;V=[(0,0,1.22)]+[(.62*math.cos(2*math.pi*i/n),.62*math.sin(2*math.pi*i/n),.92) for i in range(n)]+[(.62*math.cos(2*math.pi*i/n),.62*math.sin(2*math.pi*i/n),.85) for i in range(n)];o.add(V,[(0,1+i,1+(i+1)%n) for i in range(n)]+[(1+i,1+n+i,1+n+(i+1)%n,1+(i+1)%n) for i in range(n)],[P[c1 if i%2 else c2] for i in range(n)]*2);o.ball(0,0,1.23,.04,c1,n=6,m=4);o.done()
def shop(x,y,c='coral',sign='yel',sc=1,rot=-10):
  o=O(x,y,sc,rot);o.box(0,0,0,1.5,.95,.85,'cream');o.box(0,-.50,0,1.36,.10,.36,'wood','wood2');o.box(-.34,-.482,.42,.5,.02,.32,'glass').box(.32,-.482,.42,.5,.02,.32,'glass')
  n=9
  for i in range(n): a=-.8+1.6*i/n;b=-.8+1.6*(i+1)/n;k=c if i%2 else 'white';o.quad((a,-.92,.72),(b,-.92,.72),(b,-.46,.94),(a,-.46,.94),k).quad((a,-.92,.64),(b,-.92,.64),(b,-.92,.72),(a,-.92,.72),k)
  o.box(0,.02,.85,1.56,1.0,.09,'white');o.box(-.1,-.12,.94,.86,.10,.34,sign,'white');o.ball(-.36,-.19,1.11,.09,'white',n=8,m=5);o.box(.06,-.18,1.03,.36,.02,.05,'white').box(.06,-.18,1.13,.36,.02,.05,'white')
  for i in range(3): o.cyl(-.45+.42*i,-.98,0,.10,.28,c,'white',n=9)
  o.done()
def bungalow(x,y,c='coral',sc=1,rot=14):
  o=O(x,y,sc,rot);o.box(0,-.05,0,1.7,1.35,.12,'wood','wood2');o.box(0,.12,.12,1.3,.9,.72,'white');o.roof(0,.12,.84,1.3,.9,.62,c,'cream',.2);o.box(0,-.345,.12,.3,.03,.52,'teal').box(-.42,-.345,.38,.28,.03,.28,'glass').box(.42,-.345,.38,.28,.03,.28,'glass')
  for q in(-.76,-.25,.25,.76): o.box(q,-.66,.12,.05,.05,.34,'white')
  o.box(-.5,-.66,.42,.56,.05,.05,'white').box(.5,-.66,.42,.56,.05,.05,'white');o.box(0,-.86,0,.42,.28,.07,'wood2');o.done()
def cabana(x,y,c='pink',sc=1,rot=-14):
  o=O(x,y,sc,rot);o.box(0,0,0,1.25,1.0,.10,'wood','wood2');o.box(0,.08,.10,.86,.66,.18,'white','cream').box(0,.30,.28,.7,.16,.14,c).box(.0,-.1,.28,.86,.22,.03,c)
  for a in(-.56,.56):
    for b in(-.44,.44): o.box(a,b,.10,.07,.07,1.0,'white');o.add([(a-.09,b-.05,.98),(a+.09,b-.05,.98),(a+.13,b-.05,.2),(a-.02,b-.05,.2)],[(0,1,2,3)],'white' if b>0 else c)
  o.box(0,0,1.08,1.3,1.05,.07,'white')
  for i in range(7): t=-.55+i*.183;o.box(t,0,1.15,.05,1.12,.05,'wood')
  o.done()
def lifeguard(x,y,sc=1,rot=12):
  o=O(x,y,sc,rot)
  for a in(-.36,.36):
    for b in(-.3,.3): o.box(a,b,0,.07,.07,.72,'white')
  o.box(0,0,.70,1.0,.85,.07,'wood','wood2');o.box(0,.1,.77,.72,.52,.52,'coral');o.box(0,-.165,.92,.46,.02,.26,'glass');o.roof(0,.1,1.29,.72,.52,.26,'white','cream',.12)
  for i in range(5): o.box(.0,-.50-.09*i,.60-.14*i,.36,.09,.04,'white')
  o.cyl(.46,-.38,.77,.015,.95,'white',n=5);o.quad((.46,-.38,1.72),(.86,-.38,1.62),(.86,-.38,1.44),(.46,-.38,1.50),'red');o.done()
def boat(x,y,sc=1,rot=20,c='teal'):
  o=O(x,y,sc,rot);n=12;V=[];st=[(-1.3,.42,.30),(-.9,.50,.30),(0,.52,.32),(.8,.38,.38),(1.35,.12,.46),(1.62,.0,.52)]
  for a,w,z in st: V+=[(a*.94,-w*.72,.0),(a,-w,z),(a,w,z),(a*.94,w*.72,.0)]
  F=[];cc=[]
  for i in range(len(st)-1): b=4*i;F+=[(b,b+4,b+5,b+1),(b+1,b+5,b+6,b+2),(b+2,b+6,b+7,b+3)];cc+=[P['white'],P['wood'],P['white']]
  F.append((0,1,2,3));cc.append(P['white']);o.add(V,F,cc)
  for i in range(len(st)-1):
    a,w,z=st[i];a2,w2,z2=st[i+1];o.quad((a*.97,-w*.93-.004,z*.62),(a2*.97,-w2*.93-.004,z2*.62),(a2*.985,-w2*.97-.004,z2*.80),(a*.985,-w*.97-.004,z*.80),c)
  o.box(-.25,0,.32,1.0,.62,.30,'white','cream',tz=.9);o.box(-.25,-.30,.40,.8,.02,.14,'glass');o.box(-.35,0,.62,.62,.52,.05,c);o.box(.18,0,.40,.02,.5,.16,'glass');o.cyl(-.7,0,.62,.015,.55,'white',n=5);o.quad((-.7,0,1.17),(-1.02,0,1.10),(-1.02,0,.95),(-.7,0,1.0),'coral');o.done()
def buggy(x,y,sc=1,rot=22,c='yel'):
  o=O(x,y,sc,rot)
  for a in(-.5,.5):
    for b in(-.36,.36): o.add([(a+.2*math.cos(t*math.pi/6),b+(.08 if b>0 else -.08)*e,.2+.2*math.sin(t*math.pi/6)) for e in(0,1) for t in range(12)],[(i,(i+1)%12,12+(i+1)%12,12+i) for i in range(12)]+[tuple(range(12,24))],[P['dark']]*12+[P['cream']])
  o.box(0,0,.20,1.55,.62,.24,c);o.box(.52,0,.44,.44,.56,.08,c);o.box(-.62,0,.44,.24,.56,.06,'wood');o.box(-.12,-.15,.44,.3,.24,.16,'coral').box(-.12,.15,.44,.3,.24,.16,'coral').box(-.28,0,.52,.06,.54,.22,'coral');o.box(.26,0,.44,.03,.54,.28,'glass')
  for b in(-.28,.28): o.box(-.38,b,.44,.05,.05,.62,'white').box(.24,b,.68,.05,.05,.38,'white')
  o.box(-.07,0,1.05,.74,.64,.05,'white');o.ball(.79,-.2,.33,.06,'white',n=8,m=4).ball(.79,.2,.33,.06,'white',n=8,m=4);o.box(-.1,.0,1.10,.18,.95,.05,'teal','blue',rz=80);o.done()
def surf(x,y,sc=1):
  for i,c in enumerate(('teal','coral','yel')):
    o=O(x+i*34*sc,y,sc,rnd.uniform(-8,8));V=[];n=16
    for d in(0,.05): V+=[(.13*math.sin(t*2*math.pi/n)*(1 if math.cos(t*2*math.pi/n)<.3 else .92),d+.25*(.5-.5*math.cos(t*2*math.pi/n)),.55-.55*math.cos(t*2*math.pi/n)*1.0) for t in range(n)]
    o.add(V,[tuple(range(n)),tuple(range(n,2*n))]+[(i_,(i_+1)%n,n+(i_+1)%n,n+i_) for i_ in range(n)],c);o.quad((-.02,-.012,.12),(.02,-.012,.12),(.02,.2,.98),(-.02,.2,.98),'white');o.done()
def castle(x,y,sc=1):
  o=O(x,y,sc,20);o.box(0,0,0,.9,.7,.26,'sand2','sand',tz=.94)
  for a,b,h in((-.36,-.26,.5),(.36,-.26,.5),(-.36,.26,.55),(.36,.26,.55),(0,.02,.74)): o.cyl(a,b,.1,.15,h-.1,'sand2','sand',r2=.125,n=10);o.cyl(a,b,h,.155,.07,'sand','sand2',n=10);o.cyl(a,b,h+.07,.13,.2,'sand2',r2=.005,n=10)
  o.cyl(0,.02,1.0,.01,.24,'white',n=4);o.quad((0,.02,1.24),(.2,.02,1.18),(.2,.02,1.08),(0,.02,1.1),'coral');o.done();o=O(x+62*sc,y+20*sc,sc);o.cyl(0,0,0,.10,.2,'coral','sand',r2=.14,n=10);o.done()
def net(x,y,sc=1,rot=16):
  o=O(x,y,sc,rot)
  for a in(-1.1,1.1): o.cyl(a,0,0,.035,.95,'white',n=6)
  for i in range(12): o.box(-1.0+.182*i,0,.45,.014,.012,.45,'white')
  for i in range(4): o.box(0,0,.45+.14*i,2.2,.012,.018,'white')
  o.box(0,0,.90,2.2,.02,.05,'coral');o.done();o=O(x+58*sc,y+50*sc,sc);o.ball(0,0,.13,.13,'white',cols=['white','yel','teal','white','yel','teal']);o.done()
def rocks(x,y,sc=1):
  for a,b,r in((0,0,.42),(.5,.12,.3),(-.42,-.12,.26),(.22,-.3,.2)):
    o=O(x+a*100*sc,y+b*100*sc,sc,rnd.uniform(0,90));V=[];n,m=9,5
    for j in range(m+1):
      q=math.pi/2*(1-j/m)
      for i in range(n): k=rnd.uniform(.84,1.12);V.append((r*k*math.cos(q)*math.cos(2*math.pi*i/n),r*k*math.cos(q)*math.sin(2*math.pi*i/n),r*.95*k*math.sin(q)))
    F=[(j*n+i,(j+1)*n+i,(j+1)*n+(i+1)%n,j*n+(i+1)%n) for j in range(m) for i in range(n)];o.add(V,F,[P['rock' if (f[0]%n)<5 else 'rock2'] for f in F]);o.done()
def lighthouse(x,y,sc=1):
  rocks(x,y+6,sc*.9);o=O(x,y,sc)
  for i in range(5): o.cyl(0,0,.18+.36*i,.30-.026*i,.36,'white' if i%2 else 'coral',r2=.274-.026*i,n=16)
  o.cyl(0,0,1.98,.27,.06,'white',n=16).cyl(0,0,2.04,.14,.26,'glass',n=10).cyl(0,0,2.30,.20,.2,'coral',r2=.01,n=12);o.done()
def pier(x,y,L=2.4,sc=1,rot=0):
  o=O(x,y,sc,rot);n=int(L/.17)
  for i in range(n): o.box(0,-i*.17,.14,.72,.15,.05,'wood' if i%2 else 'wood2')
  for i in range(0,n,4):
    for q in(-.4,.4): o.cyl(q,-i*.17,-.1,.05,.5,'white',n=7)
  o.done()
def cart(x,y,sc=1,rot=-14):
  o=O(x,y,sc,rot);o.box(0,0,.18,.82,.46,.46,'white','cream');o.box(0,-.235,.25,.6,.02,.3,'pink');o.cyl(-.24,-.26,.17,.17,.0,'dark',n=12)
  for q in(-.25,.25): o.add([(q+.15*math.cos(t*math.pi/6),-.26,.16+.15*math.sin(t*math.pi/6)) for t in range(12)],[tuple(range(12))],'dark')
  o.cyl(.28,.1,.6,.02,.7,'white',n=5);n=10;V=[(.1,.1,1.5)]+[(.1+.58*math.cos(2*math.pi*i/n),.1+.46*math.sin(2*math.pi*i/n),1.24) for i in range(n)];o.add(V,[(0,1+i,1+(i+1)%n) for i in range(n)],[P['teal' if i%2 else 'white'] for i in range(n)]);o.cyl(-.2,-.05,.64,.02,.14,'orange',r2=.07,n=8).ball(-.2,-.05,.83,.09,'pink',n=8,m=5);o.done()
def fire(x,y,sc=1):
  o=O(x,y,sc)
  for i in range(7): a=i*2*math.pi/7;o.ball(.24*math.cos(a),.24*math.sin(a),.03,.075,'rock2',n=6,m=4)
  for a in(20,80,140): o.box(0,0,.03,.4,.06,.06,'trunk2',rz=a)
  o.cyl(0,0,.08,.12,.34,'flame',r2=.005,n=6).cyl(-.03,-.05,.08,.07,.2,'yel',r2=.005,n=6);o.done()
def fence(x,y,n=5,sc=1,rot=0):
  o=O(x,y,sc,rot)
  for i in range(n): o.box(i*.3,0,0,.055,.05,.34,'white')
  o.box((n-1)*.15,-.01,.10,(n-1)*.3+.1,.03,.05,'white').box((n-1)*.15,-.01,.23,(n-1)*.3+.1,.03,.05,'white');o.done()
def lamp(x,y,sc=1):
  o=O(x,y,sc);o.cyl(0,0,0,.03,1.15,'dark',n=6);o.box(.1,0,1.12,.26,.03,.03,'dark');o.ball(.22,0,1.04,.085,'yel',n=8,m=5);o.done()
def ring(x,y,c='coral',sc=1):
  o=O(x,y,sc);n,m=20,8;V=[((.24+.09*math.cos(2*math.pi*j/m))*math.cos(2*math.pi*i/n),(.24+.09*math.cos(2*math.pi*j/m))*math.sin(2*math.pi*i/n),.05+.09*math.sin(2*math.pi*j/m)) for i in range(n) for j in range(m)];o.add(V,[(i*m+j,((i+1)%n)*m+j,((i+1)%n)*m+(j+1)%m,i*m+(j+1)%m) for i in range(n) for j in range(m)],[P[c if (i//3)%2 else 'white'] for i in range(n) for j in range(m)]);o.done()
def crab(x,y,sc=1):
  o=O(x,y,sc);o.ball(0,0,.02,.12,'red',sz=.7,n=10,m=4,half=True)
  for q in(-1,1): o.ball(q*.17,-.1,.07,.055,'red',n=7,m=4);o.ball(q*.045,-.08,.12,.022,'white',n=6,m=4)
  o.done()
# ---- layout (top edge, between columns, bottom edge)
top=lambda x:np.interp(x,[-700,-250,120,420,760,1150,1500,1850,2300,2700,3000,3350,3700,4230],[-20,30,-150,-190,-60,96,110,-40,-200,-160,20,120,60,90]) # sea is above this y
bot=lambda x:np.interp(x,[-700,-300,100,500,820,1200,1650,2000,2350,2750,3150,3500,3900,4230],[600,660,760,640,585,600,790,900,700,590,605,760,640,600]) # sea is below this y
def road(x): return 150+34*np.sin(x/330+.4)+16*np.sin(x/140)
def road2(x): return 455+30*np.sin(x/400+2)+14*np.sin(x/170+1)
shop(400,96,'coral','yel',.95);bungalow(1705,86,'teal',.95,12);shop(2205,110,'teal','coral',1.0,-12);bungalow(2660,92,'coral',.92,-14);bungalow(-240,150,'coral',1);shop(3930,250,'coral','teal',1)
lighthouse(1300,40,.95);boat(980,-10,.75,14,'coral');rocks(1500,40,.8);boat(3270,-6,.8,-16,'teal');rocks(3480,40,.8);rocks(-560,-40,1)
boat(860,712,.92,-18,'teal');pier(1130,560,1.6,1,0);ring(1240,690,'coral');ring(1010,650,'yel',.8);boat(2860,716,.9,16,'coral');ring(3080,668,'teal');pier(2640,560,1.5,1,4);rocks(700,650,.6);rocks(3230,640,.7);boat(-460,770,.9,10,'yel')
buggy(406,300,.86,20,'yel');cabana(850,300,'pink',.86);net(1292,418,.80,14);cart(1750,292,.92);buggy(2206,430,.86,160,'coral');cabana(2656,296,'blue',.86,12);lifeguard(3096,330,.85);castle(396,470,.95);parasol(846,476,'coral','white',.82);surf(1262,260,.85);lifeguard(1748,470,.8,-12);parasol(2196,268,'teal','white',.82);castle(2652,474,.9);parasol(3104,494,'yel','white',.82);cabana(3560,330,'pink',.9);fire(3560,470,1);parasol(-120,430,'coral','white',.9);castle(-420,380,1)
parasol(300,600,'yel','white',.8);fire(560,600,1);parasol(1560,650,'coral','white',.86);parasol(1800,664,'teal','white',.86);cabana(2060,640,'pink',.86,10);castle(2330,640,.85);surf(1420,650,.85);cart(3480,640,.9,16);cabana(120,680,'blue',.86);net(3700,560,.8,-10);crab(720,470,1.1);crab(1410,520,1.1);crab(2380,350,1.1);crab(3300,560,1.1);crab(520,398,1)
for x,y,n,r in((560,84,5,-6),(620,520,5,8),(1500,190,5,6),(2360,60,5,-5),(2830,520,4,8),(1960,560,5,-6),(3330,190,5,6),(-60,300,5,5),(30,96,4,-4)): fence(x,y,n,.9,r)
for x,y in((610,250),(1080,330),(1960,240),(2420,480),(2900,240),(3330,420),(280,410),(1530,440)): lamp(x,y,.95)
for x,y,h in((52,60,1.5),(130,86,1.2),(258,40,1.6),(560,30,1.5),(640,70,1.2),(720,34,1.7),(1590,150,1.3),(1860,60,1.7),(1920,92,1.3),(2050,56,1.6),(2440,60,1.5),(2500,96,1.2),(2820,70,1.6),(2880,40,1.3),(3010,120,1.2),(3650,190,1.6),(3720,230,1.2),(4050,190,1.6),
 (282,286,1.3),(520,330,1.5),(505,486,1.2),(738,316,1.4),(962,398,1.4),(724,520,1.2),(1176,300,1.3),(1406,300,1.5),(1420,430,1.2),(1190,498,1.3),(1636,330,1.4),(1866,392,1.3),(1640,520,1.3),(2080,330,1.4),(2316,300,1.3),(2090,500,1.2),(2320,516,1.4),(2540,340,1.4),(2770,390,1.3),(2546,520,1.2),(2990,300,1.3),(3210,280,1.5),(2996,440,1.2),(3222,450,1.3),(3440,300,1.4),(3680,420,1.4),(3450,520,1.2),
 (200,620,1.5),(420,640,1.3),(40,630,1.3),(1480,730,1.6),(1690,700,1.3),(1930,700,1.5),(2180,720,1.6),(2420,690,1.3),(3400,720,1.5),(3600,700,1.6),(1960,790,1.6),(2060,800,1.3),(3560,800,1.4),(-60,560,1.6),(-200,500,1.3),(-320,250,1.5),(-60,80,1.4),(-420,180,1.3),(-560,520,1.5),(3980,480,1.5),(4120,420,1.3),(3820,120,1.3)): palm(x,y,h,rnd.uniform(.82,1.0))
for x,y in((180,120),(480,140),(690,140),(1640,60),(1980,140),(2330,150),(2560,150),(2760,140),(590,420),(1130,440),(1580,260),(2030,420),(2480,260),(2930,380),(3390,250),(330,540),(790,410),(1700,410),(2130,190),(2590,410),(3050,210),(1880,620),(360,700),(2270,780),(1620,760),(3300,740),(-140,230),(3780,400)): bush(x,y,rnd.uniform(.8,1.05))
# ---- passes
cd=bpy.data.cameras.new('c');cd.type='ORTHO';cd.ortho_scale=W/100;co=bpy.data.objects.new('c',cd);cx,cy=(X0+W/2)/100,-(Y0+H/2)/100/SE
from mathutils import Vector
d=Vector((0,-CE,SE));co.location=Vector((cx,cy,0))+d*60;co.rotation_euler=d.to_track_quat('Z','Y').to_euler();cd.clip_end=200;S.collection.objects.link(co);S.camera=co
g=O(cx*100,-cy*100*SE);g.box(0,0,-.5,80,60,.5,'#ffffff');ID0=ID[0];gr=g.done()
S.render.engine='CYCLES';c=S.cycles;c.samples=1;c.use_adaptive_sampling=False;c.use_denoising=False;c.pixel_filter_type='BOX';c.filter_width=.01;c.max_bounces=0;S.render.film_transparent=False
S.render.resolution_x=int(W*SC)*SS;S.render.resolution_y=int(H*SC)*SS;S.view_settings.view_transform='Raw';S.render.image_settings.file_format='PNG';S.render.image_settings.color_depth='8';S.render.dither_intensity=0
def pas(kind):
  MAT.use_nodes=True;N=MAT.node_tree;N.nodes.clear();o=N.nodes.new('ShaderNodeOutputMaterial')
  if kind=='sh': n=N.nodes.new('ShaderNodeBsdfDiffuse');n.inputs[0].default_value=(1,1,1,1)
  else:
    n=N.nodes.new('ShaderNodeEmission')
    if kind=='nrm':
      ge=N.nodes.new('ShaderNodeNewGeometry');a=N.nodes.new('ShaderNodeVectorMath');a.operation='MULTIPLY_ADD';a.inputs[1].default_value=(.5,.5,.5);a.inputs[2].default_value=(.5,.5,.5);N.links.new(ge.outputs['Normal'],a.inputs[0]);N.links.new(a.outputs[0],n.inputs[0])
    else: v=N.nodes.new('ShaderNodeVertexColor');v.layer_name='Col' if kind=='col' else 'Idc';N.links.new(v.outputs[0],n.inputs[0])
  N.links.new(n.outputs[0],o.inputs[0]);S.render.filepath=f'{TMP}_{kind}.png';bpy.ops.render.render(write_still=True);return cv2.imread(f'{TMP}_{kind}.png')[...,::-1]
col=pas('col').astype(np.float32);idc=pas('id');nrm=pas('nrm').astype(np.float32)/255*2-1
su=bpy.data.lights.new('s','SUN');su.energy=3;su.angle=0;so=bpy.data.objects.new('s',su);so.rotation_euler=Vector((-.62,.42,.80)).to_track_quat('Z','Y').to_euler();S.collection.objects.link(so);sh=pas('sh')[...,0].astype(np.float32)
gi=idc[4,4].astype(int);GID=np.array([int(round(((ID[0]*37%251)/255)*255)),int(round(((ID[0]*91%253)/255)*255))]);isg=(np.abs(idc[...,0].astype(int)-GID[0])<2)&(np.abs(idc[...,1].astype(int)-GID[1])<2)
h_,w_=isg.shape;k=SC*SS;xs=(np.arange(w_)/k+X0).astype(np.float32);ys=(np.arange(h_)/k+Y0).astype(np.float32);Yg=ys[:,None]
r=np.random.default_rng(3)
def nz(sx,sy,a=1):
  n=cv2.resize(r.standard_normal((int(H/sy)+3,int(W/sx)+3)).astype(np.float32),(w_,h_),interpolation=cv2.INTER_CUBIC);return n*a
hxa=lambda q:F32(hx(q))*255;st=lambda a,b,t:np.clip((t-a)/(b-a),0,1)
# painted ground: paper sand, blotches, roads, sea with foam, wet pink shoreline
G=np.empty((h_,w_,3),np.float32);bl=st(-.6,.9,nz(260,150)+nz(80,60,.35));G[:]=hxa('#f7e6da');G+=(hxa('#f3d2c4')-G)*(bl>.62)[...,None]*.62;G+=(hxa('#fdf3ea')-G)*(bl<.22)[...,None]*.7
wob=nz(46,46,1.6)
ink=np.zeros((h_,w_),np.float32)
for f,wd in((road,34),(road2,30)):
  dd=np.abs(Yg+wob-f(xs)[None]);G=np.where((dd<wd)[...,None],hxa('#fdf8f0'),G);ink=np.maximum(ink,np.exp(-((dd-wd)/1.1)**4)*.8);ink=np.maximum(ink,((dd<1.3)&((xs[None]%64)<34))*.35)
for i in range(8):
  x_=395+450*i+58;dd=np.abs(xs[None]+wob-(x_+14*np.sin(Yg/70)));inn=(Yg>road(xs)[None]+20)&(Yg<road2(xs)[None]-16);G=np.where(((dd<19)&inn)[...,None],hxa('#fdf8f0'),G);ink=np.maximum(ink,np.exp(-((dd-19)/1.0)**4)*.7*inn)
tw=top(xs)+14*np.sin(xs/57)+9*np.sin(xs/23+1);bw=bot(xs)+15*np.sin(xs/61+2)+8*np.sin(xs/27)
D=np.maximum(tw[None]-Yg,Yg-bw[None])+wob*1.5   # >0 = in the water
G=np.where((D>-30)[...,None],hxa('#f3bdb1'),G);G=np.where((D>-15)[...,None],hxa('#f8d3c8'),G);ink=np.maximum(ink,np.exp(-((D+30)/1.1)**4)*.35);G=np.where((D>0)[...,None],hxa('#fffdf9'),G);G=np.where((D>7)[...,None],hxa('#9fdcd6'),G);G=np.where((D>34)[...,None],hxa('#7ccac8'),G);G=np.where((D>86)[...,None],hxa('#63bcbf'),G)
fo=nz(90,14)+nz(30,9,.4);G=np.where(((D>22)&(np.abs(fo-.9)<.045))[...,None],hxa('#f2fffb'),G);G=np.where(((D>50)&(np.abs(fo+.8)<.035))[...,None],hxa('#d9f6f0'),G);ink=np.where(D>-28,np.maximum(np.exp(-((D)/1.0)**4)*.55,np.exp(-((D+30)/1.1)**4)*.35),ink)
sp=r.random((h_//4+1,w_//4+1));sp=cv2.resize((sp>.9965).astype(np.float32),(w_,h_),interpolation=cv2.INTER_NEAREST);ink=np.maximum(ink,sp*.35*(D<-34))
# shading on the models: two flat tones + cast shadows
L=F32([-.62,.42,.80]);L=L/np.linalg.norm(L);nl=(nrm*L).sum(-1);lit=sh.max()*.0+np.median(sh[isg]);shadow_g=isg&(sh<lit*.5)
sd=(nl<.30);self_=(~isg)&(sh<6)&(nl>=.30);C=np.where(isg[...,None],G,col);C=np.where((sd&~isg)[...,None],C*F32([.86,.80,.84]),C);C=np.where(self_[...,None],C*F32([.88,.83,.87]),C);C=np.where((shadow_g)[...,None],C*F32([.92,.85,.83]),C)
del shadow_g,self_,sd,nl,lit,sh,G
# ink lines
ii=idc.astype(np.int16);dif=lambda a,t:np.maximum(np.pad(np.abs(a[1:]-a[:-1]).max(-1),((0,1),(0,0)))>t,np.pad(np.abs(a[:,1:]-a[:,:-1]).max(-1),((0,0),(0,1)))>t)
oe=dif(ii,3).astype(np.uint8);ne=(dif(nrm,.42)&~isg).astype(np.uint8);ce=(dif(col.astype(np.int16),14)&~isg).astype(np.uint8);K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
line=np.maximum(cv2.dilate(oe,K(5)).astype(np.float32),cv2.dilate(np.maximum(ne,ce),K(3))*.62);line=np.maximum(line,ink*isg*.9);del oe,ne,ce,ii,nrm,col
line*=np.clip(.86+nz(14,14,.16),.45,1)
IK=hxa('#a06f70');C=C*(1-line[...,None]*.92)+IK*line[...,None]*.92
# hand wobble, paper grain, haze
mx,my=np.meshgrid(np.arange(w_,dtype=np.float32),np.arange(h_,dtype=np.float32));C=cv2.remap(C.astype(np.float32),mx+nz(34,34,1.5),my+nz(34,34,1.5),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT);C=cv2.resize(C,(w_//SS,h_//SS),interpolation=cv2.INTER_AREA)
h2,w2=C.shape[:2];gn=r.standard_normal((h2,w2)).astype(np.float32);gn=cv2.GaussianBlur(gn,(0,0),.8)*2.6+cv2.resize(r.standard_normal((h2//5,w2//5)).astype(np.float32),(w2,h2),interpolation=cv2.INTER_CUBIC)*1.3
fold=np.zeros((h2,w2),np.float32)
for x_ in range(0,w2,int(330*SC)): fold[:,x_:x_+1]+=1
for y_ in range(0,h2,int(280*SC)): fold[y_:y_+1]+=1
C=C*(1-.10*fold[...,None])+F32([214,160,150])*.10*fold[...,None];C=C*.76+F32([252,241,234])*.24+gn[...,None]
os.makedirs(OUT,exist_ok=True)
for n,(m,a,t) in enumerate((((1,1,1),(255,244,236),0),((1.0,.955,.90),(255,206,150),.10),((.90,.86,.97),(198,160,214),.14)),1):
  q=C*F32(m);q=q*(1-t)+np.array(a)*t;im=Image.fromarray(np.clip(q,0,255).astype(np.uint8));w4=im.width/4
  for i in range(4):im.crop((round(i*w4),0,round((i+1)*w4),im.height)).save(f'{OUT}/map{n}_{i}.webp',quality=88,method=6)   # 4 pieces, so a phone only has to unpack the part on screen
print('objects',ID[0],w2,h2)
