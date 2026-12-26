// In-page bot: one call = one action. Returns a short string of what it did.
window.__botStep = function () {
  const T = window.__T, A = T.A, B = T.B, R = T.RUN;
  const vis = el => el && el.offsetParent !== null && !el.disabled;
  const all = s => [...document.querySelectorAll(s)].filter(vis);
  const pick = a => a[Math.floor(Math.random() * a.length)];
  const act = (name, arg) => { A[name](arg); return name + (arg != null ? ':' + arg : ''); };
  const clickAct = names => {
    for (const n of names) {
      const els = all(`[data-act="${n}"]`);
      if (els.length) { const el = pick(els); el.click(); return 'click ' + n + ':' + (el.dataset.arg || ''); }
    }
    return null;
  };
  window.__botN = (window.__botN || 0) + 1;
  const scr = T.SCREEN;
  // modal first
  const mod = document.querySelector('#modal .ov');
  if (mod) {
    const r = clickAct([window.__botGod || Math.random() < .5 ? 'retry' : 'settle', 'advance', 'newRunGo', 'twnewGo', 'twcont', 'twendGo', 'title', 'close', 'settle']);
    if (r) return 'modal ' + r;
    return 'modal-stuck';
  }
  const OV = T.OV;
  if (OV) {
    const t = OV.t, R2 = T.RUN;
    const dataI = sel => { const els = all(sel); return els.length ? pick(els).dataset.arg : null; };
    if (t === 'reward') { const q = Math.random(); if (q < .15 && R2.rw.rr > 0) return act('reroll'); if (q < .25) return act('skipCard'); if (R2.rw.sel == null) return act('rwsel', dataI('.rwc')); return act('rwok'); }
    if (t === 'event') { if (Math.random() < .15) return act('evskip'); if (window.__T.OV.sel == null) act('evsel', dataI('.rwc')); return act('evok'); }
    if (t === 'place') { if (Math.random() < .15) return act('plskip'); if (OV.sel == null) return act('plsel', dataI('.plc')); return act('plok'); }
    if (t === 'rest') { const r = clickAct(['restheal', 'restrecall', 'restrm', 'restskip', 'restback'].sort(() => Math.random() - .5)); return r || 'rest-stuck'; }
    if (t === 'remove') { if (Math.random() < .1) return act('rmback'); if (!OV.sel.length) return act('rmsel', dataI('.rmc')); return act('rmok'); }
    if (t === 'restfx') return act('touch');
    if (t === 'tbuff') { if (OV.sel == null) return act('twbsel', dataI('.twc')); return act('twbok'); }
    return 'ov-stuck ' + t;
  }
  if (scr === 'title') { window.__runs = (window.__runs || 0) + 1; if (window.__botTower) return act('tower'); return act('newRunGo'); }
  if (scr === 'deckedit' || scr === 'decks') {   // Infinite Tower floor start
    const DK = T.DK; if (!DK) return 'screen ' + scr;
    if (scr === 'decks') { const r = clickAct(['dkedit']); return r || act('dkback'); }
    if (DK.gate) return act('dkgate');
    const ed = DK.ed;
    if (Math.random() < .05 && document.querySelector('[data-act="dkload"]') && (T.META.decks || []).length) return act('dkload');
    if (!ed.st.length || (ed.st.length < 4 && Math.random() < .15)) { A.dktab('st'); const u = all('.dkpg .dku.pl:not(.in):not(.lock)'); if (u.length) { u[Math.floor(Math.random() * u.length)].click(); return 'add student'; } }
    const bad = all('.dkdg .dkc.bad'); if (bad.length) { bad[0].click(); return 'rm club card'; }
    const go = document.querySelector('[data-act="twgo"]');
    if (go && !go.disabled && Math.random() < .7) return act('twgo');
    if (ed.cards.length < 10 || Math.random() < .5) { A.dktab('cd'); const c = all('.dkpg .dkc.pl:not(.lock):not(.max)'); if (c.length) { c[Math.floor(Math.random() * c.length)].click(); return 'add card'; } }
    const d = all('.dkdg .dkc'); if (d.length && ed.cards.length > 10) { d[Math.floor(Math.random() * d.length)].click(); return 'rm card'; }
    return go && !go.disabled ? act('twgo') : 'deck-stuck';
  }
  if (scr === 'map') {
    if (window.__botTower && R && R.tw) {
      if (R.tw.floor > (window.__botTower | 0)) { window.__twTop = Math.max(window.__twTop || 0, R.tw.floor); A.twend(); return 'end climb'; }
      if (Math.random() < .03) { A.twbuffs(); return 'buffs'; }
    }
    const r = clickAct(['mnode']);
    return r || 'map-stuck';
  }
  if (scr === 'battle') {
    if (!B || B.over || B.busy || B.sides.length < 2) return 'wait';   /* one side: the VS intro is still playing */
    window.__bSteps = (window.__bSteps || 0) + 1;
    const S = B.sides[0];
    if (window.__botGod && !B.god) { B.god = 1; B.sides[0].units.forEach(u => { u.hp = u.max = 40; }); }
    if (B.opening) { if (!B.ohUsed && Math.random() < .3) return act('ohDraw'); return act('ohStart'); }
    if (B.pickFront) { const u = pick(S.units); A.pfsel(u.uid); return act('pickfront', u.uid); }
    const tg = all('.stage .tg');
    if (tg.length) { pick(tg).click(); const c = all('[data-act="primary"]')[0]; if (c) c.click(); return 'target'; }
    if (window.__bSteps > 120) { window.__bSteps = 0; return act('end'); }
    const r = Math.random();
    if (r < 0.55 && S.hand.length) {
      const i = Math.floor(Math.random() * S.hand.length);
      A.card(i); const p = all('[data-act="primary"]')[0];
      if (p) p.click();
      if (!all('.stage .tg').length) A.cancel();
      return 'card ' + i;
    }
    if (r < 0.7 && S.units.length > 1 && S.cost >= 1) { const u = pick(S.units.slice(1)); A.unit(u.uid); const p = all('[data-act="primary"]')[0]; if (p) p.click(); A.cancel(); return 'swap'; }
    if (r < 0.8 && S.specials.length) { const s = pick(S.specials); A.spsel(s.uid); const p = all('[data-act="primary"]')[0]; if (p) p.click(); A.cancel(); return 'sp'; }
    if (r < 0.9 && S.units[0]) { A.unit(S.units[0].uid); const p = all('[data-act="primary"]')[0]; if (p) p.click(); if (!all('.stage .tg').length) A.cancel(); return 'ex'; }
    window.__bSteps = 0;
    return act('end');
  }
  return 'screen ' + scr;
};
