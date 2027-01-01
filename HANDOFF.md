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

Full detail: [`reference/RESEARCH_2026-12-31_launchpad_mini_instantgrat.md`](reference/RESEARCH_2026-12-31_launchpad_mini_instantgrat.md)
(read its second-pass banner first). This does **not** change §0–§11: the DDJ-T1 FX layer and the V22 test
are still the active line.

**Status: STOPPED before rig testing.** The built file
`mappings/current/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi` (commit `814306f`) is **superseded**:
it used the wrong grid (full-size MK2 notes 11–88) and the wrong Single order (pad 11). **Do not load or test it.**
Nothing on the Launchpad has been run.

**The idea:** a Launchpad Mini beside the DDJ-T1 as a one-press effect controller, routed to **FX3 / FX4**,
so **FX1 (Single)** and **FX2 (Group)** stay untouched. Decisions (user, 2026-12-31): 4 FX Units enabled;
**FX3 = Single, FX4 = Group**; first build = **4×4 proof of concept**.

**Decision (user, 2026-12-31): effect pads are HOLD, not Toggle.** Hold means on while pressed, off on release.
Consequences for the rebuild (not yet built):
- Pad 11 (FX3 Single): `Mode SINGLE` → `Effect 1` → dry/wet/knobs → `Unit On` as **Hold** → `FX Store Preset` last (Trigger).
  The Hold release is a Direct-0 row with `M1=0` where SHIFT can be released first (SYSTEM_INSTRUCTIONS safety rule).
- Stacking ("Both"): several Hold pads on one unit collide at release. The 2014 counter method (Modifier #8,
  Invert, duplicated rows `M=0` and `M=1`) is required. It is untested and limited to counts the counter can hold.
- Grid is still open: the Learn test decides legacy `112`/`7` vs MK2 `11`/`88`. The 40-row file is stale (Toggle, `11–88`).
- Still unanswered: FX4 Single in the user's Preferences (decision was Group); "Restore parameters" is ON (repo says off).

**Corrections and measurements (2026-12-31, fourth pass):**

- **Settings export vs "2 FX Units":** the export does **not** show 2 FX Units. `Status.4 FX Units = 1` (4 FX Units on),
  matching the screenshot. The FX-panel values are still FX1 Single, FX2 Group, FX3 Single, FX4 Single, and restore-on-switch is ON.
  The export matches what is on screen, so it needs no re-export.
- **Controller table size (measured):** the built 40-row file's device has DDCI (control list) 4,113 entries (228,402 bytes)
  and DDCO (outputs) 4,112 entries (228,324 bytes), about 456 KB combined. Each JWiLL Generic device has DDCI 4,112 and
  DDCO 4,112 at 228,324 bytes each. The earlier "466 KB" was close, but it was not measured at the time.
- **Slow Preferences cause:** a hypothesis, not confirmed. Its claim that Traktor parses DDCI/DDCO on each Preferences open
  has no source. Trimming DDCI/DDCO to the Launchpad's notes is untested. Learn may depend on the full list (unknown).
  Rig test needed; no build change until then.
- **Architecture options (recommendation, not a decision):**
  - Group+Group (FX3 Group, FX4 Group): 6 slots (3 per unit). No mode switching at press time, so the mode-change
    snapshot issue does not arise for the mode. Each slot is its own Button 1–3 (370–372), so Hold per slot can stack
    without a counter: 3 holds per unit, each an independent effect instance. Whether Group slots run together is UNVERIFIED.
  - Single+Group (current: FX3 Single, FX4 Group): 4 slots, but FX3 needs `Mode` plus `Unit On`; the repo's Single recipe
    (mode and effect on one press) is the one exposed to the preset snapshot. It can stack only via counters.
  - Open blocker for both: FX Unit Target numbering (0–3 vs 4–7) is still unresolved. The build's TGT_FX3/TGT_FX4 values
    are an assumption.
  - Open for both: FX3 shares a panel with FX1 (DDJ-T1). Check whether setting FX3 to Group changes FX1 behaviour.
- **Panel mode for the rebuild:** the user chose 4 FX Units, so this path is settled. The cramped mini-panel is accepted.

