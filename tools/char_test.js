// Rule checks for the Dec 27 character changes. python tools/run_char_test.py (needs a server). Returns [name, ok, detail].
window.__charTest = async function () {
  const E = __T.eng, UN = __T.UN, R = []; let B, S, O; window.__FAST = 1;
  const ok = (n, c, d) => R.push([n, !!c, d === undefined ? '' : String(d)]);
  const go = (a, sa, b, sb = []) => { const mk = (n, t, sp) => E.mkSide(n, true, t.map(i => E.mkU(i)), sp, Array(20).fill('fsa')); E.startBattle('duel', mk('A', a, sa), mk('B', b, sb)); E.setPASS(false); B = __T.B; [S, O] = B.sides; B.act = 0; B.sides.forEach(X => X.units.forEach(u => { u.hp = u.max = 200; u.sh = 0; })); S.cost = O.cost = 10; };
  const ex = (X = S, t) => { const c = E.exCost(X, X.units[0]); X.cost -= c; E.runEx(X, X.units[0], t); return c; };
  const sp = async (i = 0, t) => { B.busy = false; await E.useSp(S.specials[i].uid, t); };
  const hp = X => X.units.reduce((a, u) => a + u.hp, 0), D4 = ['tsurugi', 'ichika', 'hasumi', 'azusa'], quiet = ['ichika', 'hasumi', 'azusa', 'iori'];

  // 1 Nagisa
  go(['ichika', 'nagisa'], ['koharu'], quiet); const N = i => S.units[i].naN = 1; let f = O.units[0], h = f.hp; ex(); ok('Nagisa: 1st ally EX = nothing extra', h - f.hp === 3, h - f.hp);
  h = f.hp; await sp(0); ok('Nagisa: 2nd (an SP) = 1 to the front', h - f.hp === 1, h - f.hp);
  go(['ichika', 'nagisa'], [], quiet); N(1); f = O.units[0]; h = f.hp; ex(); ok('Nagisa: 2nd as an EX = 1', h - f.hp === 3 + 1, h - f.hp);
  go(['ichika', 'nagisa', 'mika', 'seia'], [], quiet); N(1); f = O.units[0]; h = f.hp; ex(); ok('Nagisa: with Mika and Seia = 3', h - f.hp === 3 + 3, h - f.hp);
  go(['nagisa', 'ichika'], [], quiet); N(0); f = O.units[0]; h = f.hp; ex(); ok('Nagisa: her own EX counts too', h - f.hp === 1, h - f.hp);
  { let c = [0, 0, 0]; for (let i = 0; i < 2000; i++) { S.units[0].ctr = 0; E.endPhaseCleanup(S); c[Math.min(2, S.units[0].ctr)]++; } ok('Nagisa: Counter 25% of phases, I or II', c[1] + c[2] > 420 && c[1] + c[2] < 580 && c[1] > 170 && c[2] > 170, `none ${c[0]}, I ${c[1]}, II ${c[2]} of 2000`); }

  // 2-3 Ui
  go(['iori', 'ui_sw', 'ichika'], ['hifumi'], ['mika']); let ui = S.units[1], p0;
  ok('Ui: quotes', /Sunbathing is important too, president!" "Eeeeek!"/.test(JSON.stringify(__T.SKN ? __T.SKN.ui_sw : '').replace(/\\/g, '')) || !__T.SKN, __T.SKN ? __T.SKN.ui_sw.fl : 'not exported');
  { E.hit(O, O.units[0], 1); const a = ui.clue || 0; E.hit(O, O.units[0], 1); ok('Ui: every 2nd hit dealt = 1 Clue', a === 0 && ui.clue === 1, `${a} then ${ui.clue}`); }
  go(['seia', 'ui_sw', 'ichika'], [], ['mika']); ui = S.units[1]; { const L = []; for (let i = 0; i < 3; i++) { E.runEx(S, S.units[0], undefined); L.push(ui.clue || 0); } ok('Ui: every 3rd EX or SP = 1 Clue', L.join() === '0,0,1', L.join()); }
  go(['ichika', 'ui_sw'], [], ['mika']); ui = S.units[1]; p0 = S.units.map(u => u.pow); for (let i = 0; i < 6; i++) E.hit(O, O.units[0], 1); ok('Ui: 3 Clues = +1 EX power for everyone, Clues back to 0', S.units.every((u, i) => u.pow === p0[i] + 1) && !ui.clue, S.units.map((u, i) => u.pow - p0[i]).join());

  // 4-5 Seia
  go(['seia', 'ichika'], [], ['mika']); { const t = S.units[1], q = t.pow; ex(S, t); ok('Seia: swap gives +2 EX power', t.pow === q + 2 && S.units[0] === t, t.pow - q); }
  go(['ichika', 'seia'], [], ['mika']); { const [fr, se] = S.units; E.giveSt(se, 'flame', 1, 2); E.giveSt(se, 'flame', 1, 2); ok('Seia: immune to Flame', !se.flm, se.flm); B.ungodly = 1; E.giveSt(se, 'flame', 1, 2); ok('Seia: immune to Ungodly Flame', !se.flm); B.ungodly = 0;
    fr.sh = 0; E.startPhase(S); ok('Seia: front ally gets 1 shield', fr.sh === 1, fr.sh); E.giveSt(fr, 'flame', 1, 2); ok('Seia: front ally immune to Flame', !fr.flm); E.endPhaseCleanup(S); E.startPhase(O); E.giveSt(fr, 'flame', 1, 2); ok('Seia: still immune in the enemy turn', !fr.flm);
    fr.sh = 3; E.endPhaseCleanup(O); E.startPhase(S); ok('Seia: no extra shield if she has some', fr.sh === 3, fr.sh); B.ungodly = 1; E.giveSt(fr, 'flame', 1, 2); ok('Seia: front ally NOT immune to Ungodly Flame', fr.flm === 2, fr.flm); B.ungodly = 0; }

  // 6-7 Shizuko
  go(['mika', 'ichika'], ['shizuko', 'hifumi'], ['mika', 'ichika'], ['misaki_sw']); { S.hand.length = 0; for (let i = 0; i < 3; i++) S.hand.push({ id: 900 + i, k: 'volley', pm: 0, ph: 0, zero: false, disp: 0, endDisc: 0, bonus: 0 }); S.deck.length = 0; S.disc.length = 0;
    E.startPhase(S); const cut = S.hand.filter(c => E.cc(S, c) < 3).length; E.endPhaseCleanup(S); ok('Shizuko: 1 card 1 cheaper, nothing discarded', cut === 1 && S.hand.length === 3 && !S.disc.length && S.hand.every(c => E.cc(S, c) === 3), `cheaper ${cut}, hand ${S.hand.length}`);
    S.cost = 10; S.specials[0].cd = 0; const m = S.units[0], hc = UN.hifumi.c; await sp(0); ok('Shizuko: SP costs 5, cooldown 3', S.cost === 5 && S.specials[0].cd === 3, `left ${S.cost}, cd ${S.specials[0].cd}`);
    ok('Shizuko: my EX costs half, rounded up (Mika 5 -> 3)', E.exCost(S, m) === 3, E.exCost(S, m)); S.cost = 10; S.specials[1].cd = 0; await sp(1); ok(`Shizuko: my SP costs half (Hifumi ${hc} -> ${Math.ceil(hc / 2)})`, 10 - S.cost === Math.ceil(hc / 2), 10 - S.cost);
    ok('Shizuko: enemy EX +50%, rounded up (Mika 5 -> 8)', E.exCost(O, O.units[0]) === 8, E.exCost(O, O.units[0])); E.endPhaseCleanup(S); ok('Shizuko: my half price ends with the turn', E.exCost(S, m) === 5); E.startPhase(O); ok('Shizuko: enemy still pays more in its turn', E.exCost(O, O.units[0]) === 8);
    B.act = 1; O.cost = 10; O.specials[0].cd = 0; B.busy = false; await E.useSp(O.specials[0].uid); ok('Shizuko: enemy SP +50% (Misaki 4 -> 6)', 10 - O.cost === 6, 10 - O.cost); B.act = 0; E.endPhaseCleanup(O); ok('Shizuko: enemy price normal afterwards', E.exCost(O, O.units[0]) === 5, E.exCost(O, O.units[0])); }

  // 8, 10 Kikyou + Ayane
  go(['ichika', 'hasumi', 'azusa', 'iori'], ['kikyou_sw', 'ayane_sw'], ['mika']); { S.cost = 10; S.specials.forEach(s => s.cd = 0); await sp(0); ok('Kikyou: SP costs 3', S.cost === 7, 10 - S.cost); ok('Kikyou: Hammock with 4 strikers out', S.units.length === 5 && S.units.some(u => u.id === 'hammock'), S.units.map(u => u.id + '@' + u.pos).join(' '));
    await sp(1); ok('Ayane: Water Cloud too', S.units.length === 6, S.units.map(u => u.id + '@' + u.pos).join(' ')); S.specials[1].cd = 0; await sp(1); ok('Two extra at most', S.units.length === 6); const q = S.units.map(u => u.powPh || 0); E.startPhase(S); ok('Kikyou: Hammock gives +1 EX power this phase', S.units[0].powPh === 1, S.units[0].powPh);
    const k = S.units.findIndex(u => u.id === 'iori'); S.units.splice(k, 1); const n = E.summon(S, 'jcm'); ok('A free striker space still works beside them', n && n.pos === 3, n && n.pos); }

  // 9 Hina
  for (const n of [1, 4, 5, 6]) { go(['hina'], [], ['mika']); O.slots = 6; while (O.units.length < n) { const u = E.summon(O, 'pzs', false); } O.units.forEach(u => { u.hp = u.max = 5000; u.sh = 0; }); const c = new Set(); for (let i = 0; i < 120; i++) { S.units[0].hp = 200; O.units.forEach(u => u.hp = 5000); O.hitN = 0; S.hitN = 0; E.runEx(S, S.units[0]); c.add(S.hitN); } const v = [...c].sort((a, b) => a - b); ok(`Hina: ${n} enemies = ${n + 1}-${n + 3} hits`, v[0] === n + 1 && v[v.length - 1] === n + 3, v.join()); }

  // 11 Misaki
  go(['ichika'], ['misaki_sw'], ['mika', 'hasumi', 'azusa', 'iori']); { const U = O.units; U[1].flm = 2; U[2].chill = 1; U[3].exp = 0; const b = U.map(u => u.hp); S.cost = 10; await sp(0); const d = U.map((u, i) => b[i] - u.hp); ok('Misaki: costs 4', S.cost === 6, 10 - S.cost); ok('Misaki: 2 normally, 4 on burning and Chilled', d.join() === '2,4,4,2', d.join()); B.ungodly = 1; U[2].chill = 0; const e = U.map(u => u.hp); S.specials[0].cd = 0; await sp(0); ok('Misaki: Ungodly Flame counts too', e[1] - U[1].hp === 4, U.map((u, i) => e[i] - u.hp).join()); B.ungodly = 0; }

  // 12 Kisaki, through the real EX button code
  go(['kisaki_sw', 'ichika'], [], ['mika']); { const k = S.units[0], ph = S.ph; const L = []; for (let i = 0; i < 3; i++) { B.busy = false; await E.useEx(); await new Promise(r => setTimeout(r, 60)); L.push((k.form || 'normal') + ' cost ' + S.cost); } ok('Kisaki: EX three times in one phase', S.ph === ph && B.act === 0 && S.cost === 8 && !k.form, L.join(', ')); ok('Kisaki: +3 cost next phase', S.nx === 3, S.nx); await E.useSp; E.swapIdx(S, 1); B.busy = false; await E.useEx(); await new Promise(r => setTimeout(r, 900)); ok('Kisaki: another striker\'s EX still ends the phase', B.act === 1, B.act); }

  // 13 Nanami
  go(['nanami', 'ichika'], [], ['mika', 'hasumi', 'azusa']); { let fr = 0, bk = 0; for (let i = 0; i < 2000; i++) { O.units.forEach(u => { u.hp = 200; u.noSw = false; }); E.runEx(S, S.units[0]); O.units[0].hp === 197 ? fr++ : O.units[0].hp === 198 && O.units[1].hp + O.units[2].hp === 399 ? bk++ : 0; } ok('Nanami: the extra hit goes to the front half the time', fr + bk === 2000 && fr > 900 && fr < 1100, `front ${fr}, back ${bk}`); }

  // 14 second player starts with 1 more card
  go(quiet, [], quiet); ok('Duel: both sides start with 4 cards', O.hand.length === 4 && S.hand.length === 4, `${S.hand.length} and ${O.hand.length}`); { const L = []; S.ph = 0; for (let i = 0; i < 2; i++) { E.startPhase(S); L.push(S.cost); E.startPhase(O); L.push(O.cost); } ok('Duel: second side has 1 more cost on its first turn only', L.join() === '3,4,4,4', L.join()); }

  // 15 Standoff: every EX, SP, passive and card in the game, nobody enters or leaves the front row
  { const bad = [], done = { ex: 0, sp: 0, card: 0, ph: 0 }, err = [];
    const run = async (name, a, sa, f, reps = 6) => { for (let r = 0; r < reps; r++) { go(a, sa, ['hasumi', 'tsurugi', 'azusa', 'iori']); B.sides.forEach(X => X.units.forEach((u, i) => u.hp = 60 + (r % 2 ? i : -i) * 9)); B.standoff = 1; B.soStart = 0; const fr = B.sides.map(X => X.units[0].uid); try { await f(); } catch (e) { err.push(name + ': ' + e.message); } if (B.standoff) B.sides.forEach((X, k) => { if (X.units[0] && X.units[0].uid !== fr[k]) bad.push(name + (k ? ' (enemy side)' : '')); }); } };
    const T3 = ['mika', 'ichika', 'koharu'], CD = __T.CD;
    for (const id of Object.keys(UN)) { const d = UN[id]; if (d.sp) { done.sp++; await run('SP ' + id, T3, [id], async () => { S.cost = 10; await sp(0, S.units[1]); }); continue; }
      const al = T3.filter(x => x !== id);
      done.ex++; await run('EX ' + id, [id, ...al], [], () => E.runEx(S, S.units[0], S.units[1])); await run('EX ' + id + ' from the back', [...al, id], [], () => E.runEx(S, S.units[2], S.units[0]));
      if (d.forms) for (const f of Object.keys(d.forms)) await run('EX ' + id + ' ' + f, [id, ...al], [], () => { S.units[0].form = f; E.runEx(S, S.units[0], S.units[1]); });
      done.ph++; await run('phases ' + id, [...al, id], [], () => { for (let i = 0; i < 2; i++) { E.endPhaseCleanup(S); E.startPhase(O); E.endPhaseCleanup(O); E.startPhase(S); } }); }
    for (const k of Object.keys(CD)) { if (['breakoff', 'limit', 'lastresort'].includes(k)) continue; done.card++; const t = CD[k].tg || ''; await run('card ' + k, T3, [], () => CD[k].p && CD[k].p(S, /enemy/i.test(t) ? O.units[1] : S.units[1], { k, id: 1, bonus: 0 })); }
    ok('Standoff: nothing moves the front row', !bad.length, `${done.ex} EX, ${done.sp} SP, ${done.ph} passives, ${done.card} cards; moved: ${[...new Set(bad)].join(', ') || 'none'}`); ok('Standoff: no errors', !err.length, [...new Set(err)].slice(0, 8).join(' | ')); }
  go(['seia', 'mika', 'ichika'], [], quiet); { const a = S.units[0], m = S.units[1]; B.standoff = 1; ex(S, m); ok('Standoff: Seia stays, Mika still gets +2', S.units[0] === a && m.pow === UN.mika.p + 2, m.pow); B.standoff = 0; ex(S, m); ok('Seia switches again once it is over', S.units[0] === m); }

  // 16 +EX power counts half on Hina, not on Ohr
  { const five = ['mika', 'hasumi', 'azusa', 'iori'], big = () => O.units.forEach(u => { u.hp = u.max = 5000; u.sh = 0; u.ctr = 0; }); const hits = (id, pow, o = {}) => { go([id, 'ichika'], [], five); big(); S.units[0].pow += pow; Object.assign(S.units[0], o); const n = __T.FX ? __T.FX.length : 0; let tot = 0; const b = O.units.map(u => u.hp); E.runEx(S, S.units[0]); O.units.forEach((u, i) => tot += b[i] - u.hp); return tot; };
    const set = (id, pow, o) => { const c = new Set(); for (let i = 0; i < 150; i++) c.add(hits(id, pow, o)); return [...c].sort((a, b) => a - b).join(); };
    let v = set('hina', 0); ok('Hina +0: 5-7 hits of 2', v === '10,12,14', v); v = set('hina', 1); ok('Hina +1: every 2nd hit gets it', v === '13,15,18', v); v = set('hina', 2); ok('Hina +2 = +1 per hit', v === '15,18,21', v); v = set('hina', 5); ok('Hina +5 = +2.5 per hit', v === '23,27,32', v);
    v = set('hina', 5, { lrA: 5 }); ok('Hina: Limit Release power counts in full', v === '35,42,49', v); v = set('hina', -1); ok('Hina -1 counts in full', v === '5,6,7', v);
    v = set('ohr', 0); ok('Ohr +0 = 1 each', v === '3', v); v = set('ohr', 1); ok('Ohr +1 = +1 each (not halved)', v === '6', v); v = set('ohr', 2); ok('Ohr +2 = +2 each (not halved)', v === '9', v); v = set('mika', 2); ok('Mika +2 still full', v === String(UN.mika.p + 2), v); }

  // 17 Azusa: the cost comes back 2 times per phase, also for the player's button
  { go(['azusa', 'mika', 'ichika'], [], quiet); const A = __T.A, L = [], sw = () => { S.cost = 5; A.swap(S.units[1].uid); L.push(S.cost); }; S.human = true; S.bot = false; for (let i = 0; i < 4; i++) sw(); E.endPhaseCleanup(S); E.startPhase(S); sw(); ok('Azusa: free, free, 1, 1, next phase free', L.join() === '5,5,4,4,5', L.join()); }
  return R;
};
