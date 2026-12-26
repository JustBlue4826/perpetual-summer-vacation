# Random duel bot. Start a server in the game folder (python -m http.server 8123), then: python tools/duel_bot.py 10 [silly|regular|expert = against the Computer]
import asyncio,sys,os
from playwright.async_api import async_playwright
N=int(sys.argv[1]) if len(sys.argv)>1 else 5
JS=r'''
window.__duelStep=function(){const T=__T,A=T.A,B=T.B;const vis=el=>el&&el.offsetParent!==null&&!el.disabled;const all=s=>[...document.querySelectorAll(s)].filter(vis);
 const pick=a=>a[Math.floor(Math.random()*a.length)];
 const mod=document.querySelector('#modal .ov');if(mod){const b=all('#modal [data-act="title"],#modal [data-act="close"]');if(b.length){b[0].click();return 'modal'}return 'modal-stuck'}
 const scr=T.SCREEN;
 if(scr==='title'){window.__duels=(window.__duels||0)+1;if(window.__cpuLv){A.duelgo(window.__cpuLv);return 'cpu'}A.duel();return 'duel'}
 if(scr==='duel'){const D=document.querySelectorAll('.bnu:not(.out)');const bn=all('[data-act="banconf"]');if(bn.length){bn.forEach(b=>{if(!b.classList.contains('y'))b.click()});return 'conf'}
  A.bansel(pick([...D]).dataset.arg);A.banok();return 'ban'}
 if(scr==='deckedit'){if(document.querySelector('.pass')){A.dkgate();return 'gate'}
  const ed=T.DK.ed;
  if(Math.random()<.6&&T.META.decks&&T.META.decks.length){A.dkload();const t=all('.dkt:not(.add)');if(t.length){t[Math.floor(Math.random()*t.length)].click()}else A.dkback();return 'load'}
  // random team
  A.dktab('st');let tries=0;while(ed.st.length<1+Math.floor(Math.random()*4)&&tries++<20){const u=pick(all('.dku.pl:not(.lock):not(.in)'));if(u&&!T.UN[u.dataset.arg.slice(2)].sp)A.dkadd(u.dataset.arg)}
  if(Math.random()<.7){const u=pick(all('.dku.pl:not(.lock):not(.in)').filter(x=>T.UN[x.dataset.arg.slice(2)].sp));if(u)A.dkadd(u.dataset.arg)}
  A.dktab('cd');const n=Math.floor(Math.random()*12);for(let i=0;i<n;i++){const c=pick(all('.dkc.pl:not(.lock):not(.max)'));if(c)A.dkadd(c.dataset.arg)}
  // fix club problems
  const bad=all('.dkc.bad');bad.forEach(()=>{const b=all('.dkc.bad')[0];if(b)A.dkrm(b.dataset.arg)});
  if(Math.random()<.2)A.dksaveas();
  const r=all('[data-act="dkready"]');if(r.length){r[0].click();return 'ready'}return 'build-notready '+document.querySelector('.dkst').textContent}
 if(scr==='battle'){if(!B||B.sides.length<2)return 'wait';if(B.over)return 'over';if(B.busy||B.sides[B.act].bot)return 'wait';
  if(document.querySelector('.pass')){A.pass();return 'pass'}
  const S=B.sides[B.act];if(window.__bs++>80){window.__bs=0;A.end();return 'end'}
  const tg=all('.stage .tg');if(tg.length){pick(tg).click();const c=all('[data-act="primary"]')[0];if(c)c.click();return 'target'}
  const r=Math.random();
  if(B.sides[B.act].mull&&r<.05){A.mull();return 'mull'}
  if(r<.55&&S.hand.length){const i=Math.floor(Math.random()*S.hand.length);A.card(i);const p=all('[data-act="primary"]')[0];if(p)p.click();if(!all('.stage .tg').length)A.cancel();return 'card'}
  if(r<.7&&S.units.length>1&&S.cost>=1){const u=pick(S.units.slice(1));A.unit(u.uid);const p=all('[data-act="primary"]')[0];if(p)p.click();A.cancel();return 'swap'}
  if(r<.8&&S.specials.length){const s=pick(S.specials);A.spsel(s.uid);const p=all('[data-act="primary"]')[0];if(p)p.click();A.cancel();return 'sp'}
  if(r<.92&&S.units[0]){A.unit(S.units[0].uid);const p=all('[data-act="primary"]')[0];if(p)p.click();if(!all('.stage .tg').length)A.cancel();return 'ex'}
  window.__bs=0;A.end();return 'end'}
 return 'screen '+scr};window.__bs=0;'''
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(**({'executable_path':os.environ['CHROME']} if os.environ.get('CHROME') else {}),args=['--no-sandbox']);pg=await b.new_page(viewport={'width':1280,'height':720})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)))
    await pg.add_init_script('window.__FAST=1;'+(f"window.__cpuLv='{sys.argv[2]}';" if len(sys.argv)>2 else '')+JS)
    await pg.goto('http://127.0.0.1:'+os.environ.get('PORT','8123')+'/index.html');await pg.evaluate('localStorage.clear()');await pg.reload();await pg.wait_for_timeout(400)
    last={};steps=0;finished=0;stuck=0;prev=None
    while finished<N and steps<20000:
      r=await pg.evaluate('__duelStep()');steps+=1
      if r==prev and r.startswith('build-notready'): stuck+=1
      prev=r
      if r=='over':
        finished+=1;await pg.wait_for_timeout(900)
      await pg.wait_for_timeout(5 if r!='wait' else 60)
      last[r.split(' ')[0]]=last.get(r.split(' ')[0],0)+1
    print('duels finished',finished,'steps',steps,'stuck',stuck,last)
    print('decks',await pg.evaluate("(__T.META.decks||[]).map(d=>d.name+':'+d.used).join(', ')"))
    print('errors',errs[:5],len(errs));await b.close()
asyncio.run(main())
