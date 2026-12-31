# HANDOFF: Pioneer DDJ-T1 & Traktor Pro 3.5 Mapping

Last rewritten: **2026-12-26** (after V22). Read `SYSTEM_INSTRUCTIONS.md` and `AGENTS.md` first;
this file is the state of the world.

---

## 0. Where we are, in one paragraph

The non-FX part of the mapping (loops, beatjumps, Mixer FX, LEDs, Flux Reverse) has been working
on the rig since **V09** and is not the current problem. The FX part has been a long fight. That
fight is now **understood**: Traktor applies a stored effect preset *after* all commands of a
button press, which silently overwrote everything our FX preset buttons did. The fix is the
`FX Store Preset` command plus the preference `Restore parameters when switching FX` turned off.
Candidate build: **V22**. It has not been on the rig yet. Everything else in this document is
context for that one test and for continuing afterwards.

**Immediate next action for the user (one test, one question):**

1. Import `mappings/current/ddj_t1_..._V22_storePreset_EXPERIMENTAL.tsi`.
2. Preferences → Effects → uncheck **`Restore parameters when switching FX`**.
3. Press `SHIFT+1`, `SHIFT+2`, `SHIFT+3` on the left FX unit, in any order, several times.
4. Report: do you get **Delay T3 / Turntable FX / Gater** in **Single**, on the **first** press,
   every time?

---

## 1. Rig, device, modifiers

- **Hardware / Software:** Pioneer DDJ-T1, Traktor Pro 3.5.0 on macOS.
- **Device:** `"mf's DDJ-T1 special cus..."`, built-in `Pioneer.DDJ-T1` type, In/Out port
  `DDJ-T1`, `Device Target: Focus`.
- **FX units setting:** `2 FX Units` (Preferences → Effects). FX1 = left unit, FX2 = right unit.
- **Secondary hardware, not mapped yet:** Novation Launchpad Mini.

| Modifier | Control | Function | Status |
|---|---|---|---|
| `M1` | `Shift` | `SHIFT` while held | stock, active |
| `M2–M5` | `Deck.A/B/C/D.Cue Delete` | `MODE/DELETE` per deck | stock + LED blink, active |
| `M6` | `Mixer.Browse Tree` / `Favorites/Rec` | browser | stock, untouched |
| `M7` | `FX1.Mode` (bind 888) | was meant as left `ADVANCED/CHAINED` hold | **set but never consumed** — no row tests `M7`; harmless dead weight, cleanup candidate |
| `M8` | — | free | free |

**Locked controls** (no rows possible): `PLAY/PAUSE`, `CUE`, `IN`, `OUT`, `MOVE/HOT CUE` selector,
`DECK A/B/C/D`, `FUNCTION` (Needle Lock), and the 4 buttons + `MODE` while `MOVE` is lit.
Do not design anything that needs them.

**Hard-won device rules:**

- `Auto Repeat` **latches** inside Traktor on this device (verified: `Dry/Wet` ran away to 100%
  even with `In-Port = None`). **Never use `Auto Repeat`.**
- `Learn` does not capture `Out` rows; pick `Mapped to` from the dropdown.
- `MIDI Range 0..1` = LED solid ON; `MIDI Range 0..127` = built-in hardware blink.
- Never leave two active `Pioneer.DDJ-T1` devices on the `DDJ-T1` ports — every `Toggle` fires
  twice and everything looks dead.

---

## 2. Built and rig-verified since V09 (do not re-litigate)

1. **Loop editing** (`M1=0`, `M_del=0`): `Mode Selector` → `Size Selector (4)` → `Move`, one
   order per button. `HotCue 1/5` = `Loop In`/Back, `2/6` = `Loop In`/Forward, `3/7` = `Loop
   Out`/Back, `4/8` = `Loop Out`/Forward. Unit stays in `HOT CUE` mode permanently.
2. **`MODE/DELETE` + button = Beatjump** (`M1=0`, `M2–M5=1`): single `Deck > Move > Beatjump`
   row per button, `Hold`, values `-16 / +16 / -4 / +4`.
