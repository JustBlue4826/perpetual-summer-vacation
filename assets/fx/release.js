/* Hina's Limit Release (Dec 26 version, per Lily): a black and purple swirl is pulled INTO her card, a star flashes, and the
   big black and purple bolts (the ones from the first version) strike out over the board three times; one faint shockwave goes with the third.
   No small bolts around the card, no smoke, no white flash. The swirl is a small WebGL shader drawn at reduced size;
   the particles are comets that ride the same spiral. RELEASE.play(host, x, y, u, scale) - host: element to draw in, x/y: centre in px,
   u: card height in px, scale: .7 for the Wrath of Hell card. Lasts RELEASE.MS. */
window.RELEASE=(()=>{
const MS=3250,PULL=980,STAR=1000,WAVE=2080,STRIKE=[1300,1690,2080];   /* new bolts at these times: under 3 a second */
/* Order (Lily, Dec 26): swirl 0..PULL, a little four-pointed star at STAR as it closes, 300 ms later the first bolts, then the second,
   and the shockwave (WAVE) goes out together with the third. The bolts are drawn ahead of time (a few per frame, during the swirl) on their own canvases, and only
   switched on with the same kind of animation as the star, started together with it: drawing them on the frame they had to appear made
   them late by a different amount on every device. */
const FS=`precision highp float;uniform vec2 r,c;uniform float u,t,w,o;
float h(vec2 p){p=fract(p*vec2(123.34,456.21));p+=dot(p,p+45.32);return fract(p.x*p.y);}
float n(vec2 p){vec2 i=floor(p),f=fract(p);f=f*f*(3.-2.*f);return mix(mix(h(i),h(i+vec2(1,0)),f.x),mix(h(i+vec2(0,1)),h(i+vec2(1,1)),f.x),f.y);}
float fb(vec2 p){return n(p)*.55+n(p*2.1+7.)*.3+n(p*4.3+3.)*.15;}
void main(){vec2 p=(gl_FragCoord.xy-c)/u;float d=length(p);vec4 q=vec4(0.);
 if(o>0.){float L=log(d+.05),a=atan(p.y,p.x)+L*2.3+t*5.5;
  float m=fb(vec2(cos(a),sin(a))*1.8+vec2(L*1.5+t*3.4,L*.7+t*1.2)),f=fb(vec2(cos(a),sin(a))*5.2+vec2(L*4.+t*7.,3.));
  float s=.5+.5*sin(a*3.+m*4.6);                         /* three arms, frayed by noise */
  float ro=mix(3.7,.72,t*t*(3.-2.*t)),e=smoothstep(ro,ro*.3,d*(1.+(f-.5)*.5))*o;   /* its rim closes in on the card */
  float ink=smoothstep(.22,.72,s*.62+m*.55);
  vec3 k=mix(vec3(.035,.012,.075),vec3(.36,.11,.74),s*s*smoothstep(.3,.8,m)*1.25);
  k+=vec3(.62,.42,.95)*smoothstep(.86,1.,s)*smoothstep(.4,.75,f)*.55;            /* thin lilac threads on the crests */
  float al=e*mix(.2,.93,ink)*(.82+.18*f);q=vec4(k*al,al);}
 if(w>0.){float R=8.5*(1.-pow(1.-w,2.2)),g=.13+.34*w,x=(d-R)/g,f=pow(1.-w,1.5)*smoothstep(0.,.05,w);
  float ring=exp(-x*x)*.30*f,back=exp(-(x+1.9)*(x+1.9)*.45)*.20*f;                 /* a pale front, a darker trough behind it */
  q=q*(1.-back)+vec4(vec3(.05,.02,.10)*back,back);q=q*(1.-ring)+vec4(vec3(.80,.72,.98)*ring,ring);}
 gl_FragColor=q;}`;
let cv,gl,U;
function init(){if(cv)return gl;cv=document.createElement('canvas');gl=cv.getContext('webgl',{alpha:true,premultipliedAlpha:true,antialias:false,depth:false,powerPreference:'low-power'});if(!gl)return null;
 const sh=(t,s)=>{const x=gl.createShader(t);gl.shaderSource(x,s);gl.compileShader(x);return x},P=gl.createProgram();gl.attachShader(P,sh(gl.VERTEX_SHADER,'attribute vec2 p;void main(){gl_Position=vec4(p,0.,1.);}'));gl.attachShader(P,sh(gl.FRAGMENT_SHADER,FS));gl.linkProgram(P);if(!gl.getProgramParameter(P,gl.LINK_STATUS)){gl=null;return null}gl.useProgram(P);
 gl.bindBuffer(gl.ARRAY_BUFFER,gl.createBuffer());gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const a=gl.getAttribLocation(P,'p');gl.enableVertexAttribArray(a);gl.vertexAttribPointer(a,2,gl.FLOAT,false,0,0);
 U={};for(const k of ['r','c','u','t','w','o'])U[k]=gl.getUniformLocation(P,k);cv.addEventListener('webglcontextlost',e=>{e.preventDefault();cv=null;gl=null});return gl}
/* one glow sprite, tinted once per colour */
const GL={};function glow(c){if(GL[c])return GL[c];const s=document.createElement('canvas');s.width=s.height=64;const g=s.getContext('2d'),q=g.createRadialGradient(32,32,0,32,32,32);q.addColorStop(0,'#f3eaff');q.addColorStop(.16,c);q.addColorStop(.45,c+'66');q.addColorStop(1,c+'00');g.fillStyle=q;g.fillRect(0,0,64,64);return GL[c]=s}
/* the star: four thin spikes (the upright pair longer) with a soft violet glow, drawn once and animated on top of her card */
function star(host,x,y,u){const z=u*1.5,q=Math.min(2,devicePixelRatio||1),c=document.createElement('canvas');c.width=c.height=Math.round(z*q);c.style.cssText=`position:absolute;left:${x-z/2}px;top:${y-z/2}px;width:${z}px;height:${z}px;pointer-events:none`;
 const g=c.getContext('2d'),h=c.width/2;g.translate(h,h);const gl=g.createRadialGradient(0,0,0,0,0,h*.62);gl.addColorStop(0,'rgba(214,180,255,.7)');gl.addColorStop(.22,'rgba(160,90,248,.38)');gl.addColorStop(1,'rgba(120,50,230,0)');g.fillStyle=gl;g.fillRect(-h,-h,2*h,2*h);
 const sp=(v,w,k)=>{const e=k*.35;g.beginPath();g.moveTo(0,-v);[[1,-1],[1,1],[-1,1],[-1,-1]].forEach(([a,b],i)=>{if(i%2)/* side tip -> up/down tip */{g.quadraticCurveTo(a*w*.3,b*e,a*k,b*k);g.quadraticCurveTo(a*e,b*v*.3,0,b*v)}else{g.quadraticCurveTo(a*e,b*v*.3,a*k,b*k);g.quadraticCurveTo(a*w*.3,b*e,a*w,0)}});g.fill()};
 g.shadowColor='#8b3cf5';g.shadowBlur=h*.13;g.fillStyle='#c79bff';sp(h*.97,h*.68,h*.085);g.shadowBlur=0;g.fillStyle='#f6efff';sp(h*.86,h*.57,h*.055);
 host.appendChild(c);c.animate([{transform:'rotate(-14deg) scale(.1)',opacity:0},{transform:'rotate(0deg) scale(1)',opacity:1,offset:.24},{transform:'rotate(5deg) scale(.88)',opacity:.95,offset:.55},{transform:'rotate(16deg) scale(.12)',opacity:0}],{duration:300,delay:STAR,easing:'ease-out',fill:'both'});return c}
const R=(a,b)=>a+Math.random()*(b-a),COL=['#b27bff','#8e45f2','#d3adff','#6d2be0'];
function play(host,x,y,u,sc=1){u*=sc;const W=innerWidth,H=innerHeight,dpr=Math.min(1.5,devicePixelRatio||1),k2=Math.min(.6,820/W);
 const G=init();if(G){cv.width=Math.round(W*k2);cv.height=Math.round(H*k2);cv.style.cssText='position:absolute;inset:0;width:100%;height:100%';host.prepend(cv);G.viewport(0,0,cv.width,cv.height)}
 const c2=document.createElement('canvas');c2.width=W*dpr;c2.height=H*dpr;c2.style.cssText='position:absolute;inset:0;width:100%;height:100%';host.appendChild(c2);const g=c2.getContext('2d');g.scale(dpr,dpr);
 /* comets: start far out, spiral in, faster and thinner near the card */
 const A=[];for(let i=0;i<84;i++){const r=R(1.5,4.6);A.push({a:R(0,6.283),r,d:R(0,430),l:R(430,620)+r*30,s:R(1.7,2.7),w:R(.012,.034)*u*(Math.random()<.2?1.7:1),c:COL[i%4]})}
 /* embers let go by the shockwave: slow, turning petals of light with a dark heart */
 const E=[];for(let i=0;i<30;i++){const a=R(0,6.283),v=R(.7,2.6);E.push({a,v,d:R(0,120),l:R(620,1050),z:R(.055,.12)*u,r:R(0,6.283),q:R(-3,3),c:COL[i%4],b:R(-.7,.7)})}
 const pos=(p,q)=>{const e=q*q*(1.6-.6*q),r=p.r*(1-e)+.06;return[Math.cos(p.a-Math.log(r/p.r)*p.s)*r*u+x,Math.sin(p.a-Math.log(r/p.r)*p.s)*r*u+y]};
 /* one bolt: a kinked, tapering path with forks; black core, purple rim and glow */
 const L=Math.hypot(W,H)*sc,Q=Math.min(W,H)/700*(.4+.6*sc);
 function bolt(x,y,a,len,w,depth,out){const pts=[[x,y]],n=Math.max(5,Math.round(len/(28*Q)));
  for(let i=1;i<=n;i++){const g=a+R(-.75,.75)*(i%3?1:.4),st=len/n*R(.6,1.4);x+=Math.cos(g)*st;y+=Math.sin(g)*st;pts.push([x,y])}
  out.push({pts,w,j:pts.map(()=>R(.8,1.25)),white:Math.random()<.15});if(depth<2){const f=depth?1+(Math.random()<.5):2+Math.floor(R(0,3));for(let k=0;k<f;k++){const i=1+Math.floor(R(1,pts.length-2)),p=pts[i],q=pts[i+1]||p,ba=Math.atan2(q[1]-p[1],q[0]-p[0])+(Math.random()<.5?-1:1)*R(.4,1.1);
   bolt(p[0],p[1],ba,len*R(.18,.42)*(1-i/pts.length*.5),w*R(.35,.6)*(1-i/pts.length*.6),depth+1,out)}}return out}
 function shape(g,b,scale){const P=b.pts,n=P.length,l=[],m=[];for(let i=0;i<n;i++){const a=P[Math.max(0,i-1)],c=P[Math.min(n-1,i+1)];let nx=-(c[1]-a[1]),ny=c[0]-a[0];const d=Math.hypot(nx,ny)||1,t=i/(n-1),w=(b.w*Math.pow(1-t,.8)+.6)*scale*(i&&i<n-1?b.j[i]:1)/d;l.push([P[i][0]+nx*w,P[i][1]+ny*w]);m.push([P[i][0]-nx*w,P[i][1]-ny*w])}
  g.beginPath();g.moveTo(l[0][0],l[0][1]);l.forEach(p=>g.lineTo(p[0],p[1]));for(let i=n-1;i>=0;i--)g.lineTo(m[i][0],m[i][1]);g.closePath()}
 function strike(){const o=[],m=Math.round(R(9,13));for(let i=0;i<m;i++){const a=i/m*Math.PI*2+R(-.25,.25);bolt(x+Math.cos(a)*10,y+Math.sin(a)*10,a,L*R(.3,.62),R(5,11)*Q,0,o)}return o}
 function drawBolt(g,b){const al=.92;shape(g,b,1.6);g.globalAlpha=al*.16;g.strokeStyle='#8a2bff';g.lineWidth=34*Q;g.stroke();g.globalAlpha=al*.3;g.lineWidth=17*Q;g.stroke();g.globalAlpha=al*.7;g.strokeStyle='#a862f5';g.lineWidth=6*Q;g.stroke();
   g.globalAlpha=al;g.fillStyle='#cfa6f7';shape(g,b,1.75);g.fill();g.fillStyle=b.white?'#e6d8fb':'#0b0018';shape(g,b,b.white?.9:1.15);g.fill()}
 /* .002 instead of 0: invisible, but the browser keeps the picture ready to show */
 const bd=Math.min(dpr,2200/W),ST=STRIKE.map((at,h)=>{const c=document.createElement('canvas');c.width=Math.round(W*bd);c.height=Math.round(H*bd);c.style.cssText='position:absolute;inset:0;width:100%;height:100%;opacity:.002;will-change:opacity';host.insertBefore(c,c2);
  const k=c.getContext('2d');k.scale(c.width/W,c.height/H);k.lineJoin='round';const d=h===2?580:450,up=h?40:0;
  c.animate([{opacity:up?.002:1,offset:0},...(up?[{opacity:1,offset:up/d}]:[]),{opacity:1,offset:150/d},{opacity:0,offset:1}],{duration:d,delay:at,fill:'forwards'});return{at,g:k,o:strike(),i:0}});
 const ready=t=>{let n=5;for(const s of ST)while(s.i<s.o.length&&(n>0||t>s.at-90)){drawBolt(s.g,s.o[s.i++]);n--}};
 const clk=star(host.parentNode||host,x,y,u).getAnimations()[0];
 let T0=performance.now();clk.ready.then(()=>{T0=performance.now()-(+clk.currentTime||0)}).catch(()=>{});   /* same start for the swirl and the star */
 function draw(now){const t=now-T0;if(t>=MS||!host.isConnected){if(cv&&cv.parentNode)cv.remove();return}
  if(G&&gl){const q=Math.min(1,t/PULL),w=(t-WAVE)/1110;G.uniform2f(U.r,cv.width,cv.height);G.uniform2f(U.c,x*k2,cv.height-y*k2);G.uniform1f(U.u,u*k2);G.uniform1f(U.t,q+Math.max(0,t-PULL)/900);G.uniform1f(U.w,w>=1?0:Math.max(0,w));G.uniform1f(U.o,Math.min(1,t/200)*Math.max(0,1-Math.max(0,t-PULL+60)/190));G.drawArrays(G.TRIANGLES,0,3)}
  g.clearRect(0,0,W,H);ready(t);
  g.globalCompositeOperation='lighter';
  for(const p of A){const q=(t-p.d)/p.l;if(q<=0||q>=1)continue;const al=Math.min(1,q*4)*Math.min(1,(1-q)*5)*.8,N=9,P=[];for(let i=0;i<=N;i++)P.push(pos(p,Math.max(0,q-i*.017)));
   const wd=p.w*(1-.45*q),l=[],m=[];for(let i=0;i<=N;i++){const a=P[Math.max(0,i-1)],b=P[Math.min(N,i+1)];let nx=-(b[1]-a[1]),ny=b[0]-a[0];const d=Math.hypot(nx,ny)||1,f=wd*Math.pow(1-i/N,1.2)*(i?1:.5);l.push([P[i][0]+nx/d*f,P[i][1]+ny/d*f]);m.push([P[i][0]-nx/d*f,P[i][1]-ny/d*f])}
   const gr=g.createLinearGradient(P[0][0],P[0][1],P[N][0],P[N][1]);gr.addColorStop(0,'#e6d3ff');gr.addColorStop(.3,p.c);gr.addColorStop(1,p.c+'00');g.globalAlpha=al;g.fillStyle=gr;g.beginPath();g.moveTo(...l[0]);for(const v of l)g.lineTo(...v);for(let i=N;i>=0;i--)g.lineTo(...m[i]);g.closePath();g.fill();
   const z=wd*7;g.globalAlpha=al*.6;g.drawImage(glow(p.c),P[0][0]-z/2,P[0][1]-z/2,z,z)}
  for(const p of E){const s=t-WAVE-p.d;if(s<=0||s>=p.l)continue;const q=s/p.l,e=1-Math.pow(1-q,2.4),r=(.35+p.v*e)*u,a=p.a+p.b*e,X=x+Math.cos(a)*r,Y=y+Math.sin(a)*r-q*q*.35*u,al=Math.min(1,q*8)*Math.pow(1-q,1.3),z=p.z*(1-.4*q);
   g.globalCompositeOperation='lighter';g.globalAlpha=al*.5;const y2=z*4.4;g.drawImage(glow(p.c),X-y2/2,Y-y2/2,y2,y2);
   g.save();g.translate(X,Y);g.rotate(p.r+p.q*q);g.scale(1,.35+.65*Math.abs(Math.cos(p.r+q*6)));const leaf=k=>{g.beginPath();g.moveTo(0,-z*k);g.quadraticCurveTo(z*.62*k,0,0,z*k);g.quadraticCurveTo(-z*.62*k,0,0,-z*k);g.fill()};g.globalAlpha=al;g.fillStyle=p.c;leaf(1);g.globalCompositeOperation='source-over';g.globalAlpha=al*.8;g.fillStyle='#1a0733';leaf(.5);g.restore()}
  g.globalAlpha=1;requestAnimationFrame(draw)}
 requestAnimationFrame(draw)}
return{play,MS,PULL,STAR,WAVE}})();
