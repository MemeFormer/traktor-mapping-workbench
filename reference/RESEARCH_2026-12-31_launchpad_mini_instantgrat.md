# Research: Launchpad Mini instant-gratification FX for Traktor 3.5 (2026-12-31)

New workstream: add a **Novation Launchpad Mini** beside the DDJ-T1 as an instant-gratification
("one press = a fully dialled-in effect") controller, routed to **FX3 / FX4** so the DDJ-T1 keeps
**FX1 (Single)** and **FX2 (Group)** untouched.

This document is the information-gathering pass: what the DJTT references actually are, what the
Launchpad Mini MK2 really sends, which Traktor 2 → Traktor 3.5 changes matter, and what is still
undecided. Sources are tagged: `(manual)` manufacturer doc, `(repo)` this repository,
`(djtt)` DJ TechTools page/article, `(forum)` DJTT forum, `(hypo)` unverified.

Related: `RESEARCH_2026-12-25_tsi_tooling.md` (TSI format, §Addendum 3 = the FX preset mechanism),
`HANDOFF.md` §4 (the mechanism), `SYSTEM_INSTRUCTIONS.md` (working rules).

---

## 1. The references, and what each one actually is

Downloads on `maps.djtechtools.com` sit behind a login. We must **not** try to bypass that; the
user is uploading `JWLPF_TL.tsi` themselves. Everything below was read from public pages.

| # | Reference | What it is | Usable for | Caveats |
|---|---|---|---|---|
| 1 | DJTT mapping **2972** — *"How to InstantGrat Template"* by **flashflooder** (2014-06-30, v1.0.0, 471 dl) | 1-deck (Deck A), 16-button, fully commented Instant-Grat template; Midi Fighter note data | **Primary recipe.** Cleanest FX stack, button-numbered comments, the simultaneous-hold modifier trick | Traktor 2.x era: old effect indices, no `FX Store Preset`, Deck A only |
| 2 | DJTT article *"How To Create Instant Gratification-Style Effects for Traktor and Play Them Musically"* (2014-07-14) | The companion how-to: the 7-command recipe + the modifier trick | **Primary recipe text** | Same era |
| 3 | DJTT mapping **800** — *"LAUNCHPAD FIGHTER 4 — 4 Decks of Instant Gratification FX"* by **JWiLL** (2012-10-09, v1.1.0) | 4-deck Launchpad mapping (Launchpad / Launchpad S / Mini), FX + hotcues + LEDs | 4-deck layout thinking, LED velocity colours | Traktor Pro 2; **MK1 note layout** |
| 4 | DJTT mapping **4449** — *"JWiLL Launchpad Fighter (Rick Manz Edit) 2.2"* (2015-05-20) | Controllers listed: **Novation Launchpad, Novation Launchpad Mini, Novation Launchpad S** | The source of the user's `JWLPF_TL.tsi` (JWiLL **L**aunchpad **F**ighter, **T**op-**L**eft) | Traktor 2; MK1 note layout |
| 5 | DJTT article *"Super Combos — Controllerism Meets Street Fighter"* (2011-02-07) | The origin of the concept | Background | Traktor 2 |
| 6 | Forum thread *"Instant gratification mapping combo effects"* (2011-09-04) | Lists the Traktor 2 effects behind the 5 super combos | Cross-checking effect names | Traktor 2 effect IDs |

**Correction to the relayed note:** mapping `4449` is **not** a VCI-400 mapping. Its DJTT page
title is *"JWiLL Launchpad Fighter (Rick Manz Edit)2.2"* and its controller list is Launchpad /
Launchpad Mini / Launchpad S `(djtt)`. The `1045` / `408` guesses are moot.

### 1.1 What the 2014 template actually contains `(djtt)`

- **Bottom row (buttons 1–4):** a **Single** effect ("The Slicer") in **FX Bank 1** — 4 pads, one
  effect, different rates/params.
- **2nd row (buttons 5–8):** **FX 2 slot 1 = Beatmasher** — again 4 pads, one effect, 4 rates
  (the "play the beatmasher musically" trick).
