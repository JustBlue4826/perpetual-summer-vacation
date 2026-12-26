/* Balance test (dev tool): a Hina team against random other decks, both sides played by the game's own bot.
   window.__hinaTest(n, seed) -> one row per match. The same seed gives the same teams, decks and seats in every version of the game,
   so two versions can be compared match by match. The Hina side plays Limit Release as soon as it can (the bot alone rarely does). */
(function () {
  const T = window.__T, E = T.eng, UN = T.UN, CD = T.CD;
  const real = Math.random; let s = 1; const rng = () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const tick = () => new Promise(r => { const c = new MessageChannel(); c.port1.onmessage = r; c.port2.postMessage(0); });
  /* no waiting: every timer in the game fires at once while the test runs */
  const st = window.setTimeout; const fast = (f, ms, ...a) => { const c = new MessageChannel(); c.port1.onmessage = () => f(...a); c.port2.postMessage(0); return 0; };
  const shuf = a => { a = a.slice(); for (let i = a.length - 1; i > 0; i--) { const j = Math.floor(rng() * (i + 1)); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const { STR, SPS, POOL } = window.__duelPools;
  let CARD = 'limit';
  function team(hina) {
    const st = shuf(STR.filter(i => i !== 'hina')).slice(0, hina ? 3 : 4), sp = shuf(SPS).slice(0, 2); if (hina) st.unshift('hina');
    const tags = new Set([...st, ...sp].flatMap(i => UN[i].tags || [])), ok = POOL.filter(k => CD[k] && (!CD[k].club || tags.has(CD[k].club)) && k !== 'revert' && k !== 'limit' && k !== 'lastresort');
    const cards = hina ? Array(3).fill(CARD) : [], c = {};
    while (cards.length < 30) { const k = ok[Math.floor(rng() * ok.length)]; if ((c[k] || 0) >= 3) continue; c[k] = (c[k] || 0) + 1; cards.push(k); }
    return { st, sp, cards };
  }
  window.__hinaTest = async function (n, seed, only) {
    window.__FAST = 1; CARD = /card/i.test(only || '') ? 'lastresort' : 'limit'; const rows = [], late = /late/.test(only || '');   /* 'late': both sides start on turn 8 (10 cost), Limit Release already in Hina's hand */
    for (let g = 0; g < n; g++) {
      s = seed * 1000 + g; const h = team(true), o = team(false), seat = g % 2; Math.random = rng; window.setTimeout = fast;
      try {
        const mk = (nm, t) => { const x = E.mkSide(nm, true, t.st.map(i => E.mkU(i)), t.sp, t.cards); x.bot = true; if (late) { x.ph = 7; const k = x.deck.findIndex(c => c.k === CARD); if (k >= 0) x.deck.push(x.deck.splice(k, 1)[0]); } return x; };
        const A = mk('A', seat ? o : h), Z = mk('B', seat ? h : o); E.startBattle('duel', A, Z); E.setPASS(false);
        const B = T.B, H = B.sides[seat], row = { win: 0, lr: 0, lrPh: 0, phases: 0, foe: o.st.join('+'), dmgLR: 0, exLR: 0 };
        for (; row.phases < 300 && !B.over; row.phases++) {
          E.setPASS(false); const S = B.sides[B.act], act = B.act, ph = S.ph;
          if (S === H && !/noLR/i.test(only || '')) {
            const k = S.hand.findIndex(c => c.k === CARD), i = S.units.findIndex(u => u.id === 'hina');
            if (k >= 0 && i >= 0 && (CARD === 'lastresort' || !S.units[i].lrH)) {   /* Wrath of Hell can be used again and again */
              const cost = E.cc(S, S.hand[k]); if (i > 0 && S.cost >= cost + 1 && !B.standoff) { S.cost -= 1; E.swapIdx(S, i); }
              if (S.units[0] && S.units[0].id === 'hina' && S.cost >= E.cc(S, S.hand[k])) { E.playCardNow(k); row.lr++; row.lrPh = row.lrPh || S.ph; } }
          }
          if (B.over) break; const released = S === H && S.units[0] && S.units[0].lrH, hp0 = B.sides[1 - act].units.reduce((a, u) => a + u.hp + u.sh, 0);
          E.botPhase(); for (let w = 0; w < 60000 && !B.over && B.act === act && S.ph === ph; w++) await tick();
          if (released) { row.exLR++; row.dmgLR += Math.max(0, hp0 - B.sides[1 - act].units.reduce((a, u) => a + u.hp + u.sh, 0)); }
        }
        row.win = B.over ? (B.sides[1 - seat].units.some(u => !u.sup) ? 0 : 1) : -1; row.left = H.units.length; rows.push(row);
      } catch (e) { rows.push({ err: String(e && e.stack || e).slice(0, 200) }); } finally { Math.random = real; window.setTimeout = st; }
    }
    return rows;
  };
})();