3. **`SHIFT` + `1–4` = Mixer FX selector** (`M1=1`): `Mixer FX Selector` Direct `1–4`;
   `SHIFT+FILTER` = value `0` (plain filter). Stock `Mixer FX On` gated with `Cond1: M1=0`.
4. **LEDs:** stock `Hotcue 1–8 Type (Out)` rows deleted. `Mixer FX Selector (Out)` drives
   HotCue 1–4 (`M_del=0`) and HotCue 5–8, `Controller Range 1..1 → 4..4`, `MIDI Range 0..1`.
   `Modifier #2–#5 (Out)` on HotCue 1–4 with `MIDI Range 0..127` = blink while MODE/DELETE held.
5. **`SHIFT+ACTIVE` = Flux Reverse**, `Hold`, plus a safety-release row (`Direct 0`, `Invert`,
   `M1=0`) so releasing SHIFT mid-hold cannot strand the deck in reverse.

---

## 3. FX architecture (user decision, final)

- **Left = `FX1`, `Single` only.** `SHIFT+Select 1/2/3` load one preset each.
- **Right = `FX2`, `Group` only.** `SHIFT+Select 1/2/3` load three-effect banks.
- A design that needs the left unit in Group, or the right unit out of Group, is **rejected**.
- A two-press "detour" is **not acceptable live**.

---

## 4. THE MECHANISM — why every FX fix failed until now

This section is the most valuable thing in this repository. Sources and quotes:
`reference/RESEARCH_2026-12-25_tsi_tooling.md`, §"Addendum 3".

### 4.1 Traktor applies an effect preset *after* your commands

Traktor keeps a **preset snapshot per effect** (dry/wet, on/off, parameters, button states).
Since Traktor **2.5** that snapshot is applied at the **end of a button press**, i.e. *after* every
mapped command bound to that press has run. Pre-2.5 the order was the other way round, which is
why recipes from 2011/2012 appear to work and then stop working.

Consequence: **any press that changes the effect or the unit mode has its own settings wiped at the
end of the same press.** This one sentence explains every symptom we chased for days:

- the preset "worked once" and then nothing;
- the effect seemed to apply only in Group;
- two mode commands in one press behaved randomly (each mode change triggers a preset application);
- setting an effect while the unit was already Single appeared to do nothing at all.

### 4.2 The workarounds (both documented, both in V22)

