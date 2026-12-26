/* STANDARD version (default): the shapes and colours of the first version (fx_vivid.js), with the brightness turned down:
   white is a soft lilac-white, white cores and glows are weaker, solid white shapes are shorter, hits don't flicker. */
/* PFX: the battle effects. One WebGL canvas, one sprite sheet (assets/fx/atlas.webp, baked by tools/art/fx_atlas.py), all particles in one draw call.
   The canvas is hidden and nothing runs while no effect is playing. If a device can't keep up, the canvas resolution drops by itself.
   Positions are screen px, sizes are stage px (multiplied by PFX.k()). Times are ms at x1 speed (multiplied by PFX.sp). */
(()=>{'use strict';
const MAX=900,cv=document.createElement('canvas');cv.id='pfx';cv.setAttribute('aria-hidden','true');
cv.style.cssText='position:fixed;left:0;top:0;width:100%;height:100%;z-index:59;pointer-events:none;display:none';
let gl=null,prog,buf,tex,ready=false,L=[],raf=0,W=0,H=0,res=Math.min(devicePixelRatio||1,2),slow=0,last=0;
const V=new Float32Array(MAX*6*9),img=new Image();
const P={sp:1,k:()=>parseFloat(getComputedStyle(document.documentElement).getPropertyValue('--k'))||1,on:true};
const VS='attribute vec2 p;attribute vec2 u;attribute vec4 c;attribute float m;uniform vec2 s;varying vec2 q;varying vec4 k;varying float e;void main(){q=u;k=c;e=m;gl_Position=vec4(p.x/s.x*2.-1.,1.-p.y/s.y*2.,0.,1.);}';
/* k.a>1 encodes the "hot core": whole part = core in 1/10ths, fraction = alpha */
const FS='precision mediump float;varying vec2 q;varying vec4 k;varying float e;uniform sampler2D t;void main(){float a=texture2D(t,q).a;float co=floor(k.a)/10.;float al=fract(k.a);vec3 c=mix(k.rgb,vec3(.93,.915,.975),clamp(co*pow(a,1.6)*1.35,0.,1.));float o=a*al;gl_FragColor=vec4(c*o,o*(1.-e));}';
function init(){gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,stencil:false,powerPreference:'low-power'});if(!gl)return;
 const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);return x};prog=gl.createProgram();gl.attachShader(prog,sh(gl.VERTEX_SHADER,VS));gl.attachShader(prog,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(prog);gl.useProgram(prog);
 buf=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,buf);gl.bufferData(gl.ARRAY_BUFFER,V.byteLength,gl.DYNAMIC_DRAW);
 [['p',2,0],['u',2,2],['c',4,4],['m',1,8]].forEach(([n,z,o])=>{const a=gl.getAttribLocation(prog,n);gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,z,gl.FLOAT,false,36,o*4)});
 gl.enable(gl.BLEND);gl.blendFunc(gl.ONE,gl.ONE_MINUS_SRC_ALPHA);tex=gl.createTexture();gl.bindTexture(gl.TEXTURE_2D,tex);
 gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL,false);gl.texImage2D(gl.TEXTURE_2D,0,gl.RGBA,gl.RGBA,gl.UNSIGNED_BYTE,img);
 gl.generateMipmap(gl.TEXTURE_2D);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_MIN_FILTER,gl.LINEAR_MIPMAP_LINEAR);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_S,gl.CLAMP_TO_EDGE);gl.texParameteri(gl.TEXTURE_2D,gl.TEXTURE_WRAP_T,gl.CLAMP_TO_EDGE);W=0;ready=true}
