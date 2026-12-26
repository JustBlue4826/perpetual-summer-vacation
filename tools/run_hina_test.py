"""Hina's Limit Release balance test: python tools/run_hina_test.py PORT [matches=30] [seed=1] [noLR|late|lateNoLR|card|cardNoLR]
Serve the game on PORT first (python -m http.server PORT). Same seed = same teams, decks and seats."""
import asyncio,json,sys,os
from playwright.async_api import async_playwright
PORT=sys.argv[1];N=int(sys.argv[2]) if len(sys.argv)>2 else 30;SEED=int(sys.argv[3]) if len(sys.argv)>3 else 1;ONLY=sys.argv[4] if len(sys.argv)>4 else ''
D=os.path.dirname(os.path.abspath(__file__))
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page();pg.set_default_timeout(0)
    await pg.add_init_script('window.__FAST=1');await pg.goto(f'http://127.0.0.1:{PORT}/index.html');await pg.wait_for_timeout(400)
    for f in('duelsim.js','hina_test.js'):await pg.add_script_tag(path=f'{D}/{f}')
    r=await pg.evaluate(f"window.__hinaTest({N},{SEED},'{ONLY}')");await b.close()
  er=[x for x in r if 'err' in x];r=[x for x in r if 'err' not in x];w=[x['win']==1 for x in r];u=[x for x in r if x['lr']];pu=sum(x['exLR'] for x in u)
  avg=lambda v:round(sum(v)/max(1,len(v)),1)
  print(json.dumps(dict(matches=len(r),wins=sum(w),winrate=round(100*sum(w)/max(1,len(w)),1),unfinished=sum(x['win']<0 for x in r),released_in=len(u),winrate_when_released=round(100*sum(x['win']==1 for x in u)/max(1,len(u)),1),released_on_turn=avg([x['lrPh'] for x in u]),damage_per_released_turn=round(sum(x['dmgLR'] for x in u)/max(1,pu),1),released_turns=round(pu/max(1,len(u)),1),avg_phases=avg([x['phases'] for x in r]),errors=len(er))))
  if er:print(er[0])
  json.dump(r,open(f'/tmp/hina_{PORT}_{SEED}{ONLY}.json','w'))
asyncio.run(main())
