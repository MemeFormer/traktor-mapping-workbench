# HANDOFF: Pioneer DDJ-T1 & Traktor Pro 3.5 Mapping

## 1. Rig & Current File

- **Hardware / Software:** Pioneer DDJ-T1, Traktor Pro 3.5.0 on macOS.
- **Controller Manager Device:** `"mf's DDJ-T1 special cus..."` (built-in `Pioneer.DDJ-T1` type), `In-Port: DDJ-T1`, `Out-Port: DDJ-T1`, `Device Target: Focus`.
- **FX Unit Setting:** Currently **`2 FX Units`** (`Preferences › Effects`).
- **Secondary hardware (not mapped yet):** Novation Launchpad Mini (09/2018 sticker; exact model/LED spec unverified).

### Modifiers (`M1–M8`)

| Modifier | Assignment / Control | Function | Status |
|---|---|---|---|
| `M1` | `Shift` | `SHIFT` (`1` while held) | Stock, active |
| `M2, M3, M4, M5` | `Deck.A/B/C/D.Cue Delete` | `MODE/DELETE` per deck (`1` while held) | Stock + LED blink Out, active |
| `M6` | `Mixer.Browse Tree` (`1`) / `Mixer.Favorites/Rec` (`2`) | Browser tree / favorites | Stock, untouched |
| **`M7`** | `FX1.Mode` (`Hold`, `M1=0`) | Left `FX1` `ADVANCED/CHAINED` hold modifier | **Built on `FX1`** |
| **`M8`** | **Free** | Reserved for Right `FX2` active preset (`1/2/3`) or mode | **Free** |

---

## 2. Ist-Zustand: What is Built & Working vs. Unfinished

### ✅ Built, tested, and working across all 4 decks (`A, B, C, D`)

Note: Unit stays on **`HOT CUE`** mode permanently (`MOVE` mode still has stock Move panel functions if ever needed).

1. **Plain 4-beat Loop Editing (`M1=0`, `M_del=0`):**
   - Stock `Select/Set+Store Hotcue (M1=0)` rows deleted on all 4 decks.
   - Added in order `Mode Selector` → `Size Selector` (`4`) → `Move`:
     - Button 1 (`HotCue 1/5` `SIZE ◄`): `Loop In` / `4` / `Back` (loop start 4 earlier)
     - Button 2 (`HotCue 2/6` `SIZE ►`): `Loop In` / `4` / `Forward` (loop start 4 later)
     - Button 3 (`HotCue 3/7` `◄ BWD`): `Loop Out` / `4` / `Back` (loop end 4 earlier)
     - Button 4 (`HotCue 4/8` `FWD ►`): `Loop Out` / `4` / `Forward` (loop end 4 later)
2. **`MODE/DELETE` Beatjump (`M1=0`, `M2/3/4/5 = 1`):**
   - Stock `Delete Hotcue (M1=0)` rows deleted on all 4 decks (`M1=1, M_del=1` stock rows remain unused).
   - Single-row `Deck Common › Move › Beatjump` (`Button / Hold`, ignores Move panel):
     - `1 = -16`, `2 = +16`, `3 = -4`, `4 = +4`.
3. **`SHIFT` Mixer FX (`M1=1`):**
   - Stock `Select/Set+Store Hotcue (M1=1)` rows deleted on all 4 decks.
   - `SHIFT + 1–4` (`HotCue 1/5`–`4/8`, `M1=1`, `M_del=0`): `Mixer › Mixer FX Selector` (`Direct`: `1, 2, 3, 4`).
   - `SHIFT + FILTER` (`Deck.X.Filter On`, `M1=1`, `Cond2` blank): `Mixer FX Selector` (`Direct`: `0` = plain Filter).
   - Stock `Mixer FX On (In)` got `Cond1: M1=0` (plain `FILTER` still toggles ON/OFF; `Out` untouched). *(Tiny cosmetic note: `Deck.A.Filter On` had two identical `Mixer FX On Out` rows in an earlier table view—harmless.)*