img.onload=()=>{document.body.appendChild(cv);init()};img.src=(document.currentScript&&document.currentScript.dataset.atlas)||'assets/fx/atlas.webp';
cv.addEventListener('webglcontextlost',e=>{e.preventDefault();ready=false;L=[]});cv.addEventListener('webglcontextrestored',init);
const HC={};const hex=c=>{if(typeof c!=='string')return c;return HC[c]||(HC[c]=[1,3,5].map(i=>parseInt(c.slice(i,i+2),16)/255))};
const E={o:t=>1-(1-t)*(1-t)*(1-t),l:t=>t,i:t=>t*t,b:t=>{const s=1.6,q=t-1;return q*q*((s+1)*q+s)+1}};
const rn=(a,b)=>a+Math.random()*(b-a),pk=a=>a[Math.random()*a.length|0];
/* o: s sprite, x y, w h -> w1 h1, r -> r1 spin (deg), tilt (deg, 3D squash), z roll after tilt, c colour, core 0-1 white-hot, add 0-1 glow blending, a alpha, life, d delay, vx vy (stage px/s), g gravity, drag, fi fo fade in/out part of life, e easing */
const TINT={'#ffffff':'#e9e4f8','#f6ffe4':'#dff0c0','#fffdf0':'#f6ecc4'},SOLID=new Set([1,18]);   /* 1 = disc, 18 = card of light */
function add(o){if(!ready||!P.on||L.length>=MAX)return;{const z=Math.max(o.w,o.w1||0,o.h||0,o.h1||0),wh=TINT[o.c],b=z>130,sol=b&&SOLID.has(o.s)&&o.c!=='#1c245c';o={...o,core:(o.core||0)*(b?.6:.8),add:(o.add??.35)*.55,a:(o.a??1)*(sol?.68:b?.8:.95),life:o.life*(sol&&wh?.72:1),c:z>40&&wh||o.c}}const k=o.k||P.k(),w=o.w*k,h=(o.h??o.w)*k;L.push({s:o.s,x:o.x,y:o.y,w,h,w1:(o.w1??o.w)*k,h1:(o.h1??o.w1??o.h??o.w)*k,r:o.r||0,r1:o.r1??(o.r||0),ct:Math.cos((o.tilt||0)*Math.PI/180),z:(o.z||0)*Math.PI/180,
  c:hex(o.c||'#ffffff'),co:Math.round((o.core||0)*10),m:o.add??.35,a:Math.min(.996,o.a??1),t0:performance.now()+(o.d||0)*P.sp,life:Math.max(30,o.life*P.sp),vx:(o.vx||0)*k/P.sp,vy:(o.vy||0)*k/P.sp,g:(o.g||0)*k/P.sp/P.sp,dr:o.drag||0,fi:o.fi??.12,fo:o.fo??.45,e:E[o.e||'o']});
 if(!raf){last=0;raf=requestAnimationFrame(frame)}}
function frame(now){raf=0;if(!ready)return;
 if(last){const dt=now-last;if(dt>26&&dt<200)slow++;else if(slow>0)slow-=.5;if(slow>12&&res>.75){res=Math.max(.75,res*.75);W=0;slow=0}}last=now;
 const vw=innerWidth,vh=innerHeight;if(W!==vw||H!==vh){W=vw;H=vh;cv.width=Math.round(vw*res);cv.height=Math.round(vh*res);gl.viewport(0,0,cv.width,cv.height);gl.uniform2f(gl.getUniformLocation(prog,'s'),vw,vh)}
 cv.style.display='block';let n=0,j=0;
 for(let i=0;i<L.length;i++){const p=L[i],t=(now-p.t0)/p.life;if(t>=1)continue;L[j++]=p;if(t<0)continue;
  const q=p.e(t),w=(p.w+(p.w1-p.w)*q)/2,h=(p.h+(p.h1-p.h)*q)/2,r=(p.r+(p.r1-p.r)*q)*Math.PI/180,s=(now-p.t0)/1000,ds=p.dr?(1-Math.exp(-p.dr*s))/p.dr:s;
  const x=p.x+p.vx*ds,y=p.y+p.vy*ds+p.g*s*s/2,a=p.a*Math.min(1,p.fi?t/p.fi:1)*Math.min(1,p.fo?(1-t)/p.fo:1);if(a<=.003)continue;
  const c=Math.cos(r),d=Math.sin(r),cz=Math.cos(p.z),sz=Math.sin(p.z),al=p.co+Math.min(.996,a);
  const u0=(p.s%8)/8+.0006,v0=(p.s>>3)/4+.0012,u1=u0+.1238,v1=v0+.2476;let o=n*54;
  const X=[],Y=[];for(let m=0;m<4;m++){const lx=m&1?w:-w,ly=m&2?h:-h,ax=lx*c-ly*d,ay=(lx*d+ly*c)*p.ct;X[m]=x+ax*cz-ay*sz;Y[m]=y+ax*sz+ay*cz}
  for(const m of [0,1,2,2,1,3]){V[o++]=X[m];V[o++]=Y[m];V[o++]=m&1?u1:u0;V[o++]=m&2?v1:v0;V[o++]=p.c[0];V[o++]=p.c[1];V[o++]=p.c[2];V[o++]=al;V[o++]=p.m}n++}
 L.length=j;gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
 if(n){gl.bufferSubData(gl.ARRAY_BUFFER,0,V.subarray(0,n*54));gl.drawArrays(gl.TRIANGLES,0,n*6)}
 if(L.length)raf=requestAnimationFrame(frame);else{cv.style.display='none';last=0}}