**CONFIRMED on the rig (user Learn test, 2026-12-31):** Launchpad Mini (not full MK2) uses the legacy X-Y grid.
- In/Out port: `Launchpad Mini (Launchpad Mini)`.
- Origin top-left. Key = 16×Row + Column, channel 1.
- Top-left (0,0) = note 0 (C-1, inferred from G-1). Top-right (0,7) = note 7 (G-1, verified). Bottom-left (7,0) = note 112
  (E8, verified). Scene column A..H = notes 8 … 120 (G#-1 … C9, verified). Top round row = CC 104–111 (verified).
- LEDs: legacy bi-colour (green/yellow/orange/red). Not RGB.
- Note names above checked against the repo convention (note 0 = C-1): all match.
- The build's note grid (`10r+c`) is WRONG for this device. Use `16r+c`.

**FX target evidence from JWiLL (read-only, not a rig result):** all 4-deck FX rows use targets 0–3 (plus -1). No row
uses 4–7. The FX On rows' targets look like deck routing, not unit IDs, so this does not settle the unit numbering.
The FX Unit Target question stays open until the rig check.

**DECISION (user, 2026-12-31): Single+Group.**
- FX3 = Single: 4 different Single effects on Row 1 (user's examples: Turntable FX, Iceverb with FRZ, Beatmasher 2 with
  Rev, Gater). Purpose: test Single swapping and parameters on press 1.
- FX4 = Group: 3 fixed stackable slots on Rows 2–4.
- User will uncheck "Restore parameters when switching FX" before testing.
- Effect parameter names (FRZ, Rev) are the user's words, not yet mapped to Traktor controls. Do not invent them.

**FX Unit Target numbering: RESOLVED to 0–3 (from real rows, 2026-12-31):**
- `scripts/tsi_inspect.py` read the factory backup and V07–V16 DDJ-T1 files. FX Unit Mode and Effect Selector rows use
  targets 0 and 1 for FX1 and FX2 (for example `FX Unit Mode {0: 13, 1: 2}`).
- So the convention is 0-based unit index: FX3 = 2, FX4 = 3. Targets 4–7 appear in no real row. `tsi_dump.py`'s 4–7 note is wrong.
- Caveat: 2 and 3 have not appeared in any real file yet, so the first rig test on FX3/FX4 is the proof.
- `FX1 On` / `FX2 On` targets 0–3 are deck routing (A–D), not unit IDs.

**Open design conflict for the Single+Group build (not yet resolved):**
- On one shared Single unit, a Hold `Unit On` release turns the unit off. If Pad A is held and Pad B is pressed, B takes
  the effect, and releasing A then sends Unit On 0, which also kills B. Needs a decision before the build.
- Layout of routing pads (FX3 A/C/B/D and FX4 A/C/B/D) is unplaced now that Rows 2–4 are FX4 slots.

**BUILD (2026-12-31): legacy X-Y Single+Group 4×4 PoC, EXPERIMENTAL, untested.**
- File: `mappings/current/launchpad_mini_legacy_xy_4x4_singleGroup_EXPERIMENTAL.tsi`. 64 mappings. Port `Launchpad Mini (Launchpad Mini)`.
- Row dump: `reference/dumps/launchpad_legacy_xy_4x4_singleGroup_EXPERIMENTAL_rows.md`.
- Layout (1-based row/col, note = 16×(row−1)+(col−1)): row 1 cols 1–4 = FX3 Single pads (Turntable FX 19, Iceverb 20,
  Beatmasher 2 7, Gater 6), each Hold Unit On; row 2 col 1 / row 3 col 1 / row 4 col 1 = FX4 Group slots 1–3 (placeholders
  Gater 6, Tape Delay 29, Filter:92 LFO 12), each Hold Button 1–3; row 2 cols 5–8 = FX3 routing A/C/B/D (Toggle); row 3
  cols 5–8 = FX4 routing A/C/B/D (Toggle). Row 4 cols 5–8 and rows 5–8 unassigned.
- Placement of routing pads on rows 2–3 is my choice; the user's answer said only "columns 5–8 of rows 2–4".
- Targets: FX3 = 2, FX4 = 3 (from the real-row evidence above). Still needs the rig test.
- Placeholders: Dry/Wet and Knob 1–3 = 0.5. Iceverb FRZ and Beatmasher 2 Rev are NOT mapped (user chose placeholders).
- Hold on the four Single pads: the shared-unit release risk is accepted for this test (user decision).
- Hold release safety row: not added. It applies only to a SHIFT modifier, and this device has none.
- DDCI/DDCO kept whole (4,113 / 4,112). The slow-Preferences trim is NOT applied (untested).
- Template fixture `/tmp/pio.tsi` was re-fetched from cmdr (GPL-3.0). The generated .tsi embeds its control list. Licence review still open.
- The earlier `launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi` is superseded. Do not test it.

**REVISION 2 (2026-12-31): `mappings/current/launchpad_legacy_xy_4x4_singleGroup_v2_EXPERIMENTAL.tsi`, 58 rows, untested.**
- Change 1 (user request, done): FX4 Group slot pads write only their own knob (slot 1 = Knob 1, slot 2 = Knob 2, slot 3 = Knob 3)
  plus Dry/Wet, effect, mode, Button hold, and FX Store Preset. The old v1 file is superseded.
- Group starting values = the user's suggestions, NOT verified against NI: Dry/Wet 0.85, Knob 1 0.68, Knob 2 0.70, Knob 3 0.65.
- Change 2 NOT made: FX3 Single pads are unchanged, so the user's r1c1→r1c2 test stays clean. If Single→Single fails on press 1,
  switch to the repo-verified order GROUP → Effect → SINGLE. Raw FX Store Preset value (0 vs 16) is unverified; not changed.
- Change 3 (queued, not built): the 4-rate stacked Single row with the Modifier #8 counter. Starts after r1c1→r1c2 and FX4
  routing pass on the rig. Modifier scope is per mapping (NI manual).

**Parameter suggestions from the user, checked against NI Effect Reference excerpts (2026-12-31):**
- Turntable FX: the manual says the **ON** button behaves like **BRK**, and the knob like **B.SPD**. So Unit On (held) already
  brakes. A separate Button 1 = BRK is not needed. RCK and REW are buttons, not knobs, so the user's "Knob 2 = RCK" and
  "Knob 3 = REW" are wrong.
- Iceverb: manual knobs = ICING, COLOR, SIZE; button = FRZ. The user's "PRE" does not appear in the excerpt.
- Beatmasher 2: manual knobs GATE, ROT, LEN; buttons WRP, REV. The user's order matches that list, but left-to-right numbering is unverified.
- Gater: manual knobs NOISE, SHAPE, RATE; buttons STT, MTE. The user's order is unverified.
- Single pad values therefore stay at placeholders until the names are confirmed on the rig.

**REVISION 3 (2026-12-31): `mappings/current/launchpad_legacy_xy_4x4_singleGroup_v3_EXPERIMENTAL.tsi`, 121 rows (110 In, 11 Out). Untested.**
- **Correction to the request:** v2 had 0 Out rows, 0 Modifier rows, and 0 conditions. Rows 4,5–4,8 (notes 52–55) were not in the file. v3 builds the stacking rows from scratch.
- **Stacking (r4c5–r4c8 = notes 52–55, Beatmasher 2, 4 rates):** press rows = GROUP, Effect 1 = Beatmasher 2 (7), SINGLE,
  Dry/Wet 1.0, Knob 1 0.65, Knob 2 0.0, Unit On Direct 1 (the first four are gated M8=0, as specified), then Knob 3 = rate
  (every press), then Modifier #8 Increment, then FX Store Preset last. Release rows = Unit On Direct 0 Invert gated M8=1,
  Modifier #8 Decrement Invert, Unit On Direct 0 Invert gated M8=0.
  - Deviation: FX Store Preset is placed last in the press (repo rule), ungated, not inside the M8=0 block.
  - Rates (0.35/0.60/0.80/0.95) and the setup values are the user's starting values, not verified against NI.
  - Inc/Dec + Invert matches NI's "How to map instant effects in TRAKTOR" guide (verified in search excerpt).
  - Limit: the four stacking pads share FX3 Single with the Single pads r1c1–c4. Pressing across both groups interacts (untested).
- **LED Out rows (11):** palette from the legacy formula 16×Green + Red + 12, not copied from JWiLL.
  - Dim resting = 28 (green 1), bright active = 60 (green 3). JWiLL CL/CR use (13, 15) = red dim/bright, which fits the formula.
  - JWiLL TL uses MIDI values up to 127 (for example 124, 127), which the legacy formula cannot produce (max 63 plus flags).
    Those values don't match the legacy palette, so I did not copy them. Needs a rig look.
  - LED control ranges (min 1/0, max 1/1) are my reading of the "0..1 solid ON" rule. JWiLL's Unit On rows use (1,1)/(1,1). UNVERIFIED.
  - Conditions follow JWiLL's pattern (cond on 2301 FX Unit Mode and on Effect Selector). Single pads: Unit On, gated on Effect = own effect and Mode = Single.
    Group slots: Button k, gated on FX4 Mode = Group. Stacking pads: Unit On, gated on Effect = Beatmasher and Mode = Single.
  - Limits (untested): LEDs go stale when another effect is selected. The four stacking pads light together.
- Checks run: LED note names all present in the device's DDCO output list (4,112 names). CMAD header and conditions re-parsed; condition ids 2555 = Modifier #8, 362 = Effect 1 Selector, 2301 = FX Unit Mode.
- Modifier #8 is in use only by the stacking pads. The DDJ-T1 device has its own modifiers (per mapping).

**REVISION 4 (2026-12-31): `mappings/current/launchpad_legacy_xy_4x4_singleGroup_v4_EXPERIMENTAL.tsi`, 129 rows (110 In, 19 Out). Untested.**
- Change A (done, user request): Group slot LED rows (r2c1–r4c1, rows 115–117) use Controller Range 1..1 (min and max).
  Evidence against the reason given: JWiLL TL's Button 2 rows use 0..1, so the pattern is not settled. UNVERIFIED.
- Change B (done, user request): 8 routing LED rows. r2c5–r2c8 = FX Unit 3 On (338) with the pad's deck target (A 0, C 2, B 1, D 3).
  r3c5–r3c8 = FX Unit 4 On (339), same targets. All at Controller Range 1..1, dim 28, bright 60, no conditions.
- Not changed: cond targets. The committed v3 file already has cond1 target 2 (FX3) on r1c1–r1c4 and r4c5–r4c8, and 3 (FX4)
  on r2c1–r4c1. The user's report of 0 does not match the file. JWiLL (condition target 2/3 on 2301) and the stock DDJ-T1
  (0/1 for FX1/FX2) both use the unit index, so the file matches the real-file convention.
- Not changed: LedBlend. The committed file has LedBlend 1 on every Out row, not 0 as reported. Needs a rig check of what Traktor shows.
- Row numbering: the user's "rows 114–116" = file rows 115–117 (the file counts from 1).
- Open: whether Traktor shows cond target and Blend values the same way the file stores them. Ask for a screenshot of one LED row.

**New evidence (2026-12-31, third pass):**

- **JWiLL zip** (`reference/JWLPF_2_2_{CL,CR,TL,TR}.tsi`, `reference/INSTALL.txt`, copied from `main` commit `cb45d5e`).
  The install sheet says import 4 files individually, Launchpad as In/Out port, and set the FX in a fixed order.
  `JWLPF_2_2_TL.tsi` holds **four** devices (CL 60 rows, CR 41, TL 495, TR 473), so importing it imports all four.
  Ports are `Launchpad Mini (Launchpad Mini)` for TL/TR and `Launchpad (Launchpad)` for CL/CR. This replaces my
  placeholder `Launchpad Mini MK2`.
- **Grid:** every JWiLL note sits inside the legacy X-Y 8×8 + scene grid (rows 0–7, columns 0–8). That supports the
  legacy layout. Two TL/TR devices also use `Ch03` notes (for example `B3`), which I have not explained.
- **FX order confirmed:** the user's settings export `Audio.FX.Selection` (43 effects, decoded by
  `scripts/tsi_settings.py`) matches the install sheet's 32-effect order exactly, then 11 extra effects. Positions
  equal the positional table, so Tape Delay = 29 and Beatmasher 2 = 7 are confirmed from the user's own settings.