4. **LED Feedback across all 4 decks (`A, B, C, D`):**
   - All 64 stock `Hotcue 1–8 Type (Out)` rows deleted (Grid marker no longer permanently lights Button 1).
   - `Mixer FX Selector (Out)` on `Deck.X.HotCue 1–4` (`Cond1: M_del=0`, `Controller Range 1..1` to `4..4`, `MIDI Range 0..1` solid) **and** on `Deck.X.HotCue 5–8` (blank conds, `1..1` to `4..4`, `0..1` solid). Result: `Filter` (`0`) = all dark; Slots `1–4` = matching LED stays solid ON with or without `SHIFT`.
   - `Modifier #2 / #3 / #4 / #5 (Out)` (`Assignment: Global`, no conds, `Controller Range 1..1`, `MIDI Range 0..127` hardware blink) on `Deck.X.HotCue 1–4`. Blinks all 4 buttons while `MODE/DELETE` is held and returns cleanly to dark or solid Mixer FX on release.
5. **`SHIFT + ACTIVE` Flux Reverse (`A, B, C, D`):**
   - Stock `Loop Active On (In)` got `Cond1: M1=0` (`Out` untouched).
   - `Flux Reverse Playback On` (`Hold`, `M1=1`) + safety-release row (`Direct = 0`, `Invert` checked, `M1=0`). Allows releasing `SHIFT` mid-hold to steer with one finger, and snaps cleanly back to forward play the instant `ACTIVE` is released.

### ⚠️ In-Progress / Unfinished (`FX1` dirty from prototyping; `FX2` still 100% stock)

* **`FX1.Mode`:** Both stock `FX Unit Mode Selector` rows (`Group` and `Single`) now have `Cond2: M1=1` (so `SHIFT + FX1.Mode` still manually toggles `Group`/`Single`). Added `Modifier #7` (`In / Global / Hold / M1=0`).
* **`FX1.Select 1`:**
  * `M1=1` (`Comment: FX1: PS1 Group`): `FX Unit Mode Selector = Group`, `Effect 1 = Beatmasher 2`, `Effect 2 = Reverb`, `Effect 3 = Delay T3` — **works reliably**.
  * `M1=0`: Currently holds `Dry/Wet Adjust` `Inc` (`M7=0`) and `Dec` (`M7=1`), `Auto Repeat` OFF.
  * Stock `Effect 1 Selector` rows reset to `n/a` with `Comment: DELETED`.
* **`FX1.Select 2` & `FX1.Select 3` (V08 fix tested 2026-12-25):**
  * `M1=1` (`FX1: PS2 Single` = `Gater`, `FX1: PS3 Single` = `Iceverb`): Extra `Effect 2 Selector` & `Effect 3 Selector` rows removed (bindings 907/909/915/917). **Result: PS1 detour still needed for PS2↔PS3, but switching feels snappier.** Partial improvement, not full fix.
  * `M1=0` Dry/Wet sweeps: Bank 1 (Select 1) all work both directions. Banks 2/3: only slowest step works; others no reaction. **User decision: sweeps are based on a misunderstanding — remove them and rebuild parameter control properly later.**
  * `Auto Repeat` verified OFF on all rows.
* **`FX2`:** Completely stock right now (`FX2.Select 1–3` have `Inc`/`Dec` stepping rows; user currently keeps Macro FX / `Strrretch (Fast)` in Group mode on `FX2`).

---

## 3. Verified Reference (Already Captured — Don't Re-Screenshot)