const S={glow:0,disc:1,cross:2,ring:3,swirl:4,arcs:5,star:6,burst:7,shard:8,tri:9,plus:10,sq:11,beam:12,ray:13,flame:14,puff:15,dots:16,spark:17,card:18,cardo:19,b1:20,b2:21,b3:22,drop:23,jet:24,splash:25,moon:26,bub:27,conf:28,rays:29,foam:30};
const CW=211; /* a 100-wide card in the card sprites */
const many=(n,f)=>{for(let i=0;i<n;i++)f(i)};
const mix=(a,b,t)=>{a=hex(a);b=hex(b);return a.map((v,i)=>v+(b[i]-v)*t)};
/* little bits flying out of a point */
function bits(c,n,o){many(n,()=>{const a=rn(o.a0??0,o.a1??360)*Math.PI/180,v=rn(o.v*.35,o.v);const sz=rn(o.w*.8,o.w*1.7);add({life:rn(.6,1)*(o.life||600),drag:3,add:.4,fo:.6,...o,x:c.x+rn(-1,1)*(o.sx||0),y:c.y+rn(-1,1)*(o.sy||0),w:sz,h:o.h?sz*o.h/o.w:sz,w1:sz*(o.sh??.3),h1:(o.h?sz*o.h/o.w:sz)*(o.sh??.3),vx:Math.cos(a)*v,vy:Math.sin(a)*v,r:o.face?a*180/Math.PI+90:rn(0,360),r1:o.face?a*180/Math.PI+90:rn(-200,500),c:Array.isArray(o.c)&&typeof o.c[0]==='string'?pk(o.c):o.c,a1:0,d:(o.d||0)+rn(0,o.dj||0)})})}
/* ---- skill cast: cross flash, white disc with the dark card in it, lilac ring + one thick beam, thin arcs. sc = card scale, rot = card angle, land = Special slot shape */
function cast(c,{sc=1,rot=0,sp=false,col}={}){const x=c.x,y=c.y,b={x,y};const li='#ece4ff';
 add({...b,s:S.cross,w:430,w1:520,h:430,h1:300,c:'#efe9ff',core:1,add:.6,life:150,fi:.25,fo:.5});add({...b,s:S.glow,w:180,w1:260,c:li,core:.8,life:170});
 add({x:x+16*P.k(),y,s:S.disc,w:270*sc,w1:310*sc,c:'#b9f4ff',add:.1,life:230,d:80,fi:.05,fo:.3});add({...b,s:S.disc,w:275*sc,w1:318*sc,c:'#ffffff',add:0,life:240,d:80,fi:.05,fo:.3});
 add({...b,s:S.card,w:CW*sc*(sp?1.02:1),h:CW*sc*(sp?.47:1),r:rot,c:'#1c245c',add:0,a:.98,life:190,d:85,fi:.02,fo:.15});
 add({...b,s:S.ring,w:262*sc,w1:366*sc,c:'#b79bff',add:.1,a:.55,life:460,d:262,fo:.8});add({...b,s:S.glow,w:330*sc,w1:470*sc,c:'#c3acff',add:.2,a:.5,life:380,d:262,fo:.8});add({...b,s:S.ring,w:270*sc,w1:360*sc,c:'#f4eeff',core:.6,add:.2,life:430,d:270,fo:.7});add({...b,s:S.foam,w:250*sc,w1:350*sc,r:rn(0,360),r1:rn(400,520),c:'#ffffff',add:.2,life:300,d:265,fo:.6});
 const A=-50+rn(-7,7),ln=360*sc,rr=A*Math.PI/180;add({x:x+Math.cos(rr)*ln*.44*P.k(),y:y+Math.sin(rr)*ln*.44*P.k(),s:S.beam,w:ln,w1:ln*1.18,h:330*sc,h1:20,r:A,c:'#f4efff',core:1,add:.25,life:330,d:265,fi:.03,fo:.5});
 many(5,i=>{const a=A+60+i*60+rn(-18,18),q=a*Math.PI/180;add({x:x+Math.cos(q)*130*sc*P.k(),y:y+Math.sin(q)*130*sc*P.k(),s:S.beam,w:rn(170,260)*sc,h:rn(26,60),h1:4,r:a,c:'#ffffff',add:.3,life:rn(180,290),d:270,fi:.05,fo:.6})});
 many(2,i=>add({...b,s:S.arcs,w:330*sc,w1:(420+i*50)*sc,r:rn(0,360),r1:rn(380,470),c:'#ffffff',add:.35,a:.85,life:520,d:380+i*40,fi:.1,fo:.7}));
 add({...b,s:S.cardo,w:CW*sc*(sp?1.02:1)*1.03,h:CW*sc*(sp?.47:1)*1.03,r:rot,c:col||li,core:.8,add:.4,life:760,d:270,fi:.05,fo:.5});
 bits(b,9,{s:S.sq,w:9,v:420,c:['#ffffff','#d9ccff','#bff2ff'],life:620,d:280,sx:40,sy:60})}
