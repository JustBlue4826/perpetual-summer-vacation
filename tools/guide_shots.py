"""Makes the Play Guide pictures (assets/guide/*.webp) from the game itself: puts it into each state, takes a screenshot,
darkens it and leaves the parts the page talks about bright. Run it again after a visual change:
    python -m http.server 8123 --bind 127.0.0.1     (in the game folder)
    python tools/guide_shots.py [page ...]          (needs playwright, opencv-python-headless, numpy, pillow)
"""
import asyncio, os, sys
import numpy as np, cv2
from PIL import Image
from playwright.async_api import async_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, 'assets', 'guide'); os.makedirs(OUT, exist_ok=True)
TEAM = "{const R=__T.RUN,U=__T.UN;R.st=['ichika','hasumi','mika','azusa'].map(id=>({id,hp:U[id].hp,max:U[id].hp}));R.sp=['shizuko','hifumi'];R.deck=['heat','heat','castle','fan','dart','leisure','ammo','cheer','lunch','rapid','trendy','sandals'].filter(k=>__T.CD[k])}"
RUN = "__T.A.newRunGo();" + TEAM
ON_MAP = RUN + "{const R=__T.RUN;R.node=2;const M=R.map;M.cols[0]=['battle'];M.cols[1]=['event','battle'];M.cols[2]=['battle','event','rest'];M.cols[3]=['battle','rest'];M.edges[0]=[[0,1]];M.edges[1]=[[0,1],[1,2]];M.edges[2]=[[0],[0,1],[1]];M.edges[3]=[M.cols[4].map((_,i)=>i),M.cols[4].map((_,i)=>i)];R.path=[0,0];"
MAP = ON_MAP + "__T.render()}"
MAP3 = ON_MAP.replace("M.edges[1]=[[0,1],[1,2]]", "M.edges[1]=[[0,1,2],[1,2]]") + "__T.render()}"
FIGHT = RUN + "{const R=__T.RUN;R.fight={type:'battle',enc:{n:'Slightly Scared Thugs',u:['skvic','skstub','skvic'],sp:['spturret'],fx:['humid']}};R.pre=JSON.stringify(R.st);__T.beginRunBattle()}"
STEP = "(k=>{const B=__T.B;if(!B||__T.SCREEN!=='battle'||B.dealing||B.sfx)return 0;if(B.opening){if(k==='open')return 1;__T.A.ohStart();return 0}if(B.pickFront){if(k==='front')return 1;__T.A.pickfront(B.sides[0].units[0].uid);return 0}return !B.busy?1:0})"
def hand(ks="'heat','castle','fan','dart'", c=4): return "{const S=__T.B.sides[0];S.hand=[%s].map(k=>__T.mkCard(k));S.hand.forEach(c=>S.seen.add(c.id));S.cost=%d;S.max=%d;__T.render()}" % (ks, c, max(c, 4))
C = "document.querySelectorAll('.hand .hc')[%d].click();"
ME = "document.querySelectorAll('.bu:not(.en)')[%d].click();"
RW = MAP + "__T.RUN.rw={tot:3,left:3,rr:3,rrMax:3,opts:['trendy','fan','leisure'],sel:%s,type:'battle'};__T.rewardScreen();"
EV = MAP + "__T.RUN.ev={k:'%s',cards:['cheer','lunch'],st:'offer'};"
# page: (setup, battle?, once the battle stands, what stays bright; [] = everything)
P = {
 'title': (MAP + "__T.A.title();", 0, "", ['.tbt.new', '.tbt.cont']),
 'diff': (MAP + "__T.A.mapset();", 0, "", ['.dfs']),
 'perks': ("__T.META.pam=240;__T.META.perks={ti1:1,bi1:1,dmg1:1,hp1:1,sh1:1};__T.A.perks();", 0, "", []),
 'map': (MAP3, 0, "", ['.mn.av']),
 'legend': (MAP3, 0, "", ['.mleg', '.mn.av']),
 'reward': (RW % 0, 0, "", ['.rwc', '.ovp', '.ovs .obb.y']),
 'reroll': (RW % 'null', 0, "", ['.rrb', '.ovs .obb:not(.y)']),
 'event': (EV % 'hina' + "__T.setOV({t:'event',sel:'u',info:null});", 0, "", ['.rwc']),
 'place': (EV % 'hina' + "__T.setOV({t:'place',sel:2,info:null});", 0, "", ['.plc', '.plnew', '.plt']),
 'rest': (MAP + "__T.RUN.st[1].hp=2;__T.RUN.st[3].hp=0;__T.RUN.rest={who:'hasumi'};__T.setOV({t:'rest'});", 0, "", ['.ro']),
 'cards': (MAP + "__T.A.mycards();", 0, "", ['.mcp']),
 'settle': (MAP3, 0, "", ['[data-act="mapsettle"]']),
 'board': (FIGHT, 1, hand(), ['.bu.en', '.bu:not(.en)']),
 'open': (FIGHT, 'open', "", ['.ohc', '.ohb']),
 'front': (FIGHT, 'front', "document.querySelectorAll('[data-act=pfsel]')[1].click();", ['.pfr .bu', '.pf .pill', '.pf .pbtn']),
 'cost': (FIGHT, 1, hand(), ['.cn', '.cbar']),
 'use': (FIGHT, 1, hand() + C % 0, ['.hc.sel', '.dp', '.pbtn']),
 'target': (FIGHT, 1, hand() + C % 2 + "__T.A.use();" + ME % 1, ['.bu:not(.en)', '.pill', '.pbtn']),
 'lack': (FIGHT, 1, hand("'heat','castle','trendy','dart'", 2) + C % 2, ['.hc.sel', '.cn', '.clk', '.cbar']),
 'ex': (FIGHT, 1, hand() + ME % 0, ['.bu.on', '.dp', '.pbtn']),
 'swap': (FIGHT, 1, hand() + ME % 2, ['.bu.on', '.bu.f:not(.en)', '.pbtn']),
 'sp': (FIGHT, 1, hand() + "__T.B.sides[0].specials[0].cd=0;__T.B.sides[0].specials[1].cd=2;__T.render();", ['.ss.mys']),
 'tags': (FIGHT, 1, "{const U=__T.B.sides[0].units;U[0].sh=3;U[0].pow+=2;U[1].pow+=1;U[1].eq.push({k:'fan',dur:2});U[2].sh=1}" + hand(), ['.bu:not(.en)', '.bu:not(.en) .pb', '.bu:not(.en) .eqr i']),
 'enemy': (FIGHT, 1, hand() + "document.querySelector('.bu.en').click();", ['.bu.en.f', '.dp', '.dp.r', '.itn']),
 'fx': (FIGHT, 1, hand() + "document.querySelector('.ef,.efx,[data-arg=\"e:humid\"]').click();", ['[data-arg="e:humid"]', '.dp']),
 'duel': ("__T.A.duel();", 0, "", []),
 'keys': (RW % 1, 0, "", ['.rwc', '.rrb', '.ovs .kbd', '.ovs .mbb', '.ovs .obb.y']),
}
async def main():
    want = [a for a in sys.argv[1:] if a in P] or list(P)
    async with async_playwright() as p:
        b = await p.chromium.launch(args=['--no-sandbox'])
        for k in want:
            setup, fight, after, keep = P[k]
            c = await b.new_context(viewport={'width': 1280, 'height': 720}, device_scale_factor=1); pg = await c.new_page()
            pg.on('pageerror', lambda e: print(k, 'ERR', str(e)[:200]))
            await pg.route('**/*', lambda r: r.continue_() if '127.0.0.1' in r.request.url or r.request.url.startswith(('data:', 'blob:')) else r.abort())
            await pg.add_init_script('window.__FAST=1;'); await pg.goto('http://127.0.0.1:8123/index.html'); await pg.wait_for_timeout(500)
            await pg.evaluate("s=>{(0,eval)(s)}", setup)
            if fight:
                for _ in range(200):
                    if await pg.evaluate(STEP + "(%s)" % repr(fight)): break
                    await pg.wait_for_timeout(30)
                if after: await pg.evaluate("s=>{(0,eval)(s)}", after)
            await pg.add_style_tag(content='.mdh,#toast,.toast,.rot{display:none!important}*{caret-color:transparent}')
            await pg.wait_for_timeout(1500)
            im = cv2.imdecode(np.frombuffer(await pg.screenshot(), np.uint8), 1)
            if keep:
                R = await pg.evaluate("q=>q.flatMap(s=>{const e=[...document.querySelectorAll(s)];if(!e.length)console.log('none',s);return e.map(x=>{const r=x.getBoundingClientRect();return[r.left,r.top,r.right,r.bottom]})}).filter(r=>r[2]-r[0]>4)", keep)
                if not R: print(k, 'nothing to highlight')
                m = np.zeros((720, 1280), np.uint8)
                for x0, y0, x1, y1 in R:
                    x0, y0, x1, y1 = int(max(2, x0 - 9)), int(max(2, y0 - 9)), int(min(1277, x1 + 9)), int(min(717, y1 + 9))
                    cv2.rectangle(m, (x0 + 8, y0), (x1 - 8, y1), 255, -1); cv2.rectangle(m, (x0, y0 + 8), (x1, y1 - 8), 255, -1)
                    for q in ((x0 + 8, y0 + 8), (x1 - 8, y0 + 8), (x0 + 8, y1 - 8), (x1 - 8, y1 - 8)): cv2.circle(m, q, 8, 255, -1)
                cs, _ = cv2.findContours(m, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
                # some screens are already dimmed by the game, those get less
                dark = cv2.convertScaleAbs(im, alpha=.36 if im.mean() > 95 else .72); im = np.where(m[..., None] > 0, im, dark)
                cv2.drawContours(im, cs, -1, (70, 224, 255), 3, cv2.LINE_AA)
            im = cv2.resize(im, (1120, 630), interpolation=cv2.INTER_AREA)
            f = os.path.join(OUT, k + '.webp'); Image.fromarray(im[:, :, ::-1]).save(f, quality=80, method=6)
            print(k, os.path.getsize(f) // 1024, 'KB'); await c.close()
        await b.close()
asyncio.run(main())