* **`Mode Selector` (`Deck Common › Move`):** `BeatJump`, `Loop`, `Loop In`, `Loop Out`
* **`Size Selector` (`Deck Common › Move`):** `UltraFine`, `Fine`, `/16`, `/8`, `/4`, `/2`, `1`, `2`, `4`, `8`, `16`, `32`, `Loop`
* **`Move` (`Deck Common › Move`):** `Back`, `...`, `Forward`
* **`Beatjump` (`Deck Common › Move`, locked `Button / Hold`):** `-Loop`, `-32`, `-16`, `-8`, `-4`, `-2`, `-1`, `-/2`, `-/4`, `-/8`, `-/16`, `-Fine`, `-UltraFine`, `---`, `+UltraFine`, `+Fine`, `+/16`, `+/8`, `+/4`, `+/2`, `+1`, `+2`, `+4`, `+8`, `+16`, `+32`, `+Loop`
* **`Mixer FX Selector` (`Mixer`):** `0` (Filter), `1–4` (Slots 1–4), `5` (unused TP3 bug)
* **`Effect 1 Selector` (`FX Unit`, verified Traktor 3.5 list):** `no Effect`, `Delay`, `Reverb`, `Flanger`, `Flanger Pulse`, `Flanger Flux`, `Gater`, `Beatmasher 2`, `Delay T3`, `Filter LFO`, `Filter Pulse`, `Filter`, `Filter:92 LFO`, `Filter:92 Pulse`, `Filter:92`, `Phaser`, `Phaser Pulse`, `Phaser Flux`, `Reverse Grain`, `Turntable FX`, `Iceverb`, `Reverb T3`, `Ringmodulator`, `Digital LoFi`, `Mulholland Drive`, `Transpose Stretch`, `BeatSlicer`, `Formant Filter`, `Peak Filter`, `Tape Delay`, `Ramp Delay`, `Auto Bouncer`, `Bouncer`, `[M] WormHole`, `[M] LaserSlicer`, `[M] GranuPhase`, `[M] Bass-o-Matic`, `[M] PolarWind`, `[M] EventHorizon`, `[M] Zzzurp`, `[M] FlightTest`, `[M] Strrretch (Slow)`, `[M] Strrretch (Fast)`, `[M] DarkMatter`.
* **`Resolution` (`Inc`/`Dec`):** `Min`, `Fine`, `Default`, `Coarse`, `Switch`
* **Stock `FX1/2.Select 1–3`:** `Select 1` has `Inc`/`Dec` (`M1=0`/`1`) for `Group` and `Single`; `Select 2` & `3` have `Inc`/`Dec` (`M1=0`/`1`) for `Group` only (nothing in `Single`).
* **Stock `Keylock On` & `Seek Position`:** `Keylock On (In/Out)` on `Deck.X.Key Lock` has no `M1` condition (`SHIFT + KEY LOCK` free once `M1=0` is added to `In`). `Seek Position` on `Deck.X.Needle.Search` uses `Cond1: Deck Flavor = Track Deck`, leaving `Cond2` free for `M1=0`. `Deck.X.Needle.Function 1–5` hold Remix Deck rows on Deck A.

---

## 4. Soll-Zustand: Agreed Design Direction (Not Built Yet)

### FX Performance Architecture (revised after outside-counsel review)
The old idea of 3 buttons ramping `Dry/Wet` via `Auto Repeat` is **discarded** (both conceptually and because `Auto Repeat` latches on `Pioneer.DDJ-T1`).