/* muzzle: flame tongues + a white-hot glow, pointing at ang (0 = up) */
function muzzle(c,ang,col,n=4){n=Math.min(n,2);many(n,i=>{const d=i*165;add({x:c.x,y:c.y,s:S.flame,w:120,h:110,h1:180,w1:96,r:ang+rn(-10,10),c:i%2?mix(col,'#5a0014',.45):col,core:i%2?.15:.8,add:i%2?.05:.4,life:230,d,fi:.1,fo:.5});add({x:c.x,y:c.y,s:S.glow,w:170,w1:210,h:110,h1:130,r:ang,c:'#fff3d6',core:1,add:.5,life:140,d:d+20})});
 bits(c,10,{s:S.shard,w:9,h:26,v:520,a0:ang-140,a1:ang-40,c:[col,'#fff0d8'],face:1,life:430,dj:n*80})}
/* impact on a card: coloured glow, dark spiky stars, white core, flames, chips; then a blue-white sparkle */
function impact(c,col,{big=1,n=3,end=true}={}){const dk=mix(col,'#4a1020',.4),b={x:c.x,y:c.y};
 add({...b,s:S.glow,w:260*big,w1:340*big,c:col,core:.2,add:.45,a:.95,life:200+n*95,fi:.06,fo:.45});
 add({...b,s:S.rays,w:260*big,w1:420*big,r:rn(0,360),c:mix(col,'#ffffff',.6),core:.5,add:.5,life:280});
 many(Math.min(n,2),i=>{const o={x:c.x+rn(-12,12)*P.k(),y:c.y+rn(-15,15)*P.k(),r:rn(0,360),d:i*165};add({...o,s:S.star,w:60,w1:rn(170,215)*big,r1:o.r+rn(-25,25),c:dk,add:.05,a:1,life:260,fo:.6});
  add({...o,s:S.burst,w:50,w1:rn(140,190)*big,r1:o.r+30,c:mix(col,'#ffffff',.55),core:.8,add:.35,life:210,d:i*165+45,fo:.6});
  add({x:c.x+rn(-24,24)*P.k(),y:c.y-46*P.k(),s:S.flame,w:90,h:60,h1:150,w1:70,r:rn(-22,22),c:i%2?dk:col,core:.35,add:.2,life:240,d:i*165+20,fo:.6})});
 bits(b,14*big|0,{s:S.tri,w:13,v:560,c:[col,mix(col,'#ffffff',.6),dk],life:560,dj:n*70});bits(b,8,{s:S.shard,w:9,h:34,v:640,c:['#ffffff',col],face:1,life:360,dj:n*60});
 if(end){const d=n*85+60;add({...b,s:S.glow,w:190,w1:270,c:'#e6f4ff',core:1,add:.45,life:260,d});add({...b,s:S.cardo,w:CW,w1:CW*1.18,c:'#dff4ff',core:.6,life:300,d});bits(b,16,{s:S.sq,w:15,v:300,c:['#ffffff','#bfe9ff','#e2d2ff'],life:620,d,sx:36,sy:50})}}
