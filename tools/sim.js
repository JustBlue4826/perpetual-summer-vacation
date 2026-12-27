// Fast simulator (dev tool, tools/run_sim.py): bots play full runs and duels with drawing switched off.
// Stat sets: applyStats('now' | 'orig' | 'half', or one part of orig: 'passives' | 'chars' | 'cards') for our characters + cards, applyFoes('now' | 'orig') for the enemies.
// 'orig' = the original's numbers read off Lily's recording and the wiki (ORIG_SURE); ORIG_GUESS are cards never seen open, scaled like the seen ones.
(function () {
  const T = window.__T, E = T.eng, UN = T.UN, CD = T.CD, X = window.__X;
  const ROSTER = X.DUEL_ROSTER, STR = ROSTER.filter(i => !UN[i].sp), SPS = ROSTER.filter(i => UN[i].sp);
  const POOL = Object.keys(CD).filter(k => CD[k].t !== 'supply' && k !== 'rapid' && k !== 'revert');
  const rnd = n => Math.floor(Math.random() * n), R = a => a[rnd(a.length)], shuf = X.shuffle, has = X.has;
  const tick = () => new Promise(r => setTimeout(r, 0));

  /* ---------- the original's numbers ---------- */
  const sh = X.shield, he = E.heal, bf = X.buff;
  const SURE_U = { hasumi: { c: 4, p: 4 }, azusa: { c: 2, p: 3 }, tsurugi: { hp: 9, p: 5 }, koharu: { p: 3 }, shizuko: { c: 3, cd: 2 } };
  const GUESS_C = { imp: 1, relax: 1, uv: 1, corn: 1, parfait: 1, minifan: 1, fan: 1, slippers: 1, laser: 1, dive: 1, steel: 1, ramen: 1 };
  const base = {}; const keep = (o, k, f) => { const b = base[k] = base[k] || {}; if (!(f in b)) b[f] = o[f]; };
  const setU = (id, o) => { for (const f in o) { keep(UN[id], 'u' + id, f); UN[id][f] = o[f]; } };
  const setC = (k, o) => { for (const f in o) { keep(CD[k], 'c' + k, f); CD[k][f] = o[f]; } };
  function reset() { for (const k in base) { const o = k[0] === 'u' ? UN[k.slice(1)] : CD[k.slice(1)]; Object.assign(o, base[k]); } window.__ORIG = 0; if (ENC0) { T.ENC[2].boss = ENC0[0]; T.ENC[3].boss = ENC0[1]; } if (NEW0) { X.NEW_S.splice(0, 99, ...NEW0[0]); X.NEW_P.splice(0, 99, ...NEW0[1]); } X.clearUp(); }
  /* cards whose code calls shield()/heal() with a bigger number: run them with those numbers scaled down */
  const scaled = (fn, s, h) => function (...a) { const p = [window.__SS, window.__HS]; window.__SS = s; window.__HS = h; try { return fn.apply(this, a); } finally { [window.__SS, window.__HS] = p; } };
  function scaleCard(k, s, h) { const d = CD[k]; if (d.p) setC(k, { p: scaled(d.p, s, h) }); if (d.on) { const on = {}; for (const e in d.on) on[e] = scaled(d.on[e], s, h); setC(k, { on }); } }
  function applyStats(set) {
    if (set === 'now') return;
    if (set === 'passives') { window.__ORIG = 1; setU('tsurugi', { on: { foeRetreat: UN.tsurugi.on.foeRetreat } }); return; }   // only the free heals and Azusa's free switch go
    if (set === 'chars') { for (const id in SURE_U) setU(id, SURE_U[id]); return; }                                                    // only costs, power and HP
    const cardsOnly = set === 'cards';
    const half = set === 'half';
    window.__ORIG = half || cardsOnly ? 0 : 1;            // Ichika's free heal, Azusa's free switch, Tsurugi's end-of-phase heal
    if (half) { setU('hasumi', { c: 4, p: 5 }); setU('azusa', { c: 2, p: 3 }); setU('tsurugi', { hp: 9, p: 5 }); setU('koharu', { p: 3 }); setU('shizuko', { c: 3, cd: 1 }); }
    else if (!cardsOnly) { for (const id in SURE_U) setU(id, SURE_U[id]); setU('tsurugi', { on: { foeRetreat: UN.tsurugi.on.foeRetreat } }); }
    const S1 = half ? 2 : 1;                 // what a barrier / heal of 2-5 becomes
    const cap = n => v => Math.min(v, n);
    ['castle', 'life', 'teapot', 'watch', 'heated', ...Object.keys(GUESS_C)].forEach(k => {
      const n = k === 'uv' ? (half ? 3 : 2) : S1; scaleCard(k, cap(n), cap(n)); });
    if (half) return;
    setC('lwg', { on: { afterEx: (S, u, e, a) => { if (a !== u) return; X.hitRnd(S, 1); return 1; } } });
    setC('moto', { p: (S, t) => t.eq.forEach(e => e.dur += 1) });
    setC('melon', { p: S => X.hitRnd(S, 1) });
    setC('yoga', { p: (S, t, c) => [...S.units].forEach(u => he(u, 1 + c.bonus)) });
    setC('memo', { p: S => { const k = R(POOL.filter(q => !CD[q].club && q !== 'memo')); E_gen(S, k); } });
    setC('shootp', { p: S => { for (let i = 0; i < 3; i++) S.deck.push(X.mkCard('rapid', { disp: 1 })); X.draw(S, 1); } });
    setC('icebox', { p: S => { for (let i = 0; i < 3; i++) X.gen(S, 'melon'); } });
    setC('plsin', { p: S => { const h = new Set(S.hand); X.draw(S, 1); S.hand.forEach(c => { if (!h.has(c) && CD[c.k].t === 'equip') c.zero = true; }); } });
    setC('diva', { p: S => X.draw(S, S.units.filter(u => has(u, 'TeaParty')).length >= 2 ? 3 : 2) });
  }
  const E_gen = (S, k) => X.gen(S, k, { zero: true });
  function applyFoes(set) {
    if (set === 'now') return;
    /* tougher encounters to try out: 'p1' = +1 EX power, 'hp30' = +30% HP, 'both' */
    if (['p1', 'hp30', 'both'].includes(set)) { const ids = new Set(Object.values(T.ENC).flatMap(e => [...e.battle, ...e.boss]).flatMap(b => b.u.map(u => u.id || u)).concat('pile', 'hips'));
      ids.forEach(i => { const u = UN[i]; if (!u || u.hp >= 99) return; if (set !== 'hp30' && u.p > 0) setU(i, { p: u.p + 1 }); if (set !== 'p1') setU(i, { hp: Math.round(u.hp * 1.3) }); }); return; }
    setU('skstub', { p: 1, on: { end: (S, u) => { if (S.units.length >= S.slots) sh(u, 1); } } });
    setU('skvic', { p: 1 }); setU('akemi', { p: 1 }); setU('statue', { p: 1 });
    setU('bunw', { p: 1 }); setU('buns', { p: 1 }); setU('bund', { p: 1 }); setU('pzs', { p: 1 });
    setU('pzl', { p: 1, on: { end: (S, u) => { if (S.units.length > 1) sh(u, 99); else { X.summon(S, 'pzs', false); E.hit(S, u, 3, { ign: 1 }); } } } });
    /* seen in the recording: Akemi's group as the Round 2 boss, Perorodzilla with 3 small ones as the Round 3 boss */
    if (!ENC0) ENC0 = [2, 3].map(f => [...T.ENC[f].boss]); const [b2, b3] = ENC0, pz = b2.find(b => /Peroro/.test(b.n)), ak = b3.find(b => /Akemi/.test(b.n));
    T.ENC[2].boss = [...b2.filter(b => b !== pz), { ...ak, u: ['skstub', 'skvic', 'akemi'] }]; T.ENC[3].boss = [...b3.filter(b => b !== ak), { ...pz, u: ['pzl', 'pzs', 'pzs', 'pzs'] }];
  }
  let ENC0 = null, NEW0 = null;
  /* only what the original had: no Dec 2026 students, no custom cards (their club becomes one nobody has) */
  const CUSTOM = 'lastresort ramen treasure heist vanitas squad parttime calc hundred sweets dive radio standoff revert breakoff salvage steel endless overdue omikuji closed confine'.split(' ');
  function applyRoster(set) {
    if (set !== 'orig') return; CUSTOM.forEach(k => { keep(CD[k], 'c' + k, 'club'); CD[k].club = '__none'; });
    if (!NEW0) NEW0 = [[...X.NEW_S], [...X.NEW_P]]; X.NEW_S.splice(0, 99, ...X.RECRUIT_S); X.NEW_P.splice(0, 99, ...X.RECRUIT_P);
  }

  /* ---------- duels ---------- */
  function randTeam(fix = {}) {
    const st = fix.st || shuf([...STR]).slice(0, 4), sp = fix.sp || shuf([...SPS]).slice(0, 2);
    if (fix.cards) return { st, sp, cards: fix.cards };
    const tg = new Set([...st, ...sp].flatMap(i => UN[i].tags || [])), ok = POOL.filter(k => !CD[k].club || tg.has(CD[k].club)), cards = [], n = {};
    while (cards.length < 30) { const k = R(ok); if ((n[k] || 0) >= 3) continue; n[k] = (n[k] || 0) + 1; cards.push(k); }
    return { st, sp, cards };
  }
  async function duel(a, b, lv, cap = 240) {
    const mk = (t, l, n) => { const S = E.mkSide(n, true, t.st.map(i => E.mkU(i)), t.sp, t.cards); S.bot = true; S.lv = l; return S; };
    E.startBattle('duel', mk(a, lv[0], 'A'), mk(b, lv[1], 'B')); E.setPASS(false); const B = T.B; B.hist = null; E.botPhase();
    let last = '', idle = 0;
    while (!B.over) { await tick(); const k = B.act + ':' + B.sides[0].ph + ':' + B.sides[1].ph; if (k !== last) { last = k; idle = 0; E.setPASS(false); if (B.sides[0].ph + B.sides[1].ph > cap) break; } else if (++idle > 20000) throw new Error('stuck ' + k); }
    const al = B.sides.map(S => S.units.some(u => !u.sup)), ph = B.sides[0].ph + B.sides[1].ph;
    if (!B.over) B.over = true; return { w: al[0] && !al[1] ? 0 : al[1] && !al[0] ? 1 : -1, ph };
  }
  window.__simDuels = async function (n, o = {}) {
    reset(); applyStats(o.stats || 'now'); applyRoster(o.roster); Object.assign(E.XP, o.xp || {}); const out = [], lv = o.lv || ['regular', 'regular'];
    for (let g = 0; g < n; g++) { const flip = g % 2, mkT = l => o.build ? X.cpuTeam(l) : randTeam(o.fix), t0 = mkT(flip ? lv[1] : lv[0]), t = [t0, o.mirror ? t0 : mkT(flip ? lv[0] : lv[1])];   // seats alternate, so lv[0] starts half of the games
      try { const r = await duel(t[0], t[1], flip ? [lv[1], lv[0]] : lv, o.cap); out.push({ w: r.w, lw: r.w < 0 ? -1 : (r.w ^ flip), ph: r.ph, t: t.map(x => [x.st, x.sp, o.cards ? [...new Set(x.cards)] : 0]) }); }
      catch (e) { out.push({ err: String(e && e.stack || e).slice(0, 300) }); } }
    return out;
  };

  /* ---------- runs ---------- */
  const RATE = window.__CARDRATE || {};
  const rate = k => { const b = X.baseK(k); return (RATE[b] ?? .5) + (k.endsWith('+') ? .02 : 0); };
  async function battle(lv, st) {
    const RUN = () => T.RUN; let tries = 0, B;
    for (; ;) {
      tries++; for (let i = 0; i < 50 && !(T.B && !T.B.over && T.B.sides.length > 1); i++) await tick();
      B = T.B; B.hist = null; B.opening = false; const P = B.sides[0]; P.bot = true; P.lv = lv;
      { const seen = P.hand.filter(c => E.cc(P, c) <= 3).length; if (seen < 2) { P.deck.push(...P.hand); const m = P.hand.length; P.hand = []; shuf(P.deck); X.draw(P, m); } }
      if (B.pickFront) { const u = P.units.filter(x => x.hp > 0).reduce((a, b) => (b.hp + (b.id === 'seia' ? -4 : 0) > a.hp ? b : a)); const i = P.units.indexOf(u); if (i > 0) { P.units.splice(i, 1); P.units.unshift(u); } B.pickFront = false; }
      let k0 = -1, idle = 0; const cur = B, r0 = RUN();
      while (!cur.over) { if (!cur.busy && P.ph !== k0) { k0 = P.ph; idle = 0; if (P.ph > 60) break; E.botPhase(); } await tick(); if (++idle > 20000) throw new Error('stuck run ' + P.ph); }
      const won = cur.over && !cur.sides[1].units.length && P.units.some(u => !u.sup);
      if (won) { for (let i = 0; i < 200 && !(T.OV || !T.RUN || T.RUN !== r0); i++) await tick(); return { tries, ph: P.ph, won: true }; }
      cur.over = true; await tick(); await tick(); if (tries > (st.max || 10)) return { tries, won: false };
      T.A.retry();
    }
  }
  async function run(lv, o) {
    X.setPerks(o.perks === 'all' ? Object.fromEntries(T.PERKS.map(p => [p.k, 1])) : null); T.A.newRunGo();
    const st = { max: o.max || 10 }, rec = { battles: [], clear: false, team: [] };
    for (let g = 0; g < 60; g++) {
      const RUN = T.RUN; if (!RUN) { rec.clear = true; break; }
      rec.team = [...RUN.st.map(t => t.id), ...RUN.sp]; rec.deck = RUN.deck.length;
      const c = RUN.node, col = RUN.map.cols[c], from = c ? RUN.map.edges[c - 1][RUN.path[c - 1]] : col.map((_, i) => i);
      const alive = RUN.st.filter(t => t.hp > 0), hurt = 1 - alive.reduce((a, t) => a + Math.min(1, t.hp / t.max), 0) / RUN.st.length;
      const sc = t => t === 'rest' ? hurt * 4 : t === 'event' ? (RUN.st.length < 4 ? 2.4 : RUN.sp.length < 2 ? 1.6 : 1) : t === 'boss' ? 9 : 1.1 - hurt;
      const l = from.reduce((a, b) => sc(col[b]) + Math.random() * .2 > sc(col[a]) ? b : a), type = col[l], fl = RUN.fl;
      T.A.mnode(c + ':' + l);
      if (type === 'battle' || type === 'boss') {
        const enc = RUN.fight.enc.n, r = await battle(lv, st); rec.battles.push([fl, type, enc, r.tries, r.won ? 1 : 0, r.ph || 0]); if (!r.won) break;
        for (let i = 0; i < 6 && T.OV && T.OV.t === 'reward'; i++) { const op = T.RUN.rw.opts, cp = {}; T.RUN.deck.forEach(k => cp[X.baseK(k)] = (cp[X.baseK(k)] || 0) + 1); let b = 0, bs = -9; op.forEach((k, j) => { const v = String(k).startsWith('u:') ? (T.RUN.st.length < 4 ? 2 : .3) : rate(k) - (cp[X.baseK(k)] || 0) * .02; if (v > bs) { bs = v; b = j; } }); if (bs < .485 && T.RUN.deck.length >= 14) T.A.skipCard(); else { T.A.rwsel(b); T.A.rwok(); } if (T.OV && T.OV.t === 'place') place(); }
      } else if (type === 'event') {
        const ev = T.RUN.ev, k = ev.k, sp = k && UN[k].sp, want = k && (sp ? T.RUN.sp.length < 2 : T.RUN.st.length < 4 || T.RUN.st.some(t => t.hp <= 0 && t.id !== 'ichika'));
        if (T.OV.sel !== (want ? 'u' : 'c')) T.A.evsel(k && !want ? 1 : 0); T.A.evok(); if (T.OV && T.OV.t === 'place') place();
      } else {
        const dead = T.RUN.st.filter(t => t.hp <= 0).length; const q = T.RUN;
        if (dead) { T.A.restrecall(); T.A.touch(); } else if (hurt > .2) { T.A.restheal(); T.A.touch(); }
        else { T.A.restrm(); const w = q.deck.map((k, i) => [rate(k), i]).sort((a, b) => a[0] - b[0]).slice(0, X.rmLim()); if (q.deck.length > 10) { w.forEach(x => T.A.rmsel(x[1])); T.A.rmok(); } else { T.A.rmback(); T.A.restskip(); } }
      }
      await tick();
    }
     if (T.RUN) X.drop(); return rec;
    function place() { const Q = T.RUN, k = Q.ev.k; if (UN[k].sp) T.A.plsel(Math.min(Q.sp.length, 1)); else { const d = Q.st.findIndex(t => t.hp <= 0 && t.id !== 'ichika'); T.A.plsel(Q.st.length < 4 ? Q.st.length : d >= 0 ? d : 3); } T.A.plok(); }
  }
  window.__simRuns = async function (n, o = {}) {
    reset(); applyStats(o.stats || 'now'); applyFoes(o.foes || 'now'); applyRoster(o.roster); const out = [];
    X.META.diff = o.diff || 'regular';
    for (let i = 0; i < n; i++) { try { out.push(await run(o.lv || 'regular', o)); } catch (e) { out.push({ err: String(e && e.stack || e).slice(0, 400) }); X.drop(); } }
    return out;
  };
})();
