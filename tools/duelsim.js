// Duel simulator (dev tool). Injected into the page; plays AI-vs-AI duels with a greedy "play what you can" policy.
// window.__duelSim(n, opts) -> stats. opts.fixed = [{st,sp,cards}|null, ...] to pin one or both sides.
(function () {
  const T = window.__T, E = T.eng, UN = T.UN, CD = T.CD;
  const ROSTER = ['ichika','hasumi','nagisa','mika','seia','azusa','hanako','tsurugi','iori','hina','hifumi','koharu','mashiro','shizuko','izuna',
    'hoshino_sw','nonomi_sw','ui_sw','renge_sw','yukari_sw','nagusa_sw','kisaki_sw','saori_sw','hiyori_sw','kokoro','kotone','nanami',
    'shiroko_sw','serika_sw','ayane_sw','kikyou_sw','misaki_sw','atsuko_sw','sayuri','malkuth','ein','sof','ohr'];
  const STR = ROSTER.filter(i => !UN[i].sp), SPS = ROSTER.filter(i => UN[i].sp);
  const POOL = Object.keys(CD).filter(k => CD[k].t !== 'supply' && k !== 'rapid');
  const R = a => a[Math.floor(Math.random() * a.length)];
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  function randTeam(fix) {
    fix = fix || {};
    const PST = fix.pool ? fix.pool.filter(i => !UN[i].sp) : STR, PSP = fix.pool ? fix.pool.filter(i => UN[i].sp) : SPS;
    const st = fix.st || shuf(PST).slice(0, 4), sp = fix.sp || shuf(PSP).slice(0, 2);
    if (fix.cards) return { st, sp, cards: fix.cards };
    const tags = new Set(); [...st, ...sp].forEach(i => (UN[i].tags || []).forEach(t => tags.add(t)));
    const ok = (fix.cardPool || POOL).filter(k => CD[k] && (!CD[k].club || tags.has(CD[k].club)) && k !== 'revert');
    const cards = [], cnt = {};
    while (cards.length < 30) { const k = R(ok); if ((cnt[k] || 0) >= 3) continue; cnt[k] = (cnt[k] || 0) + 1; cards.push(k); }
    return { st, sp, cards };
  }
  const B = () => T.B;
  const wait = ms => new Promise(r => setTimeout(r, ms));
  async function idle() { for (let i = 0; i < 400 && B().busy; i++) await wait(0); }
  function target(S, need) {
    if (!need) return undefined;
    const O = E.foe(S);
    const cand = [...S.units, ...O.units].filter(u => { E.setTGT({ need }); const v = E.validTarget(u); E.setTGT(null); return v; });
    if (!cand.length) return false;
    const en = cand.filter(u => O.units.includes(u));
    if (['enemyAny', 'front', 'anyStriker', 'enemyBack'].includes(need) && en.length) return en.reduce((a, b) => (b.hp < a.hp ? b : a));
    if (cand.includes(S.units[0])) return S.units[0];
    return R(cand);
  }
  function prio(S, c) {
    const k = c.k, d = CD[k];
    if (['smile', 'parttime', 'sales'].includes(k)) return 100;
    if (['stroll', 'tea', 'leisure', 'wide'].includes(k)) return 80;
    if (['fsa', 'body', 'diva', 'radio', 'treasure', 'overdue', 'whim', 'lunch', 'icebox', 'memo', 'gunm', 'shootp', 'salvage'].includes(k)) return 70;
    if (d.t === 'zone') return S.zone ? -1 : 60;
    if (d.t === 'equip') return 50;
    return 40;
  }
  async function playPhase(S, log) {
    const skip = new Set(); let acts = 0;
    for (; acts < 120; acts++) {
      if (B().over) return acts;
      const front = S.units[0];
      const exc = front ? E.exCost(S, front) : 99;
      const opts = S.hand.map((c, i) => ({ c, i, cost: E.cc(S, c) })).filter(o => o.cost <= S.cost && !skip.has(o.c.id) && !(T.cardBlock && T.cardBlock(S, o.c))).filter(o => {
        const k = o.c.k;
        if (k === 'closed') return S.cost - o.cost < exc; // only if we can't EX anyway
        if (k === 'limit') return Math.random() < .5;
        if (k === 'rocket' && (o.c.bonus || 0) < 4 && S.hand.length > 2) return false;
        if (k === 'coco' && (o.c.bonus || 0) < 2 && S.hand.length > 3) return false;
        return true;
      });
      // keep enough for EX sometimes
      if (!opts.length) break;
      opts.sort((a, b) => prio(S, b.c) - prio(S, a.c) + (Math.random() - .5) * 30);
      const o = opts[0], d = CD[o.c.k];
      const need = d.t === 'equip' ? 'ally' : d.tg;
      if (need === 'special') { if (!S.specials.length) { skip.add(o.c.id); continue; } E.playCardNow(o.i, R(S.specials)); log.push(o.c.k); continue; }
      const t = target(S, need);
      if (t === false) { skip.add(o.c.id); continue; }
      E.playCardNow(o.i, t); log.push(o.c.k);
    }
    // specials
    for (const s of S.specials.slice()) {
      if (B().over) return acts;
      const d = UN[s.id];
      if (s.cd <= 0 && d.c <= S.cost) { const t = target(S, d.tg); if (t === false) continue; await E.useSp(s.uid, t); await idle(); log.push('SP:' + s.id); }
    }
    if (B().over) return acts;
    const u = S.units[0];
    if (u && !S.noEx && !(u.bld > 0) && E.exCost(S, u) <= S.cost) {
      const d = E.uDef(u);
      if (!(d.lock && d.lock(S, u))) {
        const t = target(S, d.tg);
        if (t !== false || d.tgOpt) { const act = B().act; await E.useEx(t === false ? undefined : t); log.push('EX:' + u.id);
          for (let i = 0; i < 400 && !B().over && B().act === act; i++) await wait(0); return acts; }
      }
    }
    E.endPhase();
    return acts;
  }
  async function duel(p1, p2, opts = {}) {
    window.__FAST = 1;
    const a = E.mkSide('Player 1', true, p1.st.map(i => E.mkU(i)), p1.sp, p1.cards), b = E.mkSide('Player 2', true, p2.st.map(i => E.mkU(i)), p2.sp, p2.cards);
    const sm = opts.smart || [];if (sm[0]) a.bot = true;if (sm[1]) b.bot = true;
    E.startBattle('duel', a, b); E.setPASS(false);
    const info = { phases: 0, maxActs: 0, burst: [0, 0], loops: [] };
    let hp0;
    const tot = S => S.units.filter(u => !u.sup).reduce((x, u) => x + u.hp, 0);
    for (let ph = 0; ph < (opts.cap || 260) && !B().over; ph++) {
      E.setPASS(false);
      const S = E.me(), O = E.foe(S), i = B().sides.indexOf(S);
      hp0 = tot(O); const log = [];
      let acts = 0;
      if (S.bot) { const act0 = B().act, ph0 = S.ph; if (ph === 0) E.botPhase(); for (let w = 0; w < 4000 && !B().over && B().act === act0 && S.ph === ph0; w++) await wait(0); }
      else acts = await playPhase(S, log);
      await idle();
      info.phases++; info.maxActs = Math.max(info.maxActs, acts);
      const dealt = hp0 - (B().over ? 0 : tot(O)); info.burst[i] = Math.max(info.burst[i], B().over ? Math.max(dealt, hp0) : dealt);
      if (acts >= 120) info.loops.push(log.slice(0, 40).join(','));
      if (B().over) break;
    }
    const sides = B().sides;
    const alive = sides.map(s => s.units.some(u => !u.sup));
    info.winner = B().over ? (alive[0] ? 0 : alive[1] ? 1 : -1) : -1;
    if (!B().over) info.left = sides.map(s => s.units.filter(u => !u.sup).map(u => u.id + ':' + u.hp + '/' + u.max + ' p' + E.pw(u)).join(' '));
    return info;
  }
  window.__duelSim = async function (n, opts = {}) {
    const st = { games: 0, draws: 0, p1: 0, card: {}, unit: {}, len: [], loops: [], bursts: [], fixedWins: 0 };
    const add = (m, k, w) => { const o = m[k] || (m[k] = { n: 0, w: 0 }); o.n++; o.w += w; };
    for (let g = 0; g < n; g++) {
      const fx = opts.fixed || [];
      let sides = [randTeam(fx[0]), randTeam(fx[1])], flip = false;
      if (opts.seat === 'rand' && Math.random() < .5) { sides = [sides[1], sides[0]]; flip = true; }
      let r;
      try { const sm = opts.smart ? (flip ? [opts.smart[1], opts.smart[0]] : opts.smart) : []; r = await duel(sides[0], sides[1], Object.assign({}, opts, { smart: sm })); } catch (e) { st.err = (st.err || 0) + 1; st.lastErr = String(e && e.stack || e).slice(0, 300); continue; }
      st.games++; st.len.push(r.phases);
      if (r.winner < 0) { st.draws++; if (r.left) (st.drawLeft = st.drawLeft || []).push(r.left.join(' VS ')); continue; }
      if (r.winner === 0) st.p1++;
      if (r.winner === (flip ? 1 : 0)) st.fixedWins++;
      st.fl = st.fl || []; st.fl.push(r.phases);
      sides.forEach((s, i) => {
        const w = r.winner === i ? 1 : 0;
        new Set(s.cards).forEach(k => add(st.card, k, w));
        [...s.st, ...s.sp].forEach(u => add(st.unit, u, w));
        st.bursts.push([r.burst[i], s.cards.filter(k => k === 'smile').length]);
      });
      if (r.loops.length) st.loops.push(...r.loops.slice(0, 2));
    }
    st.lenMax = Math.max(0, ...st.len); st.lenOver200 = st.len.filter(x => x > 200).length;
    st.len = st.len.reduce((a, b) => a + b, 0) / Math.max(1, st.len.length);
    st.loops = st.loops.slice(0, 15); if (st.drawLeft) st.drawLeft = st.drawLeft.slice(0, 25);
    return st;
  };
  window.__randTeam = randTeam;
  window.__duelPools = { STR, SPS, POOL };
})();
