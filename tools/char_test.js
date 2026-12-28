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
  { const L = []; let k; go(['kisaki_sw', 'ichika'], [], ['mika']); k = S.units[0]; for (let n = 0; n < 3; n++) { if (n) { go(['kisaki_sw', 'ichika'], [], ['mika']); const q = S.units[0]; q.form = k.form; q.bz = k.bz; k = q; } const c0 = S.cost; B.busy = false; await E.useEx(); L.push([B.act, c0 - S.cost, S.units.map(u => u.sh).join('/'), S.nx, k.form || 'normal'].join(' ')); await new Promise(r => setTimeout(r, 900)); }
    ok('Kisaki: every EX ends the phase, all get 2 Barrier, +1 cost next phase', L.length === 3 && L.every(x => / 2\/2 1 /.test(x)) && L[0].includes(' 2 2/2') && L[1].includes(' 0 2/2') && L[2].endsWith('normal'), L.join(', ')); ok('Kisaki: the phase has ended', B.act === 1, B.act); }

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

  // 18 Dec 28 sheet: cards, students, enemies
  { const has = k => S.disc.some(c => c.k === k), play = async (k, t) => { S.cost = 10; S.disc = []; S.hand = [{ id: 9e5 + Math.random(), k, pm: 0, ph: 0, bonus: 0 }]; const c = S.hand[0]; B.act = 0; E.playCardNow(0, t); return c; };
    for (const k of ['emerg', 'retri', 'tea']) { go(['ichika'], [], quiet); S.human = true; S.bot = false; await play(k); ok(`${k}: single use, not in the discard pile`, !has(k)); }
    go(['ichika'], [], quiet); S.human = true; S.bot = false; await play('fsa'); ok('Full Speed Ahead still goes to the discard pile', has('fsa'));
    go(['ichika'], ['koharu'], quiet); S.human = true; S.specials[0].cd = 3; await play('train'); ok('Training: cooldown -2', S.specials[0].cd === 1, S.specials[0].cd);
    go(['ichika'], [], quiet); S.human = true; S.deck = [{ id: 1, k: 'heat', pm: 0, ph: 0 }]; await play('shootp'); ok('Shooting Preparations: 3 Rapid, draw 1', S.hand.filter(c => c.k === 'rapid').length === 1 && S.deck.filter(c => c.k === 'rapid').length === 2);
    go(['ichika'], [], quiet); S.human = true; await play('uv', S.units[0]); ok('Perfect UV Protection: 4', S.units[0].sh === 4, S.units[0].sh); }
  { go(['tpvet', 'ichika'], [], quiet); O.units.forEach((u, i) => { u.hp = 10 + i; u.sh = 5; }); const t = O.units[O.units.length - 1], h = t.hp; ex(); ok('Veteran Tea Party Officer: 1 true damage', h - t.hp === 1 && t.sh === 5, h - t.hp); }
  { go(['ichika'], [], ['pzl', 'pzs']); const z = O.units[0]; O.effects = []; const end = () => E.endPhaseCleanup(O), st = () => E.startPhase(O); end(); ok('Perorodzilla: 99 Barrier while not alone', z.sh === 99, z.sh); st(); ok('... gone at its next phase', z.sh === 0, z.sh); z.sh = 5; end(); st(); ok('... other Barrier goes too, nothing stacks', z.sh === 0, z.sh); O.units.length = 1; const h = z.hp; end(); ok('... alone: a small one comes, 3 damage', O.units.length === 2 && h - z.hp === 3, h - z.hp); }
  { go(['ichika'], [], ['statue']); const z = O.units[0]; z.max = 10; z.hp = 10; E.runEx(O, z); ok('Statue: HP + Barrier = max HP', z.hp === 8 && z.sh === 2, `${z.hp}+${z.sh}`); z.sh = 1; E.runEx(O, z); ok('Statue: tops up what was broken', z.hp + z.sh === 10, `${z.hp}+${z.sh}`); }
  { const e = __T.ENC, names = f => [...e[f].battle, ...e[f].boss].map(b => b.n), bs = f => e[f].boss.find(b => /Perorodzilla/.test(b.n)); ok('Perorodzilla: 1 small in Round 2, 3 small + effect in Round 3', bs(2).u.length === 2 && !bs(2).fx && bs(3).u.length === 4 && bs(3).fx[0] === 'oxygen');
    ok('Every enemy exists', Object.values(e).every(r => [r.first, ...r.battle, ...r.boss].filter(Boolean).every(b => [...b.u, ...(b.sp || [])].every(x => UN[x.id || x])))); }

  // 19 perks, in a real run battle
  { const M = __T.META, keep = M.perks, run = async (pk, team = ['ichika'], hp = {}) => { M.perks = Object.fromEntries(pk.map(k => [k, 1])); __T.A.newRunGo(); const R = __T.RUN; R.st = team.map(id => ({ id, hp: hp[id] || UN[id].hp, max: UN[id].hp, pos: -1 })); R.fight = { type: 'battle', enc: { n: 'Test', u: ['drum'] } }; R.pre = JSON.stringify(R.st); __T.beginRunBattle(); await new Promise(r => setTimeout(r, 30)); B = __T.B; S = B.sides[0]; const c0 = S.hand.map(c => E.cc(S, c)); __T.A.ohStart(); await new Promise(r => setTimeout(r, 30)); return [S, c0, S.hand.map(c => E.cc(S, c))]; };
    const sum = a => a.reduce((x, y) => x + y, 0), P = u => u.pow; let q;
    const t2 = ['ichika', 'mika'];
    [q] = await run([]); ok('No perks: 3 cost, no Barrier', q.cost === 3 && !q.units[0].sh, q.cost);
    [q] = await run(['bi1'], ['ichika'], { ichika: 3 }); ok('Battle Intermission I alone: +1 HP', q.units[0].hp >= 4, q.units[0].hp); const solo = q.units[0].hp;
    [q] = await run(['bi1'], t2, { ichika: 6, mika: 5 }); ok('Battle Intermission I with 2: nothing', q.units[0].hp === 6 && q.units[1].hp === 5);
    [q] = await run(['bi2'], t2, { ichika: 6, mika: 5 }); ok('Battle Intermission II: one of them +1', q.units[0].hp + q.units[1].hp === 12);
    [q] = await run(['bi3'], t2, { ichika: 6, mika: 5 }); ok('Battle Intermission III: all +1', q.units[0].hp === 7 && q.units[1].hp === 6);
    [q] = await run(['sh1'], t2); ok('Sturdy Armor I: 1 on one ally', q.units[0].sh + q.units[1].sh === 1); [q] = await run(['sh2'], t2); ok('Sturdy Armor II: 1 on all', q.units.every(u => u.sh === 1)); [q] = await run(['sh3'], t2); ok('Sturdy Armor III: 2 on all', q.units.every(u => u.sh === 2));
    [q] = await run(['dmg1'], t2); ok('Damage Boost I: not with 2', P(q.units[0]) === UN.ichika.p); [q] = await run(['dmg1']); ok('Damage Boost I: alone +1', P(q.units[0]) === UN.ichika.p + 1); [q] = await run(['dmg2'], t2); ok('Damage Boost II: only Ichika', P(q.units[0]) === UN.ichika.p + 1 && P(q.units[1]) === UN.mika.p); [q] = await run(['dmg3'], t2); ok('Damage Boost III: all', P(q.units[1]) === UN.mika.p + 1);
    let a, b; [q, a, b] = await run(['sw1']); ok('Swift Action I: 1 card 1 less', sum(a) - sum(b) === 1, `${a} > ${b}`); [q, a, b] = await run(['sw2']); ok('Swift Action II: all 1 less', b.every((x, i) => x === Math.max(0, a[i] - 1)), `${a} > ${b}`); [q, a, b] = await run(['sw3']); ok('Swift Action III: all 2 less', b.every((x, i) => x === Math.max(0, a[i] - 2)), `${a} > ${b}`);
    [q] = await run(['rein']); const c1 = q.cost; E.startPhase(q); ok('Reinforcements: +1 cost every phase', c1 === 4 && q.cost === 5, `${c1}, ${q.cost}`);
    ok('Perk tree: 26 perks, all parents exist', __T.PERKS.length === 26 && __T.PERKS.every(p => p.pa.every(k => __T.PERKS.some(x => x.k === k))), __T.PERKS.length); M.perks = keep; }
  // Malkuth: 10% of max or current HP, the higher one, on the front enemy
  { const f = async (hp) => { go(['malkuth'], [], ['mika', 'hasumi']); const m = S.units[0]; m.max = 22; m.hp = hp; O.effects = []; O.units.forEach(u => { u.hp = u.max = 60; u.ctr = u.rbd = u.sh = 0; }); S.cost = 10; B.busy = false; await E.useEx(); const r = O.units.map(u => 60 - u.hp); await new Promise(x => setTimeout(x, 900)); return r.join('/'); };
    const a = await f(22), b = await f(12), c = await f(10), d = await f(44); ok('Malkuth: full HP 4+2 front, 1 back', a === '6/1', a); ok('Malkuth: 12 HP 4+2', b === '6/1', b); ok('Malkuth: below 11 HP 1+2, front only', c === '3/0', c); ok('Malkuth: 44 HP, Overflow x1.5: 6+4 front', d === '10/2', d); }
  // 20. VS speech bubbles
  { const A = ids => ids.map((id, i) => ({ id, i })), f = (a, b) => __T.vsLines(A(a), A(b)), s = r => r.map(l => (l.en ? 'E:' : 'P:') + l.w.id).join(' ');
    ok('VS lines: every id is a real character', __T.VSL.every(l => __T.UN[l[0]] && (!l[1] || l[1].every(k => __T.UN[k])) && l[2]));
    ok('VS lines: enemy first, then the one she talks to', s(f(['ichika', 'hina'], ['megu', 'spkasumi'])) === 'E:spkasumi P:hina', s(f(['ichika', 'hina'], ['megu', 'spkasumi'])));
    ok('VS lines: two bubbles in a row', s(f(['izuna'], ['akemi'])) === 'E:akemi P:izuna P:izuna'); ok('VS lines: Hina without Kasumi is silent', f(['hina'], ['akemi']).length === 0);
    ok('VS lines: Ichika meets Ichika', s(f(['ichika'], ['ichika'])) === 'E:ichika P:ichika'); }
  return R;
};