- **Current user settings (screenshots and export agree):** 4 FX Units = on; FX Panel Mode FX1 Single, FX2 Group,
  **FX3 Single, FX4 Single** (the decision was FX4 Group, so this differs); **"Restore parameters when switching FX" =
  ON** (the repo workaround says off); FX unit routing Insert on all four (`Status.Effect Routing` raw 1;1;1;1, unresolved).
- Export of `reference/settings_export_other_categories_for_repo.tsi`: "Controller Mappings" unchecked, so it holds no
  device. `tsi_inspect.py` finds no devices there; use `tsi_settings.py`.

**Corrected hardware facts (second pass, 2026-12-31; sources in research §2):**

- The Mini MK2 is **bi-colour** (green/yellow/orange/red), **not RGB** `(support)`. Hauptwerk report
  agrees `(forum)`. The full-size MK2 manual (RGB, 11–88) does **not** describe it.
- Grid = **legacy X-Y**: origin **top-left**, **Key = 16 × Row + Column**, scene column 8, 24, … 120,
  top round buttons CC 104–111, channel 1. Corners: top-left `C-1`/0, bottom-left `E8`/112,
  top-right `G-1`/7, bottom-right `B8`/119 (Traktor names; computed).
- LED velocity = 16 × Green + Red + 12 (bi-colour only, no RGB SysEx).
- Conflict: one private README (`aixier/launchpad-band`) reports a Mini MK2 with the MK2 11–88 grid
  and RGB. Unverified, not used.
