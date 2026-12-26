# Handoff: Perpetual Summer Vacation (personal fan remake)

Upload `Perpetual_Summer_Vacation.zip` (the whole project folder zipped) to a new chat and say: "Continue the project from this handoff." The zip holds this note, `index.html`, the card art and every reference screenshot.

## What this is
A personal-only remake of the Blue Archive event card minigame *The Justice Task Force's Perpetual Summer Vacation* (正義実現委員会の終わらない夏休み, event "Summer Sky's Promise"). The event can't be played anymore. It's never shared or published. The card art comes from the owner's own files: a wiki PDF she downloaded, extracted into `assets/cards/`.

The goal is the original game experience, then an Android app.

Claude Code declined to keep developing it, so the work happens in claude.ai chat. The owner uploads `index.html`, Claude edits and tests it, and the owner drops the new version back into the project folder.

## Owner's setup
- Windows PC, PowerShell, Chrome. Project folder `Perpetual_Summer_Vacation\`.
- She plays at http://localhost:8000, started with `python -m http.server 8000` in that folder. After replacing `index.html`, use Ctrl+F5.
- Thai keyboard: write `$HOME` instead of `~`.

## Project folder
- `index.html`: the whole game, one file.
- `assets/cards/<key>.webp`: 135 card images. The key is the game id with `:` written as `__`, e.g. `u__ichika.webp`, `c__fsa.webp`, `e__dehyd.webp`. `assets/manifest.js` lists them as `window.BUNDLED_ART`.
- `data/wiki_card_data.txt`: raw wiki text for every card. Most numbers are missing there and show as "BasePower".
- `reference/screens/` + `reference/NOTES.md`: 67 screenshots of the real game, with a description of every screen.
- `reference/screens_extra/`: 61 more screenshots sent on Dec 7, in 4 folders (`1_rest_reward_switch`, `2_event_place_student`, `3_opening_hand_equip_swap`, `4_enemy_attack`). They are described under "Still to do" item 1.
- `reference/screens_extra/6_perk_tree/`: frames of the whole perk tree from the video (12:37-12:56), in time order.
- `reference/effects/` + `reference/EFFECTS.md`: frame-by-frame captures of every animation, with timings.
- `assets/cards/cardbg_student.webp` / `cardbg_enemy.webp`: empty card backgrounds (crystal student one, grey enemy one) used to make cards for the new characters.
- `legacy_cards/`: json5 cards and characters from Lily's earlier (failed) math card game. Kept for reference only; NOT in the game (no art). Lily wants to be asked before any of them come in.
- `CLAUDE.md`: an older plan from the Claude Code days.

## Code map (inside index.html, one `<script>{...}</script>` block)
- **Helpers:** `sleep(ms)` scales with `SPD` (x2 speed); `D(ms)` gives an animation duration; the CSS var `--sp` scales CSS animation times.
- **Battle helpers:** `hit/heal/shield/buff`, `retreat`, `summon`, `swapIdx`, `switchRandom`, `emit(side, event, ...)`, `eqHook`, `draw`, `gen`.
- **Data:**
  - `UN`: students, specials and enemies, with fields n, s, jp, hp, c (cost), p (power), cd, tags, ex text with `{p}`, exf, ps, ai, lock, and `on` hooks (start, end, afterEx, afterSp, damaged, allyDamaged, foeRetreat, toFront, equipPlayed, gameStart, dead).
  - `EF`: special effects.
  - `CD`: cards. `t` is spell, equip, zone or supply. `tg` targets are ally, allyBack, allyOther, allyEq, enemyBack, front, anyStriker or special. Equipment hooks return true when they trigger, which uses 1 durability.
  - `ENC`: encounter pools per round (`first`, `battle`, `boss`).
  - `PERKS` (the real tree shape, see Done), `STARTER` deck.
- **Engine:** `startBattle`, `startPhase` (cost = min(10, 2+phase)), `playCard` (animated wrapper) → `playCardNow`, `useEx`/`useSp` (async, animated), `endPhase`, `enemyPhase` (the front enemy uses its EX, a locked front swaps an able ally in, then specials fire), `checkEnd`.
- **Map:** `RUN.map={cols,edges}` is a graph: 7 columns (stage 7 = boss), 1-3 lanes each, edges never cross (`link`/`linkAll`). `RUN.path[c]` = lane picked in column c, `RUN.node` = next column. `mapInfo()` gives node states (ex explored, av available, fu reachable later, gr out of reach). `renderMap` draws a 3530px strip on the 1280×720 stage, panned by `mapCam(k)`; `mapPick` pans (~0.6 s) then calls `goNode`. `mapArt(fl)` generates the beach (seeded per round, cached in `MAPART`). `fixRun` converts saves from the old list map.
- **Run flow:** `goNode`, `beginRunBattle` (VS intro first), rewards (normal battle 3 picks, boss 1), events, rest, `endRun` (pamphlets to META).
- **Duel:** pass-and-play draft of 3 strikers + 1 special each.
- **Board slots:** every unit has a fixed `pos` (its slot). `S.units[0]` is still the front in the logic, but cards render in slot order (`byPos`), and the front card is just raised in its own slot (`.bu.f`, `--ry`: yours up, the enemy's down toward the middle). `summon` gives the first free slot (`freePos`). `writeBack` keeps slot order. Front changes by a switch are found in `render` (`frontSwaps`, `B.lastF`) and play `frontFX` (white burst, flip to a dark back, land raised with a white ring).
- **Rendering:** the battle board is a 1280×720 `.stage` scaled by `--k` (`fitStage`). `renderBattle`, `buHTML` (board card), `ssHTML` (special), `efHTML` (special-effect slot: grey card with a round star), `handHTML` (fanned hand, `data-cid`, `HIDE` set), `panelHTML` (left detail panel with skill names and flavour text from `SKN`, parsed from the wiki file), `cardFace` (a full card face for big rows), `primaryOf` (one big bottom-right button: End Phase / Use Card / Use EX / Replace / Use SP / Confirm, also on the Space key). Targeting: tap a target (tick) → Confirm.
- **Opening hand:** `B.opening` shows the 4 cards big over a teal band (`openDeal` flies them in), **Draw Again** once (`A.ohDraw`), **Start Game** / Space (`openEnd` flies them into the hand), then choose-front, then the My Phase banner. Duel mode keeps the old small redraw button.
- **Overlays (`OV`):** run screens are drawn by `ovHTML()` as a second 1280×720 stage on top of the board or the map. `OV.t` is `reward` (state in `RUN.rw`: `opts`, `sel`, `rr`/`rrMax` rerolls), `event` and `place` (state in `RUN.ev`: `k` student, `cards`, `st`), `rest` (`RUN.rest.who` = the art shown), `remove`, `restfx` (green glow + TOUCH). Space presses the overlay's main button, Esc closes its detail panel. `A.cont` reopens the right overlay from a save.
- **Animations** (`#fxl` overlay layer): `ghostOf`, `animEx`/`landEx` (purple shards + swirl for Gehenna / Prefect Team / Hyakkiyako students; enemies tilt ~40° toward the target, beam ring, orange glow, fireball), `animSp`, `animPlay` (equipment: a card back flies over the student, flips face up, shrinks into her; the new equipment icon pops in), `animDeal`/`animQuick`, `openDeal`/`openEnd`, `startShieldFX`, `frontFX`, `flipOut` (knockout), `phaseIntro` (banner + big draw), `vsIntro`, and `hitFX/healFX/shieldFX/textFX` via `flushFX`.
- **Meta / title:** `META` (v3; v2 saves get every old perk refunded, toast on load): `pam`, `perks`, `perkOn`, `col` (album: `u:id` / `c:key`, filled by `collect()` on every `save()`), `st` (stats: wins, r1-r3, clears, recruits), `tk` (claimed tasks), `best`, `sweep`. `renderTitle` + `albumList` + `sleeve`; `TASKS`. Perks: `PERKS` nodes (`k`, `n`, `x`, `ic` pdmg/pdef/pspk, `col`, `row`, `c`, `pa` = parent keys, all must be active, `lv`), `perkLv(prefix)`, `perkN(prefix)` (count, for `ti`/`opt`), `pkNeeds`/`pkOpen`, `rrMaxNow()` (1 + Tactical Inventory), `rmLim()` (2 + Optimization), `recallHp`, `ichSub()` (Ichika's sub skill power/threshold), `renderPerks` (branch lines drawn from `pa`, Tea Party stamp `TEACUP` on activated nodes, white Activated box), `A.psel`/`A.pact` (Space).
- **My Cards / detail:** `MC` state (`openMC({title,cards,team})`, `mcHTML`, sort `SORTS`), `DV` state (`openDV(list,i)`, `dvHTML`, `dvBody`, fold keys `ex`/`ps`/`c`).
- **Activation FX:** `psv(u,fn)` wraps every passive / equipment / on-front / damaged / dead hook and queues a `psv` FX (yellow swirl `.ysw` + `.ygl`) before that hook's own effects; `.bfl` blue flash at the start of `animEx` (players) and `animSp`.
- **Test tools** (`tools/`, run from outside the game folder): `python tools/duel_bot.py <duels>` plays random duels (bans, random or loaded decks, full battles). start a server in the game folder (`python -m http.server 8123`), then `python tools/run_bot.py <runs> fast <maxsteps> [god]` (Playwright; `PERKS=1` env turns every perk on; `slow` instead of `fast` runs with animations), `tools/shot.py out.png "<js>"` for a screenshot, `tools/frames.py` + `tools/sheet.py` for animation frame sheets. `tools/bot.js` is the in-page bot (`__botStep`).
- **Testing:** `window.__FAST=1` skips all animation. `window.__T` exposes `A` (actions), `B`, `RUN`, `SCREEN`, `OV`, `UN`, `CD`, `ENC`, `setRun`, `beginRunBattle`, `rewardScreen`, `eventScreen`, `restScreen`, `rewardOpts`. Test bots pick a target with `A.unit(uid)` / `A.spsel(uid)`, then `A.confirm()`. Overlay actions: `rwsel/rwok/reroll/skipCard`, `evsel/evok/evskip`, `plsel/plok/plskip`, `restheal/restrecall/restrm/restskip/restback`, `rmsel/rmok/rmback`, `touch`, and `ohDraw/ohStart` for the opening hand.
- **Tags:** units keep short ids in `tags`; `TAGNM`/`tagN`/`tagLine(d)` print the in-game names (#Striker#Trinity#Justice Task Force). `psTxt(d,p)` fills `{p}`, `{s}`, `{t}` in passive text (`sub`/`subT` on the unit).
- **Battle start FX:** `startFX()` runs after Start Game: `startPerkFX` (big yellow sweep over your row when a game-start perk applies, `B.startPk`), then `startShieldFX` (`B.startSh`); `B.sfx` hides choose-front meanwhile. Choose-front: `pfLift()` (cards lift out of their slots, board cards get `.pfh`), `pfBack()` (ghosts fly back to the slots, then My Phase).
- **Saves:** localStorage keys `acnsv2_run`, `acnsv2_meta`, `acnsv2_spd`.
- **Card body:** every card face is a white card (`<i class="cw">`) with the art inset (`.art.ca`), because the art files are only the picture with its notch. Used by `handHTML`, `cardFace` and `flyCard`.
- **Speed:** `SPD` is 1, 2 or 3 (`A.spd` cycles, saved in `acnsv2_spd`); the button turns gold at x3.
- **Map scrolling:** `MAPX` = where the player dragged the strip (null = follow the next stage). Drag (pointer events, a drag never clicks a stage), mouse wheel and ←/→ pan it, clamped to `MAPMAX`; `mapPanTo`, `mapSet`; a "Back to the next stage" pill (`A.mapcenter`) shows while it's off. `mapPick` pans from wherever the player left it.
- **Deck Builder:** `META.decks` = `[{id,name,st,sp,cards,at,used}]`, `META.dsort` (`used`/`name`/`new`). Screens `decks` (`renderDecks`: 2-wide grid + dashed "+" tile, sort pill) and `deckedit` (`renderDeckEdit`: team slots + deck on the left, Students / Cards pool with filters on the right, name `<input id="dkname">`). State `DK={ctx:'builder'|'duel',pl,pick,gate,ed,tab,ft}`; `ed={id,src,name,st,sp,cards,dirty}` (`newEd`). Rules: `DK_MAX_ST` 4, `DK_MAX_SP` 2, 10-30 cards, 3 copies, club cards need a student of that club (`cardOk`, `edCheck` gives the problems). Actions `dkopen/dksort/dknew/dkedit/dkadd/dkrm/dkinfo/dksave/dkdup/dkdel/dkexit/dkclr`. `render()` now keeps the scroll of any element with `data-sk`.
- **Duel:** `DUEL={st:'ban'|'build',nb,bans:[[],[]],sel,ok,p}`. `banN()` = ceil(roster / 8), 1 to 3 each. Shared ban screen (`renderDuel`): P1, P2, P1, P2, Undo, both Confirm. Then `duelBuild(0)` → pass gate → Player 1's editor (`DK.ctx='duel'`: Load Deck → the deck list in pick mode, a loaded deck is a working copy with banned students removed; Save as Deck; Ready) → `duelBuild(1)` → `duelStart()`. Ready on a loaded deck adds 1 to that saved deck's `used`.

- **Dec 2026 units / mechanics:** `pw(u)` power incl. `nxLive`; `heal` has no cap (overheal; rest stops and Recall keep their own caps); `hit` +1 vs `exp` (Exposed), counts `A.hitN`, emits `dealtHit`; `backsT` = targetable back row (skips `sub`, Kokoro/Kotone submerged). Unit fields `nx/nxLive` (+power on next EX), `exRed`, `exp/expBy`, `chill` (1 dmg per stack at phase start, then -1), `sub`, `form` (`uDef(u)` merges `d.forms[form]`, e.g. Kisaki `banzai`, Kokoro/Kotone `surf`). `startPhase` adds `S.nx` (extra cost next phase), resets `S.noEx`. `runEx` is the one place an EX runs (players and enemy AI). `stChips(u)` = the small status chips on board cards. `slashFX` = Nanami's sword swish (`anim:'slash'`). `intent` fn on Malkuth for her two attack modes. Rosters `NEW_S`, `NEW_P`, `DECA`; `eventScreen` picks 50/50 original vs new; R2 battle "Ein, Sof and Ohr", R3 boss Malkuth + all three.
- **New-character art:** `PORTRAITS` (id → wiki path under `WIKI_ART`, crop overrides, `enemy` bg), `composeCard(sprite,bg,o)` (finds the head, crops the upper body on the card bg, clipped to the card shape), `wikiArt(all)`, `exportArt()` (every loaded image → `assets/cards/*.webp` + a new `assets/manifest.js` in one zip). Buttons on the Card Art screen: Get new character portraits / Export art pack. The wiki images CORS-fetch fine from any page; the sandbox shell can't reach them, test with a Playwright route.
- **Infinite Tower:** a climb is a `RUN` with `RUN.tw={floor,picks,got,perks,hp,pow,stage,buffs,bsel,best,src,name}`, saved in `acnsv2_tower` (`save()` picks the key, `loadTower`/`dropTower`), so a normal run and a climb can both be saved. Floor n uses round `twRound(n)` ((n-1)%3+1) for `RUN.fl` (map art, `ENC`). Floor start = the deck editor with `DK.ctx='tower'` (`twEditor`, gate screen, Load Deck / Save as Deck / Climb → `twGo`: heals to max, keeps overheal, rebuilds `RUN.st/sp/deck`). `dkMax()` = 30 + `tw.picks`, `dkCopies(k)` = 3 + cards of k picked; `twGot(k)` counts reward/event cards. Boss win → `towerFloorPaid` (pamphlets `twPam(n)` = 50 + 10(n-1) straight into `META.pam`, `META.tower.best`), the usual 1 card pick, then `advance` → `towerFloorEnd` → overlay `OV.t='tbuff'` (`twBuffOpts`: an unowned perk (next level of a line, Ichika-only perks skipped without Ichika) and stat boosts, `TW_CAP` +3 HP / +1 power per student; when none is left the slot is a Card Pick or Card Removal) → `twBuffTake` → `towerNextFloor`. `perk(k)` also reads `tw.perks`; `stuMax` adds `tw.hp`; `beginRunBattle` adds `tw.pow`. Loss / End Climb → `towerOver`. `META.tower={best,climbs,last,reached}`. Map: Buffs + End Climb replace Retry / Settlement. Test: `tools/tower_bot.py <floors> <climbs> [god]` (server on 8123) (bot knows the tower via `window.__botTower`).
- **Stats:** `META.st` (runs, wins, losses, clears, r1-r3, recruits, pamGot, flawless, cNoRest/cLone/cNoPerk/cLight challenge clears, sweeps, x3, upgrades), `META.cs[id]={used,wins,ex,dmg}` per character (`CUR` = the unit whose EX/SP is running, so `hit` can credit damage; `B.cs` per battle, flushed by `battleStats`), `META.tower` (+floors, buffs), `META.duel` (played, p1, p2, bans, picks). Run challenges tracked in `RUN.ch`. Screen `stats` (`renderStats`, tabs `STT`).
- **Badges:** `ACH` (k, c category ms/ch/cr/tw/bd, n, d, p pamphlets or none, v() progress, g goal), `META.ach` = claimed. Screen `ach` (`renderAch`, `ACHT`). Title box: Tasks / Badges / Stats / Perks.
- **Sandbox:** `SB` = `META.sbx` {me, en:{kind enc|team, i, team}, ctrl ai|you, cheat:{cost,god}}; `SBENC` = every encounter. Screen `sbx` (`renderSbx`), deck editor with `DK.ctx='sbx'` (no card minimum or club rule, 60 cards, 9 copies). AI fights = a throwaway `RUN.sb` (never saved), 'you' fights = duel mode with `B.sb` and no pass screens. `B.sb` skips stats/album. Wrench button in battle → `sbTools` (cheats, `sbCards` add any card, `sbUnits`/`sbUnit` edit HP/power/statuses).
- **Statuses:** `giveSt(u,k,n,t)`: `rg/rgt` Regen, `ctr` Counter (20%×level dodge + hits back for its power, -1 level per own phase), `rbd` Rebound (enemy skills nullified, half back), `bld` Blinded (no EX; ticks at end of own phase), `flm` Ungodly Flame (1 dmg and -1 power at own phase start), `sdn` Showdown (other side can't switch while it's in front). Reactions only fire on enemy EX/SP (`CUR`). Used by Shiba Seki Ramen (Regen), Squad Formation (Counter), Divinely Calculated Move (Blind, now cost 3 / 1 dmg), Steel Continent (Rebound, now 2 shield), Endless Light (Flame). Showdown: sandbox only for now.
- **Card upgrades:** `CD` is a Proxy over `CD0`: `CD['key+']` is made on demand by `mkUp` (equipment +1 durability, cost ≥1 → -1 cost, the 0-cost Smile / Part-time Job / Closed for Inspection get +1 via `UPX`). `Object.keys(CD)` still lists base cards only. `upOk(k)`, `baseK(k)`; art for `+` cards uses the base art; purple "+" badge (`.upb`). Sources: Short Rest "Upgrade Card" (`restup`, overlay `upg`), reward picks (15% each), event cards (20%), Tower buff "Card Upgrade".
- **UI:** equipment durability pips (`.eqr .dp`), combat log panel (`logp`, log entries are `{t,ph,n}`, read with `logT`), drag-to-play (`DRG`, pointer events; drop on a target or above the hand; tap still works), deck tile covers (`deck.cov`, `deckCov(d)`, "Cover" mode in the editor).

## Done
- Real roster, cards, effects, HP, costs and cooldowns from the wiki.
- Numbers checked against videos (Ichika's were perked, see the fourth chat: base power 3, heal 0): Ichika power 4, heals 2 at HP ≤ 5; Nagisa EX 5; Rocket base 1; Dart 3; Izuna SP 2; Cold Analysis 3 shield / +1 power and 1 HP; Izumi and Junko 1; Haruna 1~2; first fight is a 3 HP enemy dealing 1.
- Run structure: 3 rounds × 7 stages, a random boss pool per round, first stage always "Unexpected Uninvited Guest", choose-front at battle start.
- Landscape battle board (done by Claude Code).
- Every animation from EFFECTS.md, plus the VS screen and x2 speed.
- Duel mode. Bot-tested with no errors.
- Illustrated branching map (Dec 7): beach art, pill nodes, Explored! tags, teal/grey arrows, top bar (back, Exploration Round N, info, Perk ON/OFF, settings, home), bottom bar (My Cards with team + deck, legend, Retry = start the run over, Settlement = end the run and get pamphlets), pan on pick. Perks screen has an ON/OFF switch, stored per run in `RUN.perkOn`. Bot-tested: 15 full runs, no errors.

- Dec 7 screens (second chat): front student raised in her own slot (switching only changes which card is raised, with the flash-and-flip), opening-hand screen (Draw Again / Start Game), Select Reward screen (cards over a teal band, Roll Again n/max, Skip / Confirm, detail panel), Event "Available Rewards" (student + 2 cards) then "Place the new student" (pick a slot, Choose; an occupied slot replaces that student), Short Rest scene (Recover All HP / Recall All Retreated / Remove Card, Skip, back button, green glow + TOUCH), equipment card flight, enemy attack (tilt, beams, fireball, cyan badge), purple EX, starting shield 2 as a perk (blue crystal burst), enemy special-effect slot as a star card, "Send a Student to the Front" + **Replace**, skill names / flavour text / "Attack Type" in the detail panel. Bot-tested: normal, god-mode (full 3-round clears) and all-perks runs, plus an animated run at x2. No errors.

- Dec 7 (third chat): bug fixes (reward cards no longer replay their entry animation when tapped, only on open / Roll Again / next pick; HP above max such as Limit Release now carries over after battles and Recover All HP never lowers it). Yellow swirl on any passive / equipment / effect that actually does something, blue flash when an EX or SP fires. Draw Again flips the 4 cards face down and fans them into the deck, then deals again; the 4 cards flip together. **My Cards** panel (team row + specials, every card, Card Type / Cost / Name sort + direction) and the **big detail view** (card left, header + fold-out skill sections right, arrows / ← → step through, Esc closes), also used for battle piles and the album. **Title screen** (album binder of everything you've owned, Tasks, Perks with Perk ON tag, Gameplay Guide, Reward List, New / Continue / Sweep, Duel and Card Art kept as small buttons). **Justice Report** perk tree.

- Dec 7 (fourth chat): **real perk tree** from the video (12:37-12:56): hub (1) → 3 columns (15) → 3 (30) → hub (50) → 50 → 75 → hub (90) → 100 → 100 → Tactical Inventory (100) → Optimization (110) → Quick Draw (150) → Optimization (150). Columns: HP Boost / Damage Boost / Shield Boost, then Revival Boost / Recovery Boost / a utility perk. Nodes have no level badge; activated nodes get a red Tea Party stamp; lines are dark; the side panel shows a white "Activated" box with the stamp. Rerolls now 1 + 1 per Tactical Inventory (4 hubs → 5/5 like the clip), Remove Card 2 + 1 per Optimization (4 with perks, as the wiki says), Recall at half HP (wiki) unless Revival Boost. **Unit fixes** from Lily's detail screenshots: Ichika power 3 and sub skill power 0 (the old 4 / heal 2 came from a perked run: HP Boost Lv3 = Ichika 11 HP, Recovery Boost Lv3 = heal 2, a cost perk = EX cost 1), Nagisa 4, Iori 4; in-game English skill names / flavour for Ichika, Mika, Seia, Nagisa, Hifumi, Shizuko, Iori, Hanako (Lewd Strategist); passive texts reworded to the game's; Shizuko's cheaper card is discarded at the end of the phase. Every HP / cost / cooldown / tag checked against bluearchive.wiki (all matched; enemies got their missing tags: Helmet, Kaitenger, Gourmet Research, Hot Springs, Kronos, Pursuer). Full club names everywhere. Choose-front lift-out / fly-back and the battle-start yellow sweep (x13-15). Bot-tested: normal, god, all-perks and an animated all-perks run, no errors.

- Dec 7 (fifth chat): **card body** (white card behind every card's art, like the real hand), **map scrolling** (drag / wheel / arrows, "Back to the next stage"), **x3 speed**, **Deck Builder** (title button under Continue; saved decks 2 per row, "+" at the end, sort by Most Used / A-Z / Newest; up to 4 strikers + 2 Specials, 10-30 cards, 3 copies, club cards need a matching student; rename, save, duplicate, delete), **Duel setup** (shared ban screen: ceil(roster/8) bans each, max 3, alternating, Undo, both confirm; then Player 1 builds or loads a saved deck and tailors it, then Player 2; bans apply to both). Bot-tested: 20 random duels, an animated x3 run and god-mode full runs, no errors.

- Dec 7 (sixth chat): **23 new characters** (15 swimsuit students, Kokoro, Kotone, Sayuri, Nanami; Malkuth, Ein, Sof, Ohr as run enemies and playable in Duel) with Lily's kit changes, named skills, 2-3 cards per new club + 1 per one-student club, overheal, Ichika min heal 1 everywhere, status chips, Nanami's slash, 50/50 recruits, album entries, wiki portrait cards + art pack export. Duel roster 38 → 3 bans each. Bot-tested: duels, runs, every new EX/SP/card (`t_new.py`), no errors. All decisions are in `notes/decisions_dec7.md` (outside the game folder in the work dir; summarised here).
- Dec 7 (sixth chat, part 2): **Infinite Tower** as above (stat caps +3 HP / +1 power, pamphlets rising per floor, climbs resume from Continue in the Tower menu). Bot-tested: god-mode climbs to floor 6, normal climbs, resume at each stage (map, buff choice, floor-start deck), plus the usual run / duel / kit tests. No errors.
- Dec 7 (sixth chat, part 3): Badges (paid + badge-only), Stats screen, Sandbox, statuses, card upgrades, durability pips, combat log, drag-to-play, deck covers. Bot-tested runs / duels / tower / sandbox, no errors.

- Dec 8 (seventh chat): **bundled art for every new card** (43 files in `assets/cards/`, manifest now 178). Source: extracted JP game files mirrored on GitHub (`benx1n/BAAssetBundlesJP-Assets`). The wiki can't be reached from Claude's sandbox. 17 swimsuit/Odyssey students = their in-game collection busts, cut out (isnet-anime) and put on `cardbg_student`. Nanami, Sayuri, Malkuth, Ein, Sof, Ohr = their spine body pieces with the face from their official portrait aligned on top (Malkuth has no hat: it's a separate piece). Water Cloud = Ayane (Swimsuit)'s EX icon, Hammock = the café hammock. The 18 new spell cards = the mint spell template with a café item / icon in the circle (ramen table, reward box, masked Shiroko, Arius skull book, Arius Squad faces, ice-cream truck, strategy table, sakura vase, ice-cream set, scuba pack, lifeguard tower, fish crates, Decagrammaton shield droid, Decagrammaton sigil, book pile, omikuji box, Shanhaijing gate, Millennium Prison). The "Get new character portraits" button is no longer needed (it only fills cards that have no art).

- Dec 8 (eighth chat, same day): fixes + changes.
  - Equipment durability is the white number on the yellow icon again (the old pips used class `.dp`, which clashed with the info panel's `.dp` and made the long teal bar). The OVERHEAL chip is gone.
  - Badge portraits are zoomed so the face is centered (`.aci>i` background-size/position). Album: `albdet` finds the clicked card by key (it used to open Ichika every time).
  - Title: buttons sit in `.tbtc`, a scrollable column, so new buttons never overlap the logo. The logo is one line per word group.
  - Bottom-right `.cstrip` triangle is smaller, darker and has fainter stripes, closer to the original.
  - Events: pick the student (she goes to placement, no cards) OR the two cards (clicking either card selects both). Confirm stays disabled until one is chosen. `OV.sel` is 'u' or 'c', and `OV.info` is the card whose panel is shown.
  - Multi-hit skills: `animEx`/`animSp` only lift the card now. The effect runs, then `seqHits(G,f0)` plays each damage FX to an enemy one at a time (shot, boom, number, HP drops), with the card still lifted. Single hits use `exShoot`/`spShoot` like before.
  - Character card frames: `.ua` art gets `--frm`, a white outline drawn with drop-shadows that follows the card shape. Every `.art` filter rule starts with `var(--frm,)` so state filters keep the frame.
  - Info panel arrows: SVG chevron in a 34px circle, centered, wider angle, round joins (matched to the original from a gameplay video).
  - Blue gate screens (Tower floor, Duel deck build, pass the device) are now `passHTML()` popup cards over a blurred screen. The pass-the-device ones blur harder (`.hide`) so nothing can be read.
  - Balance: Kokoro HP 12, start of each of her phases she heals 1 (up to max) on top of the old every-3rd-phase effect. Her +2 next-EX buff is unchanged. Perkless Ichika heals 1 or 2 at random (`ichSub` returns '1-2', `ichAmt` rolls).

- Dec 9: **mobile build** (iPad + Android, installed from the browser, landscape only, each device has its own save).
  - Installable offline web app: `manifest.webmanifest` (fullscreen, landscape), icons in `assets/icons/`, and `sw.js`, the service worker that keeps every game file and the art offline (Google Fonts are cached the first time they load). **`sw.js` is generated: after ANY change run `python tools/build_web.py` before uploading**, or phones keep the old version. A new version downloads in the background and loads the next time the game is opened.
  - Touch: the viewport can't zoom, and the stage is centred in the notch-safe area (`#safe` probe → `fitStage`). A "Turn your device sideways" screen shows in portrait on touch screens. Hover effects only apply with a mouse (`@media (hover:hover)`). Space-key hints are hidden on touch. Fat-finger help: a tap that lands within ~14px of a button counts as a tap on it (on `pointerup`, and the phone's own late click is then swallowed).
  - Hosting: GitHub Pages from the repo root (`.nojekyll` included).

- Dec 14 (playtest fixes):
  - Versions: the Dec 9 build is saved on the branch `v1-stable` on GitHub (tags don't push through Claude's proxy). To roll back, point `main` at it, or ask Claude to. Commits are authored as JustBlue4826 (`223238688+JustBlue4826@users.noreply.github.com`).
  - Pinch zoom on (`maximum-scale=5`). Double-tap zoom stays off via `touch-action:manipulation`. Draggable areas use `touch-action:pinch-zoom`.
  - Fill the screen: `fitStage` sets EX/EY (the extra stage px on each side), and `anchorAll()` (run by a MutationObserver when screens or their top-level pieces change) moves direct children of each `.stage`: anything hugging an edge moves out to the real edge, and full-width/height layers grow with a transparent border, so their content stays put. Elements listed in `ANC_NOY` (title buttons, album tray) never move vertically. `.noanc` opts an element out entirely.
  - Enemy pools: boss groups never appear as normal battles (by group: minions can still back up a boss). Palm Tree, Bunny Girl Guards and Marine Debris left the normal lists. Round 3 normal battles got Sukeban Crew, Corrupt President and Kronos with Round-3 field effects. `normalPool()` also filters any boss-named group as a safety net.
  - Boss rewards (`rewardOpts('boss')`): 3 upgraded cards, and 20% of the time the last option is a student (`'u:id'`, recruited via `pickRecruit()`). Picking a student goes straight to placement. Rerolls keep the reward type (`RUN.rw.type`).
  - Title: the Infinite Tower button has no "New mode" text. A new **Tutorial** button sits between Infinite Tower and Deck Builder.
  - Tutorial: `tutStart()` runs a throwaway sandbox RUN (`RUN.tut`) against 2 Helmet Gang members, with Ichika + Hasumi and a fixed deck. `TUT_STEPS` drive a coach bubble with a pulsing ring (`#coach`, outside the stage, so it doesn't scale). Steps advance when the player acts (flags from `useEx` / `playCardNow` / `endPhase`) or skip ahead if the player is ahead. `tutOver()` replaces `sbOver` and sets `META.tutDone`.

- Flavor text: `FLU` (students/enemies, copied into `SKN[id].fl`) and `FLC` (cards, by base key so upgrades share it) sit right after `SKN`. Text is from the bluearchive.wiki Summer Sky's Promise page; cards and characters that aren't on that page (the 18 custom spells, the 17 swimsuit/Odyssey students, Water Cloud, Hammock, Malkuth/Ein/Sof/Ohr) got original lines in the same style. `flP()` renders it in quotes (wrapped unless it already starts with a quote) in the card dex, the card info panel, the in-battle hand panel and all unit panels. Special Effect entries have none.

- Dec 16: Malkuth low-HP heal 6, Overflow cap +300%, and Recoil (`mkRecoil`): after her EX she loses 10% of her current HP (rounded up, ignores shield), so huge Limit Release stacks drain fast. Ichika stacking left alone on purpose (the game is meant to be silly). Run win screen is now `winScreen()`: a random sunset beach background from `assets/win/win1-4.jpg` (sent by Lily) with confetti, 8 stat tiles, MVP and final team. Stats come from `RUN.rs`, filled by `runRec()` after each won battle (`B.best` = best single hit, `B.cards` = cards played).

- Dec 20: Duels moved to a main title button (pink, "Duels / 2P · Local", between Infinite Tower and Tutorial). Bottom links: Sandbox, Download Save (`svdl`: every `acnsv2_*` localStorage key into `PSV-save-YYYY-MM-DD.json`), Upload Save (`svul` -> checks `app:'perpetual-summer-vacation'` -> confirm modal -> `svulGo` wipes `acnsv2_*`, writes the file's keys, reloads), Card Art. Custom card art isn't in the save file.

- Dec 20: heal scaling. Pure heal EXs use {p} at 100% (Ein now p:2 and heals {p}; Trinity Rookie, Koharu, Atsuko already did). Heals inside damage EXs use `hv(u,base)` = base + 25% of EX power gained above the unit's base p (rounded toward 0), written `{hN}` in ex text (Kotone {h3}, Nanami {h1}~{h2}, Junko {h1}, Shabby Hippie heals damage dealt up to {h2}). `hT()`/the renderers fill {hN}.

- Dec 20: Duel bans scaled down: `banN()` = floor(roster/16) per player, min 1, max 3 (38 characters now -> 2 each, 4 total; always even).

- Dec 20: Duel end is now `duelEnd(winnerIndex)` (replaces the small modal): random background from `assets/duel/duel1-8.jpg` (1-4 from Lily's Drive folder: Island Beach, Swimming Terrace Sunset, Cruise Rooftop Sunset, Swimming Pool; 5-8 game scenario BGs: BeachFrontSide, Beachside, BeachsideShop, BeachsideShop_Sunset, from the respectZ/blue-archive-viewer mirror), both teams (retreated greyed), P1 vs P2 stat rows (damage, best hit, skills, cards, phases; per-side `B.bestS`/`B.cardsS`), MVP, Rematch (`rematch`: same teams + decks via `duelStart()`) and Back to title.

- Dec 20: Dart Throw nerf: the returning copy happens once per phase per side (`S.dartUsed`, reset in startPhase). Damage/cost unchanged.

- Dec 20: duel balance testing. `tools/duelsim.js` (in-page AI-vs-AI duels, greedy play-what-you-can policy) + `tools/run_duelsim.py N '{fixed:[{st,sp,cards}|null,...],seat:"rand"}' out.json` (needs the 8123 server). `__T.eng` gained useEx/endPhase/swapIdx/checkEnd/validTarget/cc/setTGT/setPASS/me/pw for it. Fixed a crash: `switchRandom` when the unit was already knocked out (Sof dying to Rebound/Counter mid-EX). Findings (not applied yet): 2+ Salvage = infinite free plays (Rocket infinite damage); Malkuth Adaptation uses % of max HP so Limit Release locks her at 1 dmg; shields never decay; Kotone-team vs Decagrammaton built decks drew 55%; Hina + Limit Release fastest deck; P1 wins 55.5%.

- Dec 20 (balance pass, Lily's list):
  - Statuses stack with no limit (Regen phases, Rebound, Blind, Flame, Chill add up; Counter shows its number past V). Endless Light: every enemy gets Flame (front 2, back row 1).
  - Salvage can't return Salvage; if only Salvages are in the discard it takes a random non-Salvage from the draw pile.
  - Malkuth Adaptation: below 11 HP (fixed), not below half max.
  - `loneHit(S)` in endPhaseCleanup: a side with one striker whose phase dealt no damage hits the enemy front for 1 (all modes). Damage taken per phase is `T.tookPh`.
  - Sudden death (`sdOn/sdRound/sdTick/sdLight`): duels only (`B.mode==='duel'`, sandbox too) or `B.sdForce`. Round = that side's own phase count + `B.sdOff`. 50 sunset + shields -10 each own phase; 70 shields -10% more, heals halved (in `heal`); 80 night + shields -40% + everyone loses 10% HP (at 1 HP they retreat); 100+ extra (round-99) damage ignoring shield. Lighting is the fixed `#sdl` overlay (4 s fade).
  - Limit Release secrets in `lrApply` (card text unchanged on purpose): Tsurugi +5/+2 + lifesteal (`u.lrT`, in `hit`), Ichika +5 HP/+15, Mika normal + white/pink flash, Ein/Sof/Ohr -> Malkuth (swaps in if on the team, else replaces the sister keeping overheal/statuses/equipment/power buffs, `LR_KEEP`). Hina's version (+1/+1, black flash + purple lightning `lrHinaFX`, 1 dmg + 2 Flame to every enemy, Special cooldowns >= 3, sudden death forced from round 50, `u.lrH` = EX doesn't end the phase) is behind `LR_HINA=false` until Lily OKs the preview.
  - Sandbox tools: type cost points per side, draw N, Play all cards, Pick & play (`sbPick`), reset Special cooldowns; unit editor has number boxes incl. EX power (now) and EX cost (`u.exc`); Add-card menu shows card faces with an i button (`sbInfo`).
  - `tools/duelsim.js` phase cap is now 260 (opts.cap).

- Dec 20: board slots stay put. `rowHTML` draws slot i = the unit with `pos===i` or an empty slot, so a retreat leaves a gap and nobody slides left. Hina's Limit Release FX redone on a canvas from anime lightning references (tapered forked bolts, black cores with purple rim/glow, a few white bolts, re-struck every ~100-300 ms, focus lines, 1-frame flash, screen shake, her card cloned above the dark). Still behind `LR_HINA=false`.

- Dec 20: Hina's secret (still `LR_HINA=false`, preview v3 sent): allies no longer retreat; everyone but Hina takes 1 + 2 Flame; `B.ungodly` renames Flame to Ungodly Flame (`flN()`); `u.lrH` = damage taken halved (in `hit`), each EX hit adds 1 Flame, old foe-retreat passive off, EX doesn't end the phase; info panel swaps to `LRH_TXT` (dark purple box `.lrhp`), and allies/Specials on her side show only "That's summer for you!"; persistent aura `.lra`; EX shots are purple water droplets (`dropShot`, `assets/fx/drop_purple.png` made from the card game's FX_TEX_Water_RGB_01a).

- Dec 21: scroll positions survive redraws. `render()` saves every scrolled element in #app (`scSave`, keyed by tag/class/index path) and restores it after redrawing the same screen (`scLoad`); `modal()` does the same when the popup's title stays the same.

- Dec 21: sandbox Undo/Redo (top bar arrows + 'Undo last move' on the sandbox result popup). `sbTrack()` in render snapshots `B` (JSON, Sets kept) whenever a human side can act; Play all / Pick & play count as one step (`SBH.hold`). `sbRestore` swaps `B`.
- Dec 21: updates now apply without closing the app twice: sw.js calls skipWaiting on install; the page reloads on `controllerchange` if it's on the title screen, otherwise reloads on the next Title press (`UPD`), and checks for updates whenever the app comes back to the front. Malkuth replacing a sister now keeps the sister's slot (`m.pos=f.pos`).

- Dec 21 batch:
  - Deck bot `botPhase()` (greedy: cost cards, draw, locations, equipment, rest; Specials; front EX; Hina-released keeps attacking) plays any side with `S.bot`. Used by Duels vs Computer and the sandbox custom team when "Controlled by: AI". `canAct()` is false on bot sides; no pass screen when a bot plays.
  - Duels button opens a popup: Play vs Computer (`duelSetup(true)`: CPU bans at random via `cpuBan`, auto-confirms, gets `cpuDeck()` = 25% one of your saved decks that the bans allow (was 50%, changed Dec 21), else a random legal 4+2 team and 30 cards, max 3 copies) / 2-Player. Duel end shows You / Computer.
  - Sandbox: hand is unlimited unless the "Limit hand to 10 cards" cheat is on (`handCap`).
  - Showdown renamed Standoff. New spells `standoff` (It's a standoff!, 2: `B.standoff`, nobody's front can switch; `swapIdx` refuses unless forced, `switchRandom` skips the front) and `breakoff` (Break standoff, 3). Art: `c__standoff`/`c__breakoff` = mint spell template with the game's brush "VS" textures (ch0280 FX_TEX_Versus_03/04), broken version greyed and cracked.
  - Ungodly Flame (when `B.ungodly`): no damage; -1 shield, or -2 EX power if no shield. Normal Flame unchanged.
  - Tsurugi's Limit Release lifesteal only heals up to max (existing overheal stays).
  - Run strikers keep their slots between battles (`t.pos` saved in writeBack, used in beginRunBattle/startBattle; recalled/new ones take the lowest free slot).
  - Hina quote: "Let's get this over with." `LR_FAST` (false until Lily OKs the preview) doubles the speed of Hina's FX and halves the other Limit Release flashes (`--lrs`).

- Dec 21 (2): Hina released: EX hits no longer add Flame; base EX cost 7 (`exCost`); equipment on her deals no damage (`EQNO` around `eqHook`); immune to Flame/Chill/Standoff/locks (giveSt, chill, swap, swapIdx, EX lock), can't gain or use Regen/Counter (cleared on release); passive icon `assets/fx/icon_lrh.png` (from Lily) and new text; wears off at the start of her side's 5th phase after release (`u.lrEnd`), which also resets `B.ungodly` (sudden death stays). Tsurugi lifesteal 75% rounded down, still capped at max. Standoff gives both sides a Break standoff (ignores hand limit); the other side can't play it for its next 2 phases (`B.soLock`, `cardBlock`). New spell `revert` Revert time (10): ends forced sudden death, heals your strikers 5; blocked in Duels (not in the Duel deck pool, `cardBlock`), art = Tea Party clock + rewind arrow. Duels: ½ Offer draw (vs CPU it accepts only if its team has less HP) and flag Resign buttons in the top bar (`duelFinish(w)`, w=-1 draw).

- Dec 21 (3): a Standoff ends by itself 20 total phases (both sides counted) after it was played (`B.soStart`, checked in startPhase).

### Smarter bot + duel turn timer
- botPhase now looks ahead: every playable card/target, Special, swap and EX is tried on a copy of the battle (botTry), scored with botScore, and the best move is played. Loops until nothing beats ending the phase. In tests it beat the old greedy bot 19-1.
- Fixes Hiyori (and any keep-phase EX) stalling the bot: after an EX it keeps going if the phase didn't end.
- Duels (non-sandbox, human turns): 1-minute timer next to End Phase; pauses on the pass screen, during animations and popups; auto-ends the phase at 0.

### Sandbox top bar fix
- Undo/redo buttons used class `sbu`, which is also the sandbox unit-list row class, so they picked up its padding/left alignment and looked skewed. Renamed to `sbur`.

### Balance pass (originals buffed) + medium bot
- Hasumi EX cost 4→3. Ichika: also heals 1 to all other allies when at ≤30% HP (rounded up). Shizuko cost 2, cooldown 1. Azusa EX cost 1; switching her to/from the front refunds the 1 cost (swFree). Tsurugi max HP 10; end of her phase heals 1 (above half) or 2 (half or below), no overheal.
- Serika cost 2, cooldown 4. Saori base power 2, passive every 3rd phase. Chill (from any source) now also adds +1 EX cost while active (in exCost).
- Bot: one look per move + noise (BOT_NOISE=3) so it isn't too hard.

### Standoff ends on front-row retreat
- retreat(): if the retreating unit is in the front slot while B.standoff is on, the Standoff ends.

### Graphics pass from the gameplay video (MeL_nIXEWEA)
- VS screen rebuilt to match the minigame intro: real CCG_Img_IntroVS_V/S letters and CCG_Bg_BattleIntro background (from kivo.wiki gallery 79, saved in assets/fx/ccg_*), teal band, enemy deck top / yours bottom, name tags, retreated students greyed red with a "Retreated" bar, cards pop in column by column, cyan light orbiting the VS. Names: Player vs enemy (runs), P1 vs P2/Computer with "Duel" (duels now show it too).
- Phase banners use the real CCG_Img_MyPhase / CCG_Img_EnemyPhase lettering.
- Hina's EX (normal and Limit Released) copied from the video: white card glow, white flash, purple water jets + droplets fanning up, white-lilac swirl, pink-white flash over the enemy row with a water splash and ripple on each target. Replaces the water-ball projectile (drop_purple.png removed).
- Sunset light (#sdl .sdray): subtle warm directional light from a low sun off the top-left, faint blurred drifting shafts, slightly darker bottom-right. Based on BA's Beachside Sunset background.

### Faster Limit Release effects
- LR_FAST=true: Hina's Limit Release sequence plays at double speed, other Limit Release flashes are shorter.

### Duel timer moved
- #dtmr now sits under the pause button (top right), same width as the button.

### Kokoro
- Surfacing! (her submerged EX) no longer ends the phase (keepPh).

### Hina EX longer ending
- Swirl, row flash, splashes and droplets last longer; her card stays lifted ~0.7s after the last hit before landing.

### Removed lone-striker 1 damage
- loneHit (last striker that dealt no damage hits the front enemy for 1) is gone; sudden death handles stalls.

### Lock fix
- swLocked(S,i): a switch is blocked if the incoming striker OR the current front striker has noSw (Lock). Before, a locked front striker could still be switched out. Used by the swap button, bot, and allyBack/allyOther targeting.

### Removed hint notes
- Dropped grey hint lines: 'Task list is a guess.', 'Quitting keeps your run at this stage.', 'Sorted by name. The real order is hidden.', the pamphlet payout note, 'HP carries between battles.' Kept empty-state lines, error lines, menu subtitles, art-pack/sandbox help.

### Sandbox sudden death round
- Sandbox tools: 'Sudden death round' number sets the current round (sdForce + sdOff).
- Revert time quote: "Get up, sleepyhead."

### Sudden death: no more % HP loss
- Removed the night (round 80+) 10% HP loss each phase. Night now only cracks shields harder; rising damage from round 100 still ends stalls.

### Midnight + sunset/night tints
- Round 150+: Midnight. All sudden death effects stop (no shield loss, no healing cut, no rising damage) and all damage is x1.5 rounded up. No notification.
- Look: very dark wash (readable), 3 silver-lilac moonlight shafts from the top-left widening downward (inline SVG .sdmn), the darkness masked away where they land so the board is lit, faint beam above, fading at the far end, slow SMIL drift; body.mnt gives cards hard drop shadows down-right.
- Sunset tint halved; night tint greyer/lighter colour but still darker.

### Midnight real shadows + Hina LR timer
- mnShadows(): during Midnight a rAF loop builds shadow polygons (card corners + the same corners pushed along the light direction, convex hull minus the card) for .bu/.hc/.pile/.ghi/.fc and cuts them into the moonlight mask (#mnSh), so shadows only show inside the light and follow the cards. Shadow length by height: board 7, pile 11, hand 15, hovered hand 30, flying 44, lifted EX 58 (stage px). Slight blur. Old drop-shadow removed.
- Hina's Limit Release now fast-forwards the sudden death timer by 50 rounds (sdOff += 50) instead of jumping to round 50.

## Still to do
0. **Click ripples:** wait for Lily's reference screenshot/clip of the Blue Archive tap effect, then rebuild it in CSS. Lily is reviewing the new kits, statuses users, upgrade rules and badge list in game. Tokens: the game already has generated TEMP cards; nothing new built. Old-game characters/cards stay in `legacy_cards/` only. **Lily: don't over-test (tokens); decide if a test is worth it first.**
1. **Android port: do NOT start until Lily explicitly says so.** Then: Capacitor project with webDir = the game folder, landscape lock, app icon, offline assets, and click-by-click steps for Windows starting from installing Android Studio (she has a Windows PC and no Android Studio yet), building the APK and putting it on her phone.
2. Optional, if Lily sends more detail-view screenshots: the in-game English names / flavour for the students not covered yet (Hasumi, Azusa, Tsurugi, Hina, Koharu, Mashiro, Izuna, the officers, every enemy), Hanako's EX name, and the names of the guessed perks.

## Still guessed
Perk names/effects other than Damage Boost Lv3, Recovery Boost Lv3, Tactical Inventory and Optimization (layout, icons, costs and parents are real); which level of each perk is which (Lv1/Lv2 effects invented, Lv3 matches the perked clip). The stage-7 "+0" yellow sweep in the clip is read as game-start perks firing. Most enemy power numbers and the exact enemy pools per stage. Pamphlets 10 per battle / 40 per boss, Tasks list, Sweep = once a day collect your best clear, the album holds every student/card you've owned in a run. Event cards are 2 cards of the student's club (else random); Draw Again works once.

### Dec 26: full graphics pass
- **UI kit:** the last `<style id="kit">` block in index.html restyles every screen (glass tags, aqua buttons, cream paper, yellow = go, cyan = confirm). Change looks there first. Fonts are bundled in `assets/fonts` (Noto Sans, no more Google Fonts). If new Japanese text is added, re-subset `noto-sans-jp-subset.woff2`.
- **Board, per Lily "match the original":** no ATK tags, no red/yellow front frames, no "Location" label, no last-action text (the log button still opens the log). The hand is a straight row that sits low and rises on hover / when a card is picked. The board dims around the cards involved (`.dimv.thru`, `.lit`).
- **Effects:** `assets/fx/fx.js` = `PFX`, one WebGL canvas (`#pfx`) with one sprite sheet (`atlas.webp`, baked by `tools/art/fx_atlas.py`). Calls: `cast, shot, impact, heal, psv, buff, shield, summon, hit, ko, tap, phase`, or `PFX.add({...})` for a single particle. It sleeps when nothing plays and lowers its own resolution on slow devices. Timings were measured from the recording: cross flash, white disc with the dark card, lilac ring + beam, thin arcs, ~0.5 s in all.
- **Hina's Limit Release** bolts no longer use canvas shadows (slow); `lrBurst` adds rings, embers and violet smoke. Sudden death lights got drifting motes (`.sdm`).
- **Pictures** (`assets/bg`), all original models: `beach.py` (board; `SCENE=title` = title with the album), `piles.py deck|disc|binder`, `wave.py`, `map.py OUTDIR 1.25` (three round tints), `rest.py`. Install with `pip install bpy numpy opencv-python-headless pillow scipy`.
- **Layout:** `.noanc` = not moved by `anchorAll`. The title moves as one picture (only `.tbar` stretches). `K()` is a cached number now (`KV`, set in `fitStage`).
- README.md + LICENSE added (MIT for original code/art only; Blue Archive material is explicitly not licensed). Nexon's IP guide (https://m.nexon.com/terms/716) asks for prior written consent for games made with its IP, so don't write anywhere that the project is permitted.
- `tools/duel_bot.py` gets stuck on the newer duel menu; use `run_duelsim.py` for duels.
