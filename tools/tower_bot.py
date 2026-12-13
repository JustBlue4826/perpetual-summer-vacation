import sys,asyncio,os
from playwright.async_api import async_playwright
FLOORS=int(sys.argv[1]) if len(sys.argv)>1 else 4
CLIMBS=int(sys.argv[2]) if len(sys.argv)>2 else 2
GOD=len(sys.argv)>3 and sys.argv[3]=='god'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(executable_path='/usr/bin/google-chrome',args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)))
    pg.on('console',lambda m:errs.append('CONSOLE '+m.text) if m.type=='error' and 'Failed to load resource' not in m.text else None)
    await pg.add_init_script('window.__FAST=1;window.__botTower=%d;'%FLOORS+('window.__botGod=1;' if GOD else '')+open(__import__('os').path.join(__import__('os').path.dirname(__file__),'bot.js')).read())
    await pg.goto('http://127.0.0.1:8123/index.html');await pg.evaluate('localStorage.clear()');await pg.reload();await pg.wait_for_timeout(300)
    hist=[];stuck=0;seen=set()
    for i in range(60000):
      mt=await pg.evaluate("(document.querySelector('#modal').innerText||'').slice(0,200)")
      r=await pg.evaluate('window.__botStep()');hist.append(r);hist=hist[-25:]
      if 'click title' in r:print('MODAL',mt.replace(chr(10),' | '),await pg.evaluate('JSON.stringify(__T.B&&__T.B.sides.map(s=>s.units.map(u=>u.id+":"+u.hp)))'))
      if r.startswith('click tw') or r.startswith('tw') or r in('end climb','buffs'):seen.add(r.split(':')[0])
      rn=await pg.evaluate("(window.__runs||0)")
      if rn!=getattr(main,"rn",0):main.rn=rn;print("TITLE",rn,hist[-6:])
      if rn>CLIMBS:break
      if r in('wait','modal-stuck','map-stuck','deck-stuck') or r.startswith('ov-stuck') or r.startswith('screen'):
        stuck+=1;await pg.wait_for_timeout(5)
        if stuck>400:print('STUCK',r,hist[-10:]);await pg.screenshot(path='/tmp/stuck.png');break
      else:stuck=0
      if errs:print('ERR',i,errs[:4],hist[-15:]);break
    st=await pg.evaluate('({climbs:window.__runs,top:window.__twTop,meta:JSON.parse(localStorage.getItem("acnsv2_meta")).tower,pam:JSON.parse(localStorage.getItem("acnsv2_meta")).pam,tw:localStorage.getItem("acnsv2_tower")&&JSON.parse(localStorage.getItem("acnsv2_tower")).tw})')
    print('steps',i,'state',st);print('seen',sorted(seen));print('errors',errs)
    await b.close()
asyncio.run(main())