/* energy flying from a to b, arrives after ms */
function shot(a,b,col,ms,{style='',w=1}={}){ms/=P.sp;{const L=Math.hypot(b.x-a.x,b.y-a.y)||1,o=Math.min(62*P.k(),L*.3);a={x:a.x+(b.x-a.x)/L*o,y:a.y+(b.y-a.y)/L*o}}const dx=b.x-a.x,dy=b.y-a.y,k=P.k(),len=Math.hypot(dx,dy)/k,ang=Math.atan2(dy,dx)*180/Math.PI,vx=dx/k/ms*1000,vy=dy/k/ms*1000,lt=mix(col,'#ffffff',.6);
 if(!style||style==='fire')muzzle(a,ang+90,col,2);
 add({...a,s:S.glow,w:70*w,w1:90*w,c:col,core:1,add:.5,life:ms,vx,vy,fi:0,fo:.04,e:'l'});add({...a,s:style==='pur'?S.shard:S.star,w:46*w,h:(style==='pur'?90:46)*w,r:ang+90,r1:style==='pur'?ang+90:ang+400,c:lt,core:.8,add:.3,life:ms,vx,vy,fi:0,fo:.04,e:'l'});
 add({x:a.x+dx/2,y:a.y+dy/2,s:S.beam,w:len*1.15,h:20*w,h1:70*w,r:ang,c:col,core:.7,add:.45,a:.8,life:ms*.9,d:ms*.35,fi:.4,fo:.5});
 const n=Math.min(22,8+len/28|0);many(n,i=>{const t=i/n;add({x:a.x+dx*t+rn(-8,8)*k,y:a.y+dy*t+rn(-8,8)*k,s:style==='fire'?S.puff:style==='water'?S.drop:pk([S.spark,S.sq,S.glow]),w:rn(16,34)*w,w1:4,r:rn(0,360),r1:rn(-90,400),c:pk([col,lt,'#ffffff']),core:.4,add:.45,life:rn(260,460),d:ms*t,vx:rn(-40,40),vy:rn(-50,30),fi:.05,fo:.7})})}
/* ---- card effects; c = centre of the card, sc = its size against a normal board card */
function heal(c,{sc=1,rot=0,n=8}={}){const b={x:c.x,y:c.y};add({...b,s:S.disc,w:150,w1:250*sc,c:'#f6ffe4',core:.6,add:.2,life:190,fi:.1,fo:.35});add({...b,s:S.glow,w:300*sc,w1:360*sc,c:'#b6ff6a',core:.3,add:.4,life:420});
 add({...b,s:S.card,w:CW*sc*1.03,r:rot,c:'#7dff4a',add:.45,a:.7,life:620,d:130,fi:.05,fo:.7});add({...b,s:S.swirl,w:210*sc,w1:290*sc,r:20,r1:240,tilt:20,z:-20,c:'#d6ff8c',core:.7,life:430,d:110});
 many(n,i=>add({x:c.x+rn(-44,44)*sc*P.k(),y:c.y+rn(-10,70)*sc*P.k(),s:S.plus,w:rn(16,34),w1:rn(26,46),c:pk(['#5ce01c','#8bff4a','#46c814']),add:.12,life:rn(520,760),d:150+i*45,vy:rn(-130,-70),fi:.18,fo:.4,e:'l'}));
 bits(b,10,{s:S.spark,w:18,v:240,c:['#ffffff','#c9ff9a'],life:620,d:160,sx:40,sy:60})}
/* passive / equipment / perk: orange outline, white card, thick yellow swirls that fling outward and thin out */
function psv(c,{sc=1,rot=0,c1='#ffee2e',c2='#ffb21e'}={}){const b={x:c.x,y:c.y},z=rn(-30,30);add({...b,s:S.cardo,w:CW*sc*1.04,r:rot,c:c2,core:.2,add:.1,life:150,fo:.2});add({...b,s:S.card,w:CW*sc*1.02,r:rot,c:'#fffdf0',core:.4,add:.2,a:.92,life:330,d:70,fi:.25,fo:.65});
 add({...b,s:S.glow,w:230*sc,w1:320*sc,c:c1,core:.4,add:.35,a:.9,life:420,d:80});
 [[S.swirl,170,300,0,330,34,0,560],[S.swirl,150,330,150,520,58,40,620],[S.arcs,190,350,60,420,46,90,640],[S.swirl,220,380,240,560,66,170,620]].forEach(([s,w,w1,r,r1,t,d,l],i)=>add({...b,s,w:w*sc,w1:w1*sc,r,r1,tilt:t,z:z+i*37,c:i%2?c1:mix(c1,c2,.35),core:.32,add:.06,life:l,d:90+d,fi:.08,fo:.62}));
 bits(b,12,{s:S.spark,w:20,v:330,c:['#fff8b0',c1,'#ffffff'],life:720,d:260,sx:50,sy:60})}