- My earlier claim "MK2 / Mini MK2 use 11–88" was **wrong** for this unit.

**Corrected design rules (repo-verified or sourced):**

- **Effect pads = `Hold`** (press on, release off). The DJTT article describes the effect staying on
  while buttons are held and turning off on the last release. Routing pads (`FX Unit N On`) stay `Toggle`.
- **Single recipe = `mode GROUP` → `Effect N Selector` → `mode SINGLE`, same press**, then
  `FX Store Preset` last (SYSTEM_INSTRUCTIONS "Verified FX rules"; §4.3). The first build's pad 11 broke this.
- **Modifier scope (corrected 2026-12-31):** NI's Traktor Pro manual (Controller Manager, Modifiers): *"A Modifier
  is always restricted to the mapping it is part of … Each mapping can have up to eight Modifiers (M1 to M8)."*
  So each device has its **own** M1–M8. The DDJ-T1 file's M1–M6 do **not** limit the Launchpad device. My earlier
  "global across devices" claim was wrong. Confirmed by the manual text, not yet on the rig.
  Evidence in the repo: `JWLPF_2_2_TL.tsi` holds four Generic devices (CL, CR, TL, TR). Devices 3 and 4 (comments `JWLPF_2.2_TL` and
  `JWLPF_2.2_TR`) each read and write M1–M8. The two files are the same size but not byte-identical.