- **2nd from top (9–12):** FX 2 slot 2 = Flt92 LFO, FX 2 slot 3 = Tape Delay, FX 3 slot 1 = Gater,
  FX 3 slot 2 = Flanger.
- **Top row (13–16):** FX 3 slot 3 = Mulholland Drive, FX 4 slot 1 = Reverse Stretch,
  FX 4 slot 2 = Reverb, FX 4 slot 3 = Delay.

So it is **1 Single unit + 3 Group units = 10 effect slots across 4 FX units**. That is the
structural fact that decides our adaptation: we only have **two** spare units (FX3, FX4).

---

## 2. Launchpad Mini MK2 — verified MIDI facts

### 2.1 Which model it is

- Sticker **09/2018** on the back `(user)`. Launchpad Mini MK2 is the 2015 model; Mini MK3 arrived
  late 2020. A 2018 date is consistent with **MK2**.
- **One look to settle it:** the back label / boot screen names the exact model ("Launchpad Mini
  MK2" vs "Launchpad Mini"). MK1 has **bi-colour red/green** pads (amber = red+green); MK2 has
  **RGB** pads `(manual)`. The old note "red/green/amber" describes MK1, so the label is the
  deciding evidence `(hypo)`.

### 2.2 Protocol and note layout `(manual)`

Primary source: **Launchpad MK2 Programmer's Reference Manual v1.03** (Focusrite, FFFA001298-03).
The Mini MK2 enumerates as *Launchpad MK2* and uses the MK2 RGB/SysEx protocol
`(forum, community hardware test 2026-10; Launchpad95 device table)`. Novation's own support article
groups *Launchpad Mini MK1 and MK2* as fixed-note (non-remappable) models `(manual)`.

Three note layouts `(manual)`:

| Layout | Byte | Purpose | Grid notes |
|---|---|---|---|
| Session | `00h` | default grid, `+1` = right, `+10` = up | **11–88** |
| User 1 (Drum) | `01h` | drum-rack blocks | 36–107 in 4×4 blocks |
| User 2 | `02h` | same as Session | **11–88** |

- **Session layout uses MIDI channel 1.** User 1 / User 2 use a bootloader-selectable channel
  (User 1: 6/7/8, User 2: 14/15/16) `(manual)`.
- **Right column** round buttons: notes **19, 29, 39, 49, 59, 69, 79, 89** (bottom→top).
- **Top row** round buttons: **CC 104–111**, layout-independent `(manual)`.
- **LEDs:** note-on velocity = index into a **128-colour palette**, `0` = off; a note-on with
  velocity 0 or any note-off turns the LED off. Flashing = send on **channel 2**, pulsing =
  **channel 3**, stop = channel 1. Full RGB is available via SysEx `(manual)`.

**Session grid, top row first (MIDI number : Traktor's DCDT note name):**

```
81:A5  82:A#5 83:B5  84:C6  85:C#6 86:D6  87:D#6 88:E6   | 89:F6
71:B4  72:C5  73:C#5 74:D5  75:D#5 76:E5  77:F5  78:F#5  | 79:G5
61:C#4 62:D4  63:D#4 64:E4  65:F4  66:F#4 67:G4  68:G#4  | 69:A4
51:D#3 52:E3  53:F3  54:F#3 55:G3  56:G#3 57:A3  58:A#3  | 59:B3
41:F2  42:F#2 43:G2  44:G#2 45:A2  46:A#2 47:B2  48:C3   | 49:C#3
31:G1  32:G#1 33:A1  34:A#1 35:B1  36:C2  37:C#2 38:D2   | 39:D#2
21:A0  22:A#0 23:B0  24:C1  25:C#1 26:D1  27:D#1 28:E1   | 29:F1
11:B-1 12:C0  13:C#0 14:D0  15:D#0 16:E0  17:F0  18:F#0  | 19:G0
```

Traktor's DCDT note naming uses **C-1 = note 0** (so note 60 = `C4`), while Novation's manual
calls note 60 `C3`. The table above is cross-checked against the manual's figure 5 `(manual)` —
do not mix the two conventions.

### 2.3 The correction that matters most

The relayed rule — *"MK1/MK2 use `0x00–0x07` / `0x10–0x17` style notes, MK3 uses `11–88`"* — is
**backwards** `(manual)`:

| Model | Grid notes |
|---|---|
| Launchpad (2009), Launchpad S, **Mini MK1** | `0–7`, `16–23`, `32–39`, … (start 0, `+16` per row) |
| Launchpad MK2, **Mini MK2**, Mini MK3 (legacy) | `11–88` (start 11, `+10` per row) |

Consequence: **JWiLL's Launchpad Fighter was written for the MK1 layout.** The DJTT comments on
mapping 800 say exactly that: *"unable to get this to work with launchpad mk2 — only a few buttons
light up and two fx work"* and *"Stable with Launchpad S"* `(forum)`. So the pad notes in
`JWLPF_TL.tsi` are **MK1 notes and must be remapped**, not trusted as the MK2's real notes.

**One rig test (user, Mac):** connect the Mini, put it in Session layout, in Traktor
`Add In…` click **Learn** and press **two opposite pads** (bottom-left and top-right). Report the
two note names/numbers. Expect `B-1` / `11` and `E6` / `88` on a MK2. Anything else means the
layout assumption is wrong.

---

## 3. Traktor 3.5 adaptation

### 3.1 Getting FX3 / FX4 at all

`FX Unit 3` / `FX Unit 4` only exist when **Preferences → Effects → FX Unit Routing → 4 FX Units**
is enabled `(manual, Traktor Pro 3 manual p.181)`. With 4 units:

- **FX1 and FX3 share the Global Section panel; FX2 and FX4 share the other panel** `(manual)`.
- Every mixer channel gets **four** FX On buttons instead of two `(manual)`.

Commands already in `scripts/traktor_commands.json` `(repo)`:

| id | name | role |
|---|---|---|
| 321 / 322 | `FX Unit 1 On` / `FX Unit 2 On` | per-deck routing (assign) |
| **338 / 339** | **`FX Unit 3 On` / `FX Unit 4 On`** | per-deck routing — our new ones |
| 362–364 | `Effect 1/2/3 Selector` | Group slot 1/2/3 |
| 365 | `Dry/Wet Adjust (FX Unit)` | |
| 366–368 | `Knob 1/2/3` | effect parameters |
| 369 | `Unit On (FX Unit)` | Single-mode on/off |
| 370–372 | `Button 1/2/3` | Group-slot on/off |
| 2301 | `FX Unit Mode Selector` | Single/Group |
| **326** | **`FX Store Preset`** | the Traktor 2.5+ workaround |

`Target` values for FX rows: **`0`=FX Unit 1, `1`=FX Unit 2, `2`=FX Unit 3, `3`=FX Unit 4** `(cmdr MappingTargetDeck; stock FX2 rows = 1)`. The repo's `tsi_dump.py` labels `4`–`7` as FX Units; that is wrong (tooling gap). FX3 = 2 and FX4 = 3 are source-backed, not rig-tested.

**Trade-off to confirm:** switching to 4 FX Units changes the Global Section (the panel toggles
between 1/3 and 2/4). The DDJ-T1's `FX1`/`FX2` controls are addressed by name, so they should keep
working, but the on-screen workflow changes. One rig check needed.

### 3.2 Effect indices — do not reuse Traktor 2 values

Traktor 3 uses a **positional 44-entry table, one table for both modes** `(repo, rig-confirmed)`.
Mapping the template's Traktor 2 effects onto it `(repo)`:

| Template (Traktor 2 name) | Traktor 3 index |
|---|---|
| Beatmasher (Beatmasher 2) | **7** |
| Flt92 LFO (Filter:92 LFO) | **12** |
| Tape Delay | **29** |
| Gater | **6** |
| Flanger | **3** |
| Mulholland Drive | **24** |
| Reverb | **2** |
| Delay | **1** |
| "The Slicer" | **26** (BeatSlicer) — confirm from the .tsi |
| "Reverse Stretch" | **25** (Transpose Stretch) — confirm from the .tsi |

Max index is **43**; higher values are silently clamped `(repo)`.

### 3.3 The reason a straight port will fail (already understood in this repo)

Since Traktor **2.5**, the effect preset snapshot is applied **after** all commands of a button
press, so any press that changes the effect or the unit mode has its own settings wiped at the end
of the same press. Pre-2.5 the order was reversed, which is why 2011–2014 recipes worked and then
stopped `(repo §Addendum 3)`.

The 2014 template predates this and has **no `FX Store Preset`** and was built with
`Restore parameters when switching FX` behaviour in play. Porting it verbatim will reproduce the
exact symptom this project already fought.

**Both workarounds, both required** `(repo)`:

1. Preferences → Effects → **uncheck `Restore parameters when switching FX`**.
2. Append **`FX Store Preset` (326) as the LAST command** of every preset press.

### 3.4 The recipe (per the article + repo ordering rules)

A one-press "exact sound" button needs **5–7 rows, top-down** `(djtt, repo)`:

```
FX Unit Mode Selector   Direct → Single or Group
Effect 1/2/3 Selector   Direct → effect      (Group: slot 1/2/3)
Dry/Wet Adjust          Direct → value
Knob 1/2/3              Direct → values
Unit On (FX Unit)       Single-mode on        |  Button 1/2/3  Group-slot on
FX Store Preset         LAST
```

Repo ordering rules that override the article `(repo, rig-proven)`:

- Rows on one control fire **top-down**; the last mode command wins.
- `Effect N Selector` writes **Group slot N only** — it does nothing to the Single effect.
- `mode GROUP → effect N → mode SINGLE` works from either starting state; the reverse order does not.
- `Button 1/2/3` rows are **inert in Single**; use `Unit On (FX Unit)` there.
- **Never use `Auto Repeat`** (latches on this device).

### 3.5 Playing one effect musically (simultaneous holds)

The article's trick for the 4-pads-one-effect rows `(djtt)`: one modifier is **incremented on
press and decremented on release** (the release row uses `Invert`), so the modifier counts how many
of the pads are held (0–4). The effect-on rows then carry two conditions, `M = 0` and `M = 1`, so
the effect turns off only when the **last** pad is released. Modifiers are integers **0–7** `(djtt)`.
Worth copying if we keep a "4 rates of one effect" row.

---

## 4. Building the `.tsi`: a Generic MIDI device

The Launchpad is a **Generic MIDI** device (`DeviceType 4`), not the built-in `Pioneer.DDJ-T1`.
`scripts/tsi_write.py` today only edits rows inside an existing device, so a small builder is
needed. Format facts verified by parsing a real Generic MIDI device `(repo)`:

- Source template: Pioneer's factory `PIONEER_DDJ-T1_V103.tsi` from the cmdr test suite
  (`github.com/cmdr-editor/cmdr`, `tests/traktor-ready/`). It contains **two** devices:
  `Pioneer.DDJ-T1` (native, 229 DCDT) and `Generic MIDI` (ports `DDJ-T1 (DDJ-T1)`, **4113 DCDT**
  definitions, 48 rows). Fetched to a scratch dir for analysis; **not** committed.
- **DCDT** payload = wide-string name + `uint32 MidiControlType` + `float Min` + `float Max` +
  `int32 EncoderMode` + `int32 ControlId`.
  Generic-MIDI entries look like:
  `{MidiNote: "Ch01.Note.C4", MidiControlType: 7, Min: 0.0, Max: 127.0, EncoderMode: 1, ControlId: -1}`
  (`7` = GenericIn).
- **DCBM** = `uint32 BindingId` + wide-string control name; the name **must match a DCDT entry**.
- **CMAI** = `uint32 BindingId` + `uint32 MappingType` + `int32 TraktorControlId` + `CMAD` frame.
- Generic-MIDI CMAD sample: `DeviceType 4`, `ControllerType 0` (Button), `InteractionMode 2` (Hold)
  or `1` (Toggle), `Target` = deck, `SetValueTo` float-encoded enum, LED fields
  `LedMinMidi`/`LedMaxMidi` driving the pad colour.

Note: **note names must be Traktor's** (`Ch01.Note.B-1`, `Ch01.Note.E6`, …) per §2.2 — Traktor's
octave convention differs from Novation's.

Two ways to get the device:

1. **Script it** — write `scripts/tsi_build_generic.py` that synthesises DCDT/DCBM/CMAI from the
   verified layout. Cleanest, diffable, reusable for the parked LED work.
2. **Let Traktor make it** — the user adds a blank *Generic MIDI* device, sets In/Out port to the
   Launchpad, `Learn`s each pad once, exports. Slower, but guaranteed to produce valid DCDT rows.

Recommendation: **1**, with 2 as the fallback if Traktor rejects a synthesised file.

---

## 5. Proposed architecture (DECIDED 2026-12-31: option B, FX3 Single + FX4 Group; 4×4 PoC)

**Hard constraint:** the 2014 template needs 4 FX units (1 Single + 3 Group). We have only **FX3
and FX4**. A 1:1 port is therefore impossible; we choose a smaller structure.

| Option | FX3 | FX4 | Simultaneous slots | Notes |
|---|---|---|---|---|
| **A (recommended)** | Group | Group | **6** | most simultaneous effects; matches the template's Group-heavy structure |
| B | Single | Group | 4 | one "showpiece" single + a 3-slot group |
| C | Single | Single | 2 | too few for 16 pads |

**Decided and built (2026-12-31):** the user chose **Option B** (FX3 = Single, FX4 = Group; 4 slots). Built as `mappings/current/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi` (see HANDOFF §12). The text below is the original proposal, kept for the record; where it says Option A it is superseded.

**Original recommended first build (proof of concept, smallest coherent group):**

- Enable **4 FX Units**; leave FX1/FX2 rows completely untouched.
- **FX3 = Group, FX4 = Group** (Option A).
- Use the **bottom-left 4×4 block** of the Session grid — notes
  `11–14 / 21–24 / 31–34 / 41–44` — as a 16-pad instant-grat block, mirroring the template's
  button numbering (1 = bottom-left … 16 = top-right).
- 6 of the pads trigger the 6 group slots (hold-to-fire); the remaining 10 carry deck routing
  (A / C / B / D) and rate/parameter variants.
- Every preset press ends with **`FX Store Preset`**; `Restore parameters when switching FX`
  unchecked.
- LEDs: one `Out` row per pad, `MIDI Range` = a 128-palette velocity (MK2), solid = loaded,
  off = idle. Exact colours come from `JWLPF_TL.tsi`.

**Then expand** to the whole 8×8 (or a 4-column × N-row deck matrix) once the mechanism is
rig-confirmed.

---

## 6. Decisions (resolved 2026-12-31)

1. **4 FX Units** — confirm the switch is acceptable given the Global Section change.
2. **FX3 / FX4 mode** — RESOLVED: B (FX3 Single, FX4 Group).
3. **Scope of the first build** — RESOLVED: 4×4 proof of concept first.
4. **Effect picks** — placeholders are ours to choose; the user retunes.

## 7. Next actions

**User (Mac):**

1. Read the exact model name on the Launchpad's back label; run the 2-pad `Learn` test (§2.3).
2. Upload `JWLPF_TL.tsi` to the repo.
3. Confirm §6 decisions 1–3.

**Agent (sandbox):**

4. On upload: `scripts/tsi_inspect.py` + `tsi_dump.py` on `JWLPF_TL.tsi`; extract the pad notes,
   LED velocities and the exact effect/parameter values; diff against §2.2.
5. DONE: `scripts/tsi_build_generic.py` synthesises the Generic MIDI device (§6 settled).
6. DONE: first experimental `.tsi` = `mappings/current/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi`, re-parsed (40 rows, one Generic MIDI device). Still needs the rig tests in HANDOFF §12.