/* power up: pink and yellow brush swirls with a halftone burst */
function buff(c,{sc=1}={}){const b={x:c.x,y:c.y};add({...b,s:S.glow,w:240*sc,w1:330*sc,c:'#ff8fa0',core:.2,add:.35,a:.85,life:460});add({...b,s:S.dots,w:200*sc,w1:360*sc,r:0,r1:18,c:'#ffd84a',add:.1,a:.8,life:480,d:60,fo:.7});
 many(4,i=>add({...b,s:i%2?S.arcs:S.swirl,w:(150+i*18)*sc,w1:(280+i*26)*sc,r:i*90,r1:i*90+320,tilt:28+i*11,z:i*48-60,c:i%2?'#ff6f91':'#ffe04a',core:.45,add:.2,life:540,d:40+i*45,fo:.6}));
 many(3,i=>add({x:c.x+(i-1)*30*sc*P.k(),y:c.y+30*P.k(),s:S.tri,w:26,w1:34,h:22,h1:30,c:'#ff5a7c',add:.15,life:520,d:140+i*70,vy:-150,fi:.15,fo:.45}));bits(b,12,{s:S.spark,w:20,v:320,c:['#ffe98a','#ff9db4','#ffffff'],life:640,d:120,sx:40,sy:50})}
/* barrier: icy crystals snap together over the card */
function shield(c,{sc=1,rot=0}={}){const b={x:c.x,y:c.y};add({...b,s:S.glow,w:220*sc,w1:310*sc,c:'#7eeaf6',core:.5,add:.4,life:420});add({...b,s:S.card,w:CW*sc*1.03,r:rot,c:'#c9fbff',core:.4,add:.25,a:.85,life:300,fo:.7});
 many(9,i=>{const a=i*40+rn(-12,12),q=a*Math.PI/180,d=rn(26,58)*sc*P.k();add({x:c.x+Math.cos(q)*d,y:c.y+Math.sin(q)*d*1.2,s:S.shard,w:30*sc,h:60*sc,w1:44*sc,h1:rn(110,150)*sc,r:a+90,c:pk(['#8ff0f7','#d8fdff','#5fd6ea']),core:.35,add:.15,a:.92,life:430,d:rn(0,90),fi:.15,fo:.5})});
 add({...b,s:S.cardo,w:CW*sc,w1:CW*sc*1.24,r:rot,c:'#a6f4ff',core:.6,life:420,d:200});bits(b,14,{s:S.tri,w:15,v:340,c:['#ffffff','#a5f3ff','#64d8ee'],life:620,d:200,sx:30,sy:40})}
/* a new card / unit appears: a bright card of light, rays from its top edge, crystal chips, an outline that grows away */
function summon(c,{sc=1,rot=0,col='#cfe0ff'}={}){const b={x:c.x,y:c.y},k=P.k();add({...b,s:S.glow,w:300*sc,w1:360*sc,c:col,core:.5,add:.45,life:520,fi:.08});add({...b,s:S.card,w:CW*sc*1.03,w1:CW*sc*1.08,r:rot,c:'#ffffff',add:.05,life:470,fi:.05,fo:.5});
 many(9,i=>{const a=-32+i*8+rn(-3,3);add({x:c.x+(i-4)*13*sc*k,y:c.y-(120+rn(0,30))*sc*k,s:S.ray,w:26,h:120*sc,h1:rn(170,260)*sc,r:a,c:'#eef6ff',core:.7,a:.7,add:.45,life:rn(180,330),d:rn(0,60),fi:.08,fo:.7})});
 add({...b,s:S.cardo,w:CW*sc,w1:CW*sc*1.3,r:rot,c:'#e2ecff',core:.6,life:520,d:260,fo:.7});many(12,()=>add({x:c.x+rn(-45,45)*sc*k,y:c.y+rn(-68,68)*sc*k,s:S.tri,w:rn(16,38),w1:6,r:rn(0,360),r1:rn(-120,480),c:pk(['#ffffff','#9fdcff','#c9c6ff']),add:.3,life:rn(420,720),d:rn(230,420),vy:rn(-60,10),fo:.6}));
 bits(b,10,{s:S.sq,w:9,v:260,c:['#ffffff','#bfe4ff'],life:700,d:330,sx:50,sy:70})}
