import sys,asyncio,json
from playwright.async_api import async_playwright
URL='http://127.0.0.1:8123/index.html'
RUNS=int(sys.argv[1]) if len(sys.argv)>1 else 3
FAST=sys.argv[2]!='slow' if len(sys.argv)>2 else True
GOD=len(sys.argv)>4 and sys.argv[4]=='god'
MAXSTEPS=int(sys.argv[3]) if len(sys.argv)>3 else 40000
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox'])
    pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[]
    pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
    pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    await pg.add_init_script(('window.__FAST=1;' if FAST else '')+('window.__botGod=1;' if GOD else '')+open(''+__import__('os').path.join(__import__('os').path.dirname(__file__),'bot.js')+'').read())
    await pg.goto(URL);await pg.evaluate('localStorage.clear()');import os
    if os.environ.get('PERKS'):await pg.evaluate('''(()=>{const p={};__T.PERKS.forEach(x=>p[x.k]=1);localStorage.setItem('acnsv2_meta',JSON.stringify({pam:0,v:3,perks:p}));localStorage.setItem('acnsv2_spd','2')})()''')
    await pg.reload();await pg.wait_for_timeout(300)
    last={};stuck=0;hist=[]
    for i in range(MAXSTEPS):
      r=await pg.evaluate('window.__botStep()')
      hist.append(r);hist=hist[-30:]
      runs=await pg.evaluate('window.__runs||0')
      if runs>RUNS:break
      if r in('wait','modal-stuck','map-stuck','rest-stuck') or r.startswith('ov-stuck') or r.startswith('screen'):
        stuck+=1
        await pg.wait_for_timeout(5 if FAST else 60)
        if stuck>(400 if FAST else 300):
          print('STUCK',r,hist[-10:]);await pg.screenshot(path='stuck.png');break
      else: stuck=0
      if errs:print('ERR at step',i,errs[:5],hist[-12:]);break
    st=await pg.evaluate('({runs:window.__runs,n:window.__botN,fl:__T.RUN&&__T.RUN.fl,node:__T.RUN&&__T.RUN.node,meta:localStorage.getItem("acnsv2_meta")})')
    print('done',st,'errors',len(errs))
    await b.close()
asyncio.run(main())
