import asyncio,json,sys
from playwright.async_api import async_playwright
N=int(sys.argv[1]); OPTS=sys.argv[2] if len(sys.argv)>2 else '{}'; OUT=sys.argv[3] if len(sys.argv)>3 else '/tmp/sim.json'
async def main():
  async with async_playwright() as p:
    b=await p.chromium.launch(args=['--no-sandbox']);pg=await b.new_page()
    await pg.add_init_script('window.__FAST=1')
    await pg.route('**/fonts.googleapis.com/**',lambda r:r.abort())
    await pg.goto('http://127.0.0.1:8123/index.html');await pg.wait_for_timeout(500)
    await pg.add_script_tag(path='tools/duelsim.js')
    pg.set_default_timeout(0)
    r=await pg.evaluate(f"window.__duelSim({N},{OPTS})")
    json.dump(r,open(OUT,'w'));print(json.dumps({k:r[k] for k in r if k in('games','draws','p1','len','err','lastErr','fixedWins')}))
    await b.close()
asyncio.run(main())