/* damage lands (the number badge is drawn by the page) */
function hit(c,{col='#8feaf2',sc=1}={}){const b={x:c.x,y:c.y};add({...b,s:S.burst,w:60,w1:210*sc,r:rn(0,360),c:'#f3ffff',core:.8,add:.25,life:190,fo:.5});add({...b,s:S.glow,w:150*sc,w1:230*sc,c:col,core:.3,add:.4,a:.8,life:320});
 bits(b,9,{s:S.shard,w:9,h:32,v:560,c:['#ffffff',col],face:1,life:330});bits(b,8,{s:S.tri,w:13,v:360,c:['#ffffff',col,'#4fb9cc'],life:520})}
function ko(c,{sc=1}={}){const b={x:c.x,y:c.y};add({...b,s:S.card,w:CW*sc,c:'#e9fbff',core:.4,add:.2,life:260,fo:.8});many(7,()=>add({x:c.x+rn(-34,34)*P.k(),y:c.y+rn(-50,50)*P.k(),s:S.puff,w:70,w1:rn(120,170),r:rn(0,360),r1:rn(0,360),c:'#f3ead8',add:.05,a:.6,life:rn(420,640),vy:-40,fo:.8}));
 bits(b,22,{s:S.sq,w:15,v:360,c:['#ffffff','#bfeef6','#7fd4e2'],life:760,sx:44,sy:66,g:240})}
/* tap: a soft blue blob, then a thin ring that turns once, three small triangles */
function tap(x,y){const b={x,y,k:Math.max(.62,P.k()*.9)},sp=P.sp;P.sp=1;add({...b,s:S.disc,w:26,w1:66,c:'#7fa8ff',core:.2,add:.15,a:.72,life:240,fi:.05,fo:.8});add({...b,s:S.glow,w:40,w1:90,c:'#ffffff',core:1,life:170});
 add({...b,s:S.ring,w:44,w1:104,c:'#d8ecff',core:.7,add:.35,a:.9,life:360,d:40,fo:.75});add({...b,s:S.foam,w:52,w1:110,r:-60,r1:230,c:'#ffffff',add:.3,life:440,d:50,fo:.6});
 const r0=rn(0,360);many(3,i=>{const a=(r0+i*120)*Math.PI/180;add({...b,s:S.tri,w:8,w1:13,r:r0+i*120+90,c:'#e6f3ff',add:.3,life:420,d:50,vx:Math.cos(a)*230,vy:Math.sin(a)*230,drag:5,fo:.5})});P.sp=sp}
/* phase banner: a brush of light and drifting sparkles behind the lettering */
function phase(enemy){const k=P.k(),x=innerWidth/2,y=innerHeight*.47,c=enemy?'#ff7d8c':'#7ff0ec';add({x,y,s:S.beam,w:500,w1:1180,h:200,h1:330,c,core:.35,add:.5,a:.55,life:950,fi:.12,fo:.6});many(enemy?14:22,()=>add({x:x+rn(-330,330)*k,y:y+rn(-50,50)*k,s:pk([S.sq,S.spark,S.bub]),w:rn(8,24),w1:rn(4,12),r:rn(0,360),r1:rn(-90,450),c:pk(['#ffffff',c]),add:.45,a:.85,life:rn(500,1050),d:rn(0,300),vx:rn(-70,70),vy:rn(-46,10),fo:.6}))}
Object.assign(P,{add,bits,S,mix,cast,muzzle,impact,shot,heal,psv,buff,shield,summon,hit,ko,tap,phase,CW,rn,pick:pk,busy:()=>L.length,clear:()=>{L=[]},stats:()=>({n:L.length,res}),ok:()=>ready});
window.PFX=P})();