- FX-unit targets are `0`–`3` (FX1–FX4), not `4`–`7` (cmdr `MappingTargetDeck`; stock FX2 = 1).

**Stacking decision (user, 2026-12-31): BOTH**, now possible. One mapping = 8 modifiers, so each stacked FX group
can have its own counter (the user's "4 rates per FX" idea). Counters must not be shared across groups.

**Next (after the user's answer):**

1. Rig test (one question): `Add In…` → `Learn`, press **bottom-left**, then **top-right**.
   Legacy X-Y expects `E8` then `G-1`; full-size MK2 expects `B-1` then `E6`. Anything else = re-derive.
2. Choose the 4×4 block on the confirmed grid (top-left `0–3/16–19/32–35/48–51` or bottom-left
   `64–67/80–83/96–99/112–115`).
3. Rebuild the rows with Hold for effect pads, the corrected Single order, FX Store last, and one
   stacking counter on Modifier #8 ("Both" decision). `scripts/tsi_build_generic.py` `ROWS` are superseded until then.

**Unverified claims to test, not assume:** (a) duplicated imports of one device: whether their modifiers share state;
(b) a possible slow Preferences cause: each Generic MIDI device in JWiLL's file embeds 4,112 control entries (DCDT),
and the whole 4-device file is 2.8 MB. The built 40-row file is 622,788 bytes. I have not measured the per-device share of
the bytes, so the cost is unquantified. The user recalls a slow Preferences experience from an earlier multi-import
setup; the repo has no record of it.

**Tooling gaps:** `scripts/tsi_dump.py` labels FX targets `4`–`7` as FX Unit 1–4 (wrong; should be `0`–`3`).
`tsi_build_generic.py` hard-codes the superseded grid and rows.

**Blocked on the user:** the Learn test (§1 above); a decision on the FX settings below.

**Blocked on the user:** the Learn test (§1 above); a decision on removing the dead M7 writer (bind 888) in the DDJ-T1 candidate; upload of
`JWLPF_TL.tsi` (for the grid check). Still pending from before: the V22 rig test.