1. **Single FX rule:** Fix `Dry/Wet` and initialize parameters cleanly; move **one musically relevant parameter** (`Knob 1–3`) rather than `Dry/Wet`.
2. **Macro FX rule:** If swept, start at `0.500` (12 o'clock neutral) and sweep one hemisphere only; never sweep `Dry/Wet` across neutral.
3. **Stateful FX (`Gater`, `Turntable FX`, `Beatmasher 2`):** Use as **Instant FX** triggers (init + enable on press, clean shutoff on release), not generic sweeps.
4. **Left vs. Right split (fits `M7` & `M8`):**
   - **Left (`FX1`, `M7 = FX1.Mode`):**
     - `SHIFT + Select 1/2/3` (`M1=1`): 3 top-level presets (`PS1 Group` = `Beatmasher 2 / Reverb / Delay T3`; `PS2` & `PS3` = Single FX).
     - Plain `Select 1/2/3` (`M1=0`): **Parameter-Sweep bank** (candidates: `Iceverb`, `Filter:92`, `Tape Delay` / `Delay T3` — *since `Auto Repeat` latches, decide whether these use manual step `Inc`/`Dec` with `M7=0/1`, `Direct` jumps, or `FX1` knobs + instant `Select 1/2/3` presets*).
   - **Right (`FX2` or `FX3/4`, `M8`):**
     - `SHIFT + Select 1/2/3` (`M1=1`): 3 presets (incl. Macro `Strrretch (Fast)` bank) + track active preset in `M8 = 1/2/3` (or dedicated Instant FX).
     - Plain `Select 1/2/3` (`M1=0`): **Instant-FX bank** (candidates: `Gater`, `Turntable FX`, `TBD` — momentary hold: load/init/enable on press, shut off cleanly on release).
     - *Open routing decision:* Keep Instant FX on `FX2` (`2 FX Units`, full UI labels, temporarily switches `FX2` away from Macro bank) or move Instant FX to `FX3/4` (`4 FX Units`, mini UI, needs explicit `Focus`/deck routing).

### Parked Later Ideas
- **Beat / Playing indicator on Launchpad Mini:** Never blink DDJ-T1 `DECK` buttons (hardware-locked anyway, and would break muscle memory for active vs cued deck). Use Launchpad Mini later (`Beat Phase`, `Deck Is Loaded`, `Meters` all verified in `Add Out…`).
- **"This is the 1" (`Set Grid Marker`):** Candidate for `SHIFT + KEY LOCK` (since `AUTO LOOP` press switch can be flaky).
- **Needle Strip Ribbon (`SHIFT + Needle.Search` or `Function 1–5`):** Untested; check whether `FUNCTION` hardware safety lock interacts with `SHIFT + Strip` and confirm `0` on release.
- **Freeze / DJM Echo-Out:** 1-button `Delay T3` Freeze dropped (doesn't match DJM sound); use `Post-Fader` `Delay` or Mixer FX `Dual Delay` + channel fader when needed.

---


## 5b. Design decision 2026-12-25: one unit per mode (V12)

**Problem found:** every FX preset that changed the FX unit mode cost two presses.
Evidence chain:

* V08 (extra Effect 2/3 rows removed): PS1↔PS2↔PS3 still needed the PS1 detour.
* V10 (mode row gated with `Cond2: FX Unit 1 Mode = Group`): worse — PS2↔PS3 still two
  presses **and** PS1 regressed. Byte audit: only 2 bytes differed from V09
  (`Cond2Id` 0 → 2301 on bindings 903/911), so the write was clean; the gate itself was wrong.
* Stock mapping: FX Select buttons never touch FX Unit Mode, and they use
  Increment/Decrement rather than Direct values. Mode is only driven by the MODE button,
  as a conditional toggle (`set if currently the other mode`).

**Conclusion:** Traktor applies an FX unit mode change deferred, so a Direct effect-select
in the same button press is evaluated against the old panel and discarded. A second press
succeeds because the mode has settled. No row order or condition can fix that — the only
robust fix is to never cross modes.

**Design:** each FX unit keeps exactly one mode for good.

* **FX1 (left, Deck A side) = Single only.** Presets are pure slot selection:
  `SHIFT+Select 1/2/3` → Effect 1 Selector Direct.
* **FX2 (right, Deck B side) = Group only.** The three macro FX stay loaded and always
  in reach; nothing switches the mode.
* Mode buttons became **one-way locks** instead of toggles:
  * binding 445 (`SHIFT+FX1 MODE`): set Single **only if currently Group** — kept as is.
  * binding 446 (set Group if Single): **removed**, so FX1 can never leave Single.
  * binding 444 (`FX2 MODE`): set Group **only if currently Single** — kept as is.
  * binding 443 (set Single if Group): **removed**, so FX2 can never leave Group.

Result: no preset press can trigger a mode change, so preset switching should be atomic
(one press), and Single/Group features stay permanently available on their own side.

### SOLVED (2026-12-26): the Single-preset recipe

V20 results, decoded from the rig (starting state in brackets):

| Probe | Rows | From Group | From Single |
|---|---|---|---|
| A | `mode GROUP` -> `effect 8` -> `mode SINGLE` | one press, Delay T3 in Single | one press, Delay T3 in Single |
| B | `mode GROUP` -> `effect 19` | slot 1 = Turntable FX, stays Group | nothing visible |
| C | `effect 6` -> `mode GROUP` -> `mode SINGLE` | needs two presses | never works |

**Rule: `FX Unit Mode Selector = Group` -> `Effect 1 Selector = N` -> `FX Unit Mode Selector = Single`,
in that order, all bound to the same button, ungated, executed on one press.**

Why it works: the effect command only writes **Group slot 1**, and the switch to Single is what
promotes that slot into the single effect. So the unit must genuinely pass through Group first —
which also means the effect row has to come *after* the Group command (probe C proves the reverse
order fails).

### Value space is POSITIONAL for both modes

Probe B displayed value 19 as **Turntable FX in a Group slot** (positionally 19 = Turntable FX;
cmdr says 19 = Reverb). So there is one positional table (`scripts/traktor_effects.json` -> `single`)
shared by Group and Single. The right-hand banks had been written with cmdr's sparse internal IDs
(84/62/42 — 84 and 62 are out of range, max 43) and were silently clamped. Now corrected:

| Bank | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|
| PS1 | Strretch (Slow) 41 | Strretch (Fast) 42 | WormHole 33 |
| PS2 | Delay 1 | Reverb 2 | Filter LFO 9 |
| PS3 | Beatmasher 2 7 | Gater 6 | Tape Delay 29 |

### FINDING (2026-12-26, from V18 ordering probe): rows run top-down, one mode command per press

V18 results on the rig (probe rows on the three left Select buttons):

| Probe | Rows (file order) | Result |
|---|---|---|
| P1 | mode Single, mode Group | unit ends in **Group** → execution is **top-down**, last mode command wins |
| P2 | mode Single, effect 19, mode Group | effect landed in **Group slot 1** and stuck; unit ended in Group |
| P3 | mode Group, effect 6, mode Single | **two** presses needed → two mode commands in one batch is unreliable |

Conclusions:

1. Rows execute **top-down**.
2. Setting a Group slot works while the unit is in Group.
3. The `mode Single` command is what **promotes Group slot 1 into the single effect**, which is why
   the effect "worked once" when a mode command was present and did nothing on repeat presses.
4. The earlier conditional gate (`mode = Group`) was the bug: once the unit was Single the mode
   command was suppressed, and with it the promotion.
5. Two mode commands in a single press are racy — so a preset should send **one** mode command.

**V19 recipe (one press):** `effect N` first, then `mode Single`, both ungated.
The effect row sets Group slot 1, the mode command re-promotes it every press.

### Value space: probably POSITIONAL everywhere

V18 P2 displayed value 19 as **Turntable FX in a Group slot**. Positionally 19 is Turntable FX;
in cmdr's table 19 is Reverb. That suggests one positional space for both modes, which would mean
the right-hand banks (84/62/42, 13/19/7, 14/17/34) are also wrong — 84 and 62 are out of range
(max 43). To verify: report the effect names actually shown in the right-hand slots.

If positional, the right-side presets should become:

| Bank | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|
| PS1 macros | Strretch (Slow) = 41 | Strretch (Fast) = 42 | WormHole = 33 |
| PS2 | Delay = 1 | Reverb = 2 | Filter LFO = 9 |
| PS3 | Beatmasher 2 = 7 | Gater = 6 | Tape Delay = 29 |

### FINDING (2026-12-26, user-identified): the effect-select command only works in GROUP

Rig test: with FX Unit 1 manually set to **Group**, `SHIFT+Select 2` correctly produced the
intended Single effect — but only once; re-setting Group manually and pressing `SHIFT+Select 3`
worked again. Pressing again while already Single does nothing.

Model that fits every observation so far:

1. `Effect 1 Selector` (362) with a Direct value **only applies while the unit is in Group**.
   The value lands in **Group slot 1**.
2. Switching the unit to **Single promotes Group slot 1** to be the single effect.
3. Therefore a Single preset must run: *enter Group → set the effect → switch to Single*.
   When the unit is already Single and only the effect row fires, nothing happens — which is
   exactly why the presets "work once" after a manual reset to Group.

Open question: in which order does Traktor execute several rows bound to the same control?
Migration shows the mode row first in the file yet the effect still landed when starting from
Group, which is consistent with **bottom-up** execution (or with the mode change being applied
after the batch). Probe V18 distinguishes the two.

### FINDING (2026-12-26): effect indices differ per FX unit mode

Reading our own probe rows back in Traktor's Controller Manager showed value `13` displays as
**`Filter:92 Pulse`**, while the cmdr-derived table (`scripts/traktor_effects.json`) claims
`13 = Delay`. Value `0 = no Effect` matches in both.

Conclusion: **the effect list is mode-specific**, and the Value dropdown shows the list for the
target unit's *current* mode. cmdr's enum matches the **Group** list (which is why the right-hand
presets look right). The left presets were given Group values while their unit sits in Single, so
Traktor coerced them to the same entry — the reason every left preset showed `Tape Delay` and
repeated presses did nothing.

**Single-mode list transcribed** (2026-12-26) from Traktor's Value dropdown
(`reference/Screenshot 2026-12-26 at 22.41.11.pdf`, 44 entries, first to last) and stored as
`scripts/traktor_effects.json` → `single`. Two independent confirmations that the list is
positional and that Direct works: value 13 renders as `Filter:92 Pulse` (index 13) and value 29
renders as `Tape Delay` (index 29) — the latter being exactly the "always Tape Delay" symptom.

Single indices now used on the left:

| Preset | Effect | Index |
|---|---|---|
| `SHIFT+Select 1` | Delay T3 | 8 |
| `SHIFT+Select 2` | Turntable FX | 19 |
| `SHIFT+Select 3` | Gater | 6 |

**Two index spaces, do not mix:**
* **Single mode** → positional index into the 44-entry dropdown list (`single` key).
* **Group slots** → Traktor's sparse internal effect IDs, which is what cmdr's enum holds
  (`group_internal_ids` key). The right-hand unit's presets (84/62/42, 13/19/7, 14/17/34) use
  this space and were confirmed correct on the rig.

### Left-side presets (V14): mode row is mandatory

**Bug found 2026-12-25 (user-identified):** in V12/V13 the left presets only set an effect
index and never set the unit mode, so the left unit stayed in Group and every "Single" preset
just rewrote a Group slot. The only row able to put FX1 into Single was bind 445
(`SHIFT + FX1 MODE`), which nobody presses during normal use.

**Fix:** each left preset now carries the mode row itself, inserted **before** the effect row:

| Preset | Mode row | Effect row |
|---|---|---|
| `SHIFT+Select 1` | bind 923 → `FX Unit Mode Selector`, Direct, `SetValueTo` bit 1 = **Single** | bind 892 → Delay T3 (29) |
| `SHIFT+Select 2` | bind 924 → same | bind 905 → Turntable FX (16) |
| `SHIFT+Select 3` | bind 925 → same | bind 913 → Gater (17) |

Enum encoding (verified in-file, not guessed): `SetValueTo` is a **float-encoded integer**, so
Group is the bit pattern `0` and Single is the bit pattern `1` (i.e. `1.4e-45`). Stock rows
445/446 use exactly this pair.

Two variants shipped:

* **V14** (`..._V14_leftSingleMode_EXPERIMENTAL.tsi`) — mode row gated with
  `Cond1: FX Unit 1 Mode = Group` + `Cond2: Shift = 1`, so it only fires on the transition and
  never redundantly. Preferred.
* **V14b** (`..._V14b_leftSingleMode_nogate_EXPERIMENTAL.tsi`) — same rows **ungated**, so every
  press re-asserts Single. Fallback if the gate does not evaluate as expected.

Effect index table now in `scripts/traktor_effects.json` (44 named effects, extracted from
cmdr `Enums/Effect.cs`). Note the old HANDOFF labels were wrong: Gater = 17, Iceverb = 18.


## 5c. Evidence ledger for a possible MIDI rebuild

`reference/CASE_FOR_MIDI_REBUILD.md` collects concrete cases where the native
`Pioneer.DDJ-T1` layer forces second-best solutions, with severity (S1 annoyance /
S2 forced compromise / S3 blocked), an evidence tag (`[tsi]` `[rig]` `[manual]` `[forum]`
`[hypo]`) and a rebuild verdict (✅ would fix / ❓ unclear / ❌ would not fix).

Seeded with 7 entries (3× S3, 4× S2). Notably R-005 (FX mode switching) is marked ❌ — it is a
Traktor-internal behaviour, so it must not be used as a rebuild argument. Append new cases as
they appear; do not delete old ones, strike them through if disproven.

**R-007 is the load-bearing entry:** a coverage audit (`scripts/tsi_coverage.py` →
`reference/AUDIT_native_coverage_2026-12-25.md`) shows 137/137 controls have In rows but only
44/137 have Out/LED rows — so the mapping describes no LED behaviour for 93 controls (all
HotCue buttons among them) while those LEDs visibly work. Proof that Traktor's native device
handling acts outside the TSI. Consequence recorded in the ledger: the native device should
**stay** and MIDI migration should be additive (move only the controls where the native layer
is provably in the way), never a big-bang replacement of behaviour we cannot see.

## 5. Next Safe Steps

1. **V13 is the current test candidate** (`mappings/current/ddj_t1_..._V13_banks_EXPERIMENTAL.tsi`, 391 rows). V11/V12 are fallbacks.
2. **Remove Dry/Wet sweeps (V10):** Delete 6 `Dry/Wet Adjust` Inc/Dec rows on `FX1.Select 1/2/3` (M1=0). Plain Select 1/2/3 become unassigned. Simplifies before rebuilding parameter control.
3. **Fix PS2↔PS3 switching:** PS1 detour still needed. Try `Cond2: FX Panel Mode.FX Unit 1 = Group` on Mode Selector rows, or reorder (Effect 1 Selector after Mode Selector). Requires writer extension (field modification).
4. **Decide 3 things before writing new FX performance rows:**
   - **Left `FX1` (`Select 1–3` without `Auto Repeat`):** Manual `Inc`/`Dec` step taps (`M7=0/1`), `Direct` preset jumps, or rethink `Select 1–3` now that `Auto Repeat` is out?
   - **Right Instant FX host:** `FX2` (`2 FX Units`) or `FX3/4` (`4 FX Units`)?
   - **First prototype button & UI check:** Pick **one** effect (`Iceverb`, `Filter:92`, `Gater`, or `Turntable FX`), open it in Traktor's `Single` panel, note exact left-to-right Knob 1–3 & Button 1–3 names, and verify how `Effect 1 Selector` / `FX Store Preset` initializes knobs on a cold start.
3. **Export (`Edit… › Export`)** after cleaning `FX1` before moving on to `FX2`.

---

## 6. Session Log: 2026-12-25 — TSI Tooling Breakthrough

**Context:** User discovered Super Xtreme Mapper (SXM) and CMDR. Investigated why DDJ-T1 only resolves to "genericDevice" in SXM.

**Key findings** (full details: `reference/RESEARCH_2026-12-25_tsi_tooling.md`):
- DDJ-T1 has **two layers**: native HID (`Pioneer.DDJ-T1`, ports `HID:xxxx`, 137 named controls) and MIDI (`Generic MIDI`, port `DDJ-T1 (DDJ-T1)`, documented in manual). User's mapping is on the native layer.
- SXM profiles map physical controls → MIDI addresses. Native rows have no MIDI addresses (they use control names), so SXM preserves them opaquely → "genericDevice". A DDJ-T1 profile would only cover the MIDI layer.
- CMDR (Windows/WPF, GPLv3, unmaintained since 2020) treats DDJ-T1 as proprietary. Not usable on macOS, but its `TsiLib` is the format reference.
- TSI format fully reverse-engineered (SXM docs + CMDR source).

**Decisions made:**
- **AGENTS.md contract changed:** Programmatic `.tsi` generation/modification is now allowed. Generated files are experimental until rig-tested, always new filenames, never touch `mappings/stock/` or `reference/`. (User explicitly granted permission to remove the old prohibition.)
- **Tooling built:** `scripts/tsi_inspect.py` (parser), `scripts/tsi_dump.py` (dumper), `scripts/tsi_write.py` (writer). All read/write the native TSI format.
- **Stage 1 complete:** FX1.Select 2/3 bug fixed programmatically (4 rows removed). File pushed to branch `arena/23d4d0c9-traktor-mapping-workbench` on GitHub.

**Open decision (Stage 2):** User is on the fence between:
- **Path A:** Auto-translate native mapping → MIDI layer → use SXM (requires rebuild, loses native behaviors)
- **Path B:** Build our own web editor for the native layer (no rebuild, keeps everything, but it's our tool)
User has NOT decided yet. Stage 1 (writer proof) was the agreed first step. Next session should ask about Stage 2 after V08 test results.

**Workflow note:** Arena sessions end when PR is created; new sessions start on new branches without conversation context. This HANDOFF + RESEARCH docs are the continuity mechanism. Always push the branch to GitHub so files are downloadable.
