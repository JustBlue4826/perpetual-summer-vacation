"""python tools/run_sim.py duels|runs N '{"lv":["expert","regular"],"stats":"now"}' out.json   (see tools/sim.js; no server needed)"""
import asyncio,json,sys,os,time
from playwright.async_api import async_playwright
ROOT=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
def page_html():
  s=open(ROOT+'/index.html',encoding='utf8').read()
  def r(a,b):
    nonlocal s
    assert s.count(a)==1,(s.count(a),a);s=s.replace(a,b)
  # nothing is drawn or saved, and timers fire at once
  r('function render(){if(BOTSIM)return;','function render(){return;')
  r('function toast(t){','function toast(t){return;');r("const saveMeta=()=>{","const saveMeta=()=>{return;")
  r("function modal(","function modal(){return}function modal_0(")
  r('function duelEnd(w){','function duelEnd(w){return;');r('function winScreen(R,p){','function winScreen(R,p){return;')
  # the simulated player knows that a Palm Tree / Coconut only needs a scratch (a duel bot never meets one)
  r("q+XP.un+Math.min(u.hp,u.max*1.7,30)*XP.hp+","q+(u.id==='palm'?(u.hp<u.max?0:90):u.id==='coconut'?(u.hp<u.max?0:14):XP.un+Math.min(u.hp,u.max*1.7,30)*XP.hp)+")
  # switches for the original's rules (tools/sim.js sets them)
  r("const ichSub=()=>{","const ichSub=()=>{if(window.__ORIG)return[0,5];")
  r("const swFree=(S,i)=>","const swFree=(S,i)=>window.__ORIG?null:")
  r("function shield(u,v){","function shield(u,v){if(window.__SS)v=window.__SS(v);")
  r("function heal(u,v){","function heal(u,v){if(window.__HS)v=window.__HS(v);")
  r("window.__T={winScreen,","window.__X={META,cpuTeam:l=>{DUEL={lv:l,cpu:true,bans:[[],[]],p:[null,null]};const d=cpuDeck();DUEL=null;return d},NEW_S,NEW_P,RECRUIT_S,RECRUIT_P,mkCard,summon,DUEL_ROSTER,shuffle,has,shield,buff,switchRandom,hitRnd,gen,draw,baseK,rmLim,clearUp:()=>{for(const k in CDUP)delete CDUP[k]},setPerks:p=>{META.perks=p||{};META.perkOn=true;META.pam=0},drop:()=>{RUN=null;OV=null;B=null}};window.__T={winScreen,")
  return s
FASTT="""window.__FAST=1;(()=>{const c=new MessageChannel(),q=[];let n=0;c.port1.onmessage=()=>{const f=q.shift();if(f)f()};const st=window.setTimeout;
 window.setTimeout=(f,d,...a)=>{if(d>5000)return st(f,d,...a);q.push(()=>f(...a));c.port2.postMessage(0);return ++n};window.setInterval=()=>0})();"""
async def main():
  kind,n,o,out=sys.argv[1],int(sys.argv[2]),sys.argv[3] if len(sys.argv)>3 else '{}',sys.argv[4] if len(sys.argv)>4 else '/tmp/sim.json'
  h=page_html();t0=time.time();R=[]
  rate=os.environ.get('CARDRATE')
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page();pg.set_default_timeout(0)
    er=[];pg.on('pageerror',lambda e:er.append(str(e)[:200]))
    async def rt(r):
      if r.request.url=='http://sim.local/':await r.fulfill(body=h,content_type='text/html')
      elif r.request.url.startswith('http://sim.local/') and r.request.url.split('?')[0].endswith('.js') and os.path.exists(ROOT+r.request.url.split('?')[0][16:]) and 'sw.js' not in r.request.url:await r.fulfill(path=ROOT+r.request.url.split('?')[0][16:])
      else:await r.abort()
    await pg.route('**/*',rt);await pg.add_init_script(FASTT+('window.__CARDRATE='+open(rate).read()+';' if rate else ''))
    await pg.goto('http://sim.local/');await pg.wait_for_timeout(500);await pg.add_script_tag(path=ROOT+'/tools/sim.js')
    if er:print('page errors at start',er)
    step=25 if kind=='duels' else 5
    while len(R)<n:
      R+=await pg.evaluate(f"window.{'__simDuels' if kind=='duels' else '__simRuns'}({min(step,n-len(R))},{o})");json.dump(R,open(out,'w'))
    await b.close()
  bad=[x for x in R if 'err' in x];print(kind,len(R),'errors',len(bad),bad[0]['err'] if bad else '','page errors',len(er),er[:2],round(time.time()-t0,1),'s')
if __name__=='__main__':asyncio.run(main())