1. **Preferences → Effects → uncheck `Restore parameters when switching FX`.**
   This is the fix the 2012 DJ TechTools thread found for exactly our symptom
   (*"traktor just ignores everything after the mode=single if the effects unit was in group mode
   previously"*). It helps, but in 2.5+ buttons are still reset on a mode change.
2. **Append `FX Store Preset` (command `326`) as the LAST command of the press.**
   Order becomes `change → your commands → store → apply`, so the snapshot that gets applied *is*
   the state you just built. This is the trick that makes one-press FX buttons survive.

### 4.3 Ordering and mode rules (rig-proven)

- Rows bound to one control execute **top-down** (last mode command wins).
- `Effect N Selector` writes **Group slot N**. It does not touch the Single effect while the unit
  is in Single.
- The switch `FX Unit Mode Selector` → `Single` **promotes Group slot 1** into the single effect.
- Therefore the reliable Single recipe is, in this order:
  `mode GROUP` → `effect N` → `mode SINGLE`, all on the same button, ungated.
- Two mode commands in one press are unreliable; the reverse order (effect before mode GROUP)
  never works.
- **Activation differs by mode:** in **Single** the effect is switched on with `Unit On (FX Unit)`;
  in **Group** each slot has its own `Button 1/2/3`. Our existing `Button 1/2/3` rows are inert in
  Single mode. (User-confirmed domain knowledge, matches all tutorials.)

### 4.4 What a real "one press = exact sound" button needs

All three tutorials agree on 5–7 commands per button:

```
FX Unit Mode Selector   Direct → Single or Group
Effect 1/2/3 Selector   Direct → effect         (in Group: slot 1, 2, 3)
Dry/Wet Adjust          Direct → value
Knob 1/2/3              Direct → values
Unit On (Single)  /  Button 1/2/3 (Group)       hold or toggle
FX Store Preset         last
```

V22 only implements mode + effect + store. Parameters and on/off are still whatever they were,
which is why the same effect can sound different every time. That is the **next layer**.

---

## 5. Effect value space: POSITIONAL, one table for both modes

Rig-confirmed (V20 probe B): value `19` displays as **Turntable FX in a Group slot**, which is
position 19. cmdr's `Enums/Effect.cs` says 19 = Reverb, so **cmdr's sparse internal IDs are not the
operative table**. The positional table applies in Group *and* Single.

`scripts/traktor_effects.json` → key **`single`** = the operative 44-entry list, index = dropdown
position. Max index is **43**; anything higher is silently clamped (this is how 84 and 62 became
random effects).

```
 0 no Effect        11 Filter           22 Ringmodulator    33 WormHole
 1 Delay            12 Filter:92 LFO    23 Digital LoFi     34 LaserSlicer
 2 Reverb           13 Filter:92 Pulse  24 Mulholland Drive 35 GranuPhase
 3 Flanger          14 Filter:92        25 Transpose Stretch 36 Bass-o-Matic
 4 Flanger Pulse    15 Phaser           26 BeatSlicer       37 PolarWind
 5 Flanger Flux     16 Phaser Pulse     27 Formant Filter   38 EventHorizon
 6 Gater            17 Phaser Flux      28 Peak Filter      39 Zzzurp
 7 Beatmasher 2     18 Reverse Grain    29 Tape Delay       40 FlightTest
 8 Delay T3         19 Turntable FX     30 Ramp Delay       41 Strretch (Slow)
 9 Filter LFO       20 Iceverb          31 Auto Bouncer     42 Strretch (Fast)
10 Filter Pulse     21 Reverb T3        32 Bouncer          43 DarkMatter
```

Traktor's dropdown prefixes the macro effects (`[M] WormHole`, `[M] Strrretch (Fast)`, …).
Full transcription source: `reference/Screenshot 2026-12-26 at 22.41.11.pdf`.

**Do not mix index spaces.** One table, both modes. `group_internal_ids` in the JSON exists only as
a historical artefact of cmdr; it is not used.

---

## 6. Mapping lineage

All files in `mappings/current/`, newest last. Only `V09` and the right-hand banks of `V13` have
been confirmed on the rig; everything after that is experimental.

| File | Rows | What it is | Rig result |
|---|---|---|---|
| `..._V07.tsi` (`BACKUP_LATEST_…`) | — | last export before scripted edits | baseline |
| `..._V08_FX1fix` | — | removed 4 duplicate `Effect 2/3 Selector` rows | partial |
| `..._V09_deckAfx` | 395 | non-FX work complete | **✅ working, best known good** |
| `..._V11_nosweep` | — | Dry/Wet sweep rows removed | fallback |
| `..._V12_leftSingle_rightGroup` | — | left presets get a mode row | ❌ no visible effect |
| `..._V13_banks` | 391 | right-hand banks built | **✅ right side confirmed** |
| `..._V14_leftSingleMode` | — | mode row gated on `FX Unit 1 Mode = Group` | ❌ gate starved it |
| `..._V14b_leftSingleMode_nogate` | — | same, ungated | ❌ same failure |
| `..._V15_PROBE_singleEffect` | — | bare Single effect select | ❌ nothing fired |
| `..._V16_singleIndices` | — | positional indices, conditional gate | ❌ only PS1 fired |
| `..._V17_PROBE_selectControls` | — | Unit On toggle probe | never reported, **moot** |
| `..._V18_PROBE_rowOrder` | 405 | row-order probe | ✅ answered: top-down |
| `..._V19_effectThenSingle` | 403 | `effect → mode Single` | ❌ needs manual Group first |
| `..._V20_PROBE_fromSingle` | 411 | mode/effect order from both modes | ✅ answered (see §4.3) |
| `..._V21_bothSidesFixed` | 412 | both-sides fix, sparse values replaced | superseded by V22 |
| `..._V22_storePreset` | 421 | **current candidate**: `mode SINGLE → effect → FX STORE PRESET` | **untested** |

### What V22 actually contains

**Left, `FX1.Select 1/2/3`, Shift-gated (`Cond2 = 2548:1`), three rows each, file order:**

| Bind | Control | Command | Value |
|---|---|---|---|
| 980 / 981 / 982 | `FX1.Select 1` | mode SINGLE → effect Delay T3 (8) → **FX Store Preset** | |
| 983 / 984 / 985 | `FX1.Select 2` | mode SINGLE → effect Turntable FX (19) → **FX Store Preset** | |
| 986 / 987 / 988 | `FX1.Select 3` | mode SINGLE → effect Gater (6) → **FX Store Preset** | |

**Right, `FX2.Select 1/2/3`, Shift-gated, Direct, one row per slot** (all positional, all ≤ 43):

| Bank | Slot 1 | Slot 2 | Slot 3 |
|---|---|---|---|
| `FX2 PS1` (914/915/916) | Strretch (Slow) 41 | Strretch (Fast) 42 | WormHole 33 |
| `FX2 PS2` (917/918/919) | Delay 1 | Reverb 2 | Filter LFO 9 |
| `FX2 PS3` (920/921/922) | Beatmasher 2 7 | Gater 6 | Tape Delay 29 |

**Neutralised rows** (user's convention: `Mapped to` → nothing / `n.a.` plus a `DELETED` or
`PROBE superseded` comment — rows are never dropped):
`34/36/40–43/47–52` stock FX2 step rows, `465–468` stock single-mode steps,
`892/905/913` old DP-based effect rows, `926–931/950–955/970–978` superseded probes.

### Still open in the FX area

- **V22 untested.** If it fails, the next suspects are, in order: the Store Preset row is too late
  or needs `Direct`/a different mode; the preset application happens *before* the last row; or
  `Restore parameters…` was still enabled. Do not go back to mode-detour designs.
- **Parameters are not set** by any preset yet (see §4.4).
- **`FX1.Mode` (bind 445)** is stock: `Direct SINGLE`, `Cond1: 2301=0`, `Cond2: M1=1` — i.e.
  `SHIFT + MODE` still manually toggles. Leave it; it is a useful escape hatch while testing.
- **Dead `M7` writer:** bind 888 sets `Modifier #7` from `FX1.Mode`, but no row anywhere tests
  `M7` (verified in V22). Harmless, but it is noise in the Controller Manager — remove it when the
  FX layer is finished.
- **`FX2` needs one sanity check**: the bank names in §6 are what the positional table says, not
  what the user has seen.

---

## 7. Tooling

| Script | Purpose |
|---|---|
| `scripts/tsi_inspect.py` | parser; `frames()`, `parse_tsi()` → devices, `DCDT` controls, `CMAD` mappings, `DCBM` bindings |
| `scripts/tsi_dump.py` | human-readable dump of a mapping (`reference/dumps/` has V07 + stock) |
| `scripts/tsi_coverage.py` | native-layer coverage audit → `reference/AUDIT_native_coverage_2026-12-25.md` |
| `scripts/tsi_write.py` | writer: `--remove-bindings`, `--unbind-bindings`, `--set-cond2`, `--set-value-raw`, `--set-comment`, `--clone` |
| `scripts/traktor_commands.json` | 497 commands, id → name |
| `scripts/traktor_effects.json` | `single` = operative positional table (see §5) |

`tsi_write.py` gotchas, learned the hard way:

- `--clone` takes **one positional string**:
  `'srcBind|newBind|<newCmdId or empty>|<interactionMode>|<value>|<controlName>|<comment>|<insertBeforeBind>|<cond1id>,<cond1val>,<cond2id>,<cond2val>'`.
  A miscounted field silently puts the anchor in the wrong slot — always dump the result and check
  file order afterwards.
- `--set-comment` syntax is `--set-comment '966:text'` (no quotes inside, one flag per row).
- `--set-value-raw` writes the float bit pattern; enum values are `0`/`1` for mode, index for
  effects.
- Cloning is safe across the two ID namespaces: new `BindingId` + new `CMAI` id (offset 8) + rewritten
  `CMAD` + appended `DCBM` entry.
- Every write must be verified with `parse_tsi()` afterwards: frame tiling, row count, bound count,
  binding uniqueness, and file order of the rows that matter.

**Workspace resets happen.** If local git history looks empty while all files are present:
`git fetch -q origin && git reset --mixed origin/<branch>` (never `reset --hard`), then restore any
file that shows as modified with `git checkout -- <file>`. Never rebase onto the user's commits —
merge forward, because rebasing dropped their screenshots twice.

---

## 8. How the user wants to be worked with

- **No step-by-step debug tours.** Swarm the problem, use existing evidence, decide. If a rig test
  is unavoidable: **one press, one question.**
- Combos of independent changes in one version are fine; one-change-per-release is rejected as
  over-cautious.
- Do not quote their spontaneous speculation back as fact — mark uncertainty explicitly. Only their
  careful notes are reliable.
- Honest diagnosis beats guessing. If an assumption was wrong, say which one and what replaced it.
- Effect picks are placeholders the assistant may choose; the user retunes them.
- Naming: left/right presets are commented `FX1 PS1`, `FX2 PS3`, …; probes `PROBE n …`.
- Deletion: `Mapped to` → nothing + `DELETED` comment. Never silently drop rows.
- Generated `.tsi` files always get a **new filename** and are experimental until rig-tested;
  never touch `mappings/stock/` or `reference/` (except `reference/` docs we write ourselves, and
  even then never the PDFs).

---

## 9. Evidence ledger for a possible MIDI rebuild

`reference/CASE_FOR_MIDI_REBUILD.md` — cases where the native layer forces a second-best solution.
Severity S1 annoyance / S2 forced compromise / S3 blocked; evidence tags `[tsi]` `[rig]` `[manual]`
`[forum]` `[hypo]`; rebuild verdict ✅ / ❓ / ❌.

Current: **R-001 … R-007**, counters S3 = 3, S2 = 4.

- **R-001** jog wheel `Learn` shows "Not Assignable" on the native layer — S3, ✅ rebuild fixes.
- **R-005 FX mode switching** — S2, **❌**: this is Traktor-internal, not the native layer. Do not
  use it as a rebuild argument. Same verdict applies to the preset-restore behaviour in §4: it is a
  Traktor bug/workaround, not something a MIDI rebuild would fix.
- **R-007 hidden native layer** — S3, ❓ the load-bearing entry: 137/137 controls have `In` rows but
  only 44/137 have `Out`/LED rows, yet 93 of those LEDs visibly work. Traktor's native device
  handling acts outside the TSI. Consequence: the native device should **stay**; migration should be
  additive, never a big-bang replacement.
- Candidate entries from this session (not yet written into the ledger): no single-mode effect
  select command exists at all (only "Effect 1/2/3 Selector" writing Group slots), and there is no
  way to set an effect's parameters other than its three knobs. Both look like S2 with verdict ❌
  (Traktor-side) — check before adding.

---

## 10. Next steps after the V22 test

1. **If V22 works:** build the full instant-gratification layer on the same buttons — add
   `Dry/Wet Adjust`, `Knob 1/2/3` values and `Unit On` (Single) / `Button 1/2/3` (Group), keep
   `FX Store Preset` last. Verify each preset sounds identical on every press.
2. **If V22 fails:** re-check the preference, then try `FX Store Preset` as `Direct` instead of
   `Trigger`, and/or drop the explicit `mode SINGLE` row (with Store Preset, a mode change may no
   longer be needed at all).
3. Retune the right-hand banks once the user has heard them (§6 table).
4. Then the parked items: Launchpad Mini beat/playing indicators, `SHIFT+KEY LOCK` = "This is the 1"
   (Set Grid Marker), Needle Strip ribbon.
5. Keep `mappings/current/` as the active line: rig-tested files without a suffix, unverified
   candidates suffixed `_EXPERIMENTAL`. Once a version is superseded and confirmed, it can move to
   `mappings/archive/` so the folder stays readable.

---

## 11. Session log 2026-12-25/26 — the FX fight, condensed

| Version | Hypothesis under test | Outcome |
|---|---|---|
| V08 | duplicate `Effect 2/3 Selector` rows cause the PS2↔PS3 hang | partial |
| V09 | non-FX work complete | ✅ good baseline |
| V10 | gate the mode row with `Cond2 FX Unit 1 Mode = Group` | backfired, removed |
| V11 | remove Dry/Wet sweep rows | ✅ simplification |
| V12/V13 | left presets: effect index + mode row | right side ✅, left side silently did nothing |
| V14/V14b | gate vs ungated mode row | identical failure → gate was starving the row |
| V15 | bare Single effect select | nothing fired |
| V16 | positional indices | only PS1 fired |
| V17 | Unit On toggle probe | never reported, moot |
| V18 | row order (`Single+Group`, `Single+effect+Group`, `Group+effect+Single`) | top-down confirmed; two mode commands unreliable |
| V19 | `effect → mode Single` | needs a manual Group first |
| V20 | full order matrix from both starting modes | **winner: `mode GROUP → effect → mode SINGLE`, works from either mode** |
| — | reading three tutorials + a forum thread | **the real cause: preset applied after the press; fix = `FX Store Preset` + preference off** |
| V21 | both-sides fix, sparse values → positional | superseded by V22 |
| V22 | `mode SINGLE → effect → FX STORE PRESET` | **untested, next** |

---

## 12. New workstream 2026-12-31: Launchpad Mini instant-gratification FX

Added this session; full detail in
[`reference/RESEARCH_2026-12-31_launchpad_mini_instantgrat.md`](reference/RESEARCH_2026-12-31_launchpad_mini_instantgrat.md).
This does **not** change §0–§11: the DDJ-T1 FX layer and the V22 test are still the active line.

**The idea:** a Novation Launchpad Mini beside the DDJ-T1 as a one-press = fully dialled-in effect
controller, routed to **FX3 / FX4** so **FX1 (Single)** and **FX2 (Group)** stay untouched.

**What the references are (verified this session):**

- DJTT **2972** *"How to InstantGrat Template"* (flashflooder, 2014) — 1-deck, 16-button, fully
  commented; the cleanest recipe and the simultaneous-hold modifier trick. Traktor 2 era.
- DJTT **800** *"LAUNCHPAD FIGHTER 4"* (JWiLL, 2012) and **4449** *"JWiLL Launchpad Fighter
  (Rick Manz Edit) 2.2"* (2015) — 4-deck Launchpad mappings; `4449` is the source of the user's
  `JWLPF_TL.tsi`. **`4449` is a Launchpad/Launchpad Mini/Launchpad S mapping, not a VCI-400 map.**
- DJTT article *"How To Create Instant Gratification-Style Effects…"* (2014-07-14) — the 7-command
  recipe: mode → effect → Dry/Wet → Knob 1/2/3 → Unit On/`Button 1/2/3` → **`FX Store Preset`**.

**Hard facts and one correction:**

- The 2014 template needs **4 FX units** (1 Single + 3 Group). We have only FX3/FX4, so a 1:1 port
  is impossible — a smaller structure must be chosen (research doc §5).
- Launchpad Mini **MK2** (sticker 09/2018) uses the **MK2 protocol**: Session grid = notes
  **11–88** (`+10` per row), right column 19/29/…/89, top row CC 104–111, channel 1, 128-colour
  velocity palette, flash = ch2 / pulse = ch3. MK1/Launchpad S/Mini MK1 use **0–7 / 16–23 / …**.
  The relayed claim that MK2 uses `0x00–0x07` and MK3 uses `11–88` is **backwards** — JWiLL's mapping
  is **MK1-layout**, which is why DJTT comments report it failing on an MK2. Pad notes must be
  remapped, not trusted.
- `FX3`/`FX4` exist only with **Preferences → Effects → FX Unit Routing → 4 FX Units**. Commands
  `338 FX Unit 3 On` / `339 FX Unit 4 On` are present. **FX-unit targets are `0`–`3`, not `4`–`7`:**
  cmdr `MappingTargetDeck` gives FX1=0, FX2=1, FX3=2, FX4=3, and the factory file's FX2 rows use 1.
  `scripts/tsi_dump.py` still labels `4`–`7` as "FX Unit 1–4"; that label is wrong and is a tooling
  gap (it also labels FX rows with 0–3 as "Deck A–D"). FX3 = 2 and FX4 = 3 are source-backed, not
  yet rig-tested.
- **User decisions (2026-12-31):** enable 4 FX Units; **FX3 = Single, FX4 = Group** (4 slots:
  1 Single + 3 Group); first build = **4×4 PoC**. This overrides the research §5 recommendation
  (Option A, Group + Group).
- A straight port fails on the §4 mechanism: every preset press must end with **`FX Store Preset`**
  and `Restore parameters when switching FX` must be **unchecked**.

**Built (EXPERIMENTAL, untested on the rig):**

- `scripts/tsi_build_generic.py` writes a Generic-only `.tsi` (one device, no `Pioneer.DDJ-T1`). It
  takes NIXML root and DIOI from the stock backup and the DDCI/DDCO control list (DCDT entries) from the cmdr
  factory fixture (`/tmp/pio.tsi`; fetch command in the script docstring; not committed). It
  re-parses its output and asserts the row invariants (AutoRepeat 0, Invert 0, conditions 0,
  targets 0–3, every DCBM name exists in DCDT).
- Output: `mappings/current/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi` — 40 rows, port
  `Launchpad Mini MK2` (**placeholder: the rig must confirm the exact name**). Row dump:
  `reference/dumps/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL_rows.md`.
- Layout: pads 11–14 = 4 slots (11 = FX3 Single / Beatmasher 2; 12/13/14 = FX4 Group slots 1/2/3 /
  Gater, Tape Delay, Filter:92 LFO). Every trigger pad ends with `FX Store Preset`. Pads 21–24 =
  FX3 routing to A/C/B/D; pads 31–34 = FX4 routing to A/C/B/D. **Pads 41–44 unassigned** (no
  parameter-pad design agreed). **No LED rows** yet (`JWLPF_TL` not uploaded). Effect picks and
  0.5 placeholders are ours; the user retunes them.
- Noticed while building: the V22 comment on `FX1.Select 2`/`FX1 PS1` reads "Delay T3 8", but the
  positional table (§5) says Delay = 1 (Gater = 6 matches). Treat the V22 comment as wrong until checked.
- Not verified: the file loads in Traktor; the Generic-only import does not disturb the DDJ-T1
  config; `Knob 1–3` and `Dry/Wet` on a Button press behave as Direct; `Effect 1 Selector` sets the
  Single effect in SINGLE mode; `Knob` rows on pad 12–14 do not clobber another slot.

**Next rig tests (one question each):** (1) Learn: is the port `Launchpad Mini MK2`? (2) Import
the file alone: does it load, and does the DDJ-T1 mapping survive? (3) Pad 11 only: does FX3 go
Single with Beatmasher 2 and does it stay after the press? (4) Pad 12 only: does FX4 slot 1 become
Gater and stay after the press? Then the routing pads.

**Blocked on (user):** upload `JWLPF_TL.tsi` (for the MK2 LED colours and pad remap check); confirm
the rig tests above.
