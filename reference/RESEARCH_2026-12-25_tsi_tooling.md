# Research: TSI tooling for the DDJ-T1 (2026-12-25)

Goal: understand why the DDJ-T1 only resolves to "genericDevice" in Super Xtreme
Mapper (SXM), how SXM profiles are made, what CMDR does, and what we can build
ourselves. Sources are marked: (repo) = cloned source, (manual) = DDJ-T1 manual
PDF in `reference/`, (forum) = DJ TechTools / Pioneer forums, (verified) = parsed
from the actual `.tsi` files in this repo.

## 1. The underlying issue: the DDJ-T1 has two layers

The DDJ-T1 presents **two separate control layers** to Traktor, simultaneously
(verified + forum):

| Layer | Traktor device | Ports | How mappings reference controls |
|---|---|---|---|
| **Native (HID)** | `Pioneer.DDJ-T1` | `HID:10e517` | Proprietary control **names** (`Deck.A.Loop Active`, `FX1.Dry/Wet`, `Shift`) + ControlIds |
| **MIDI** | `Generic MIDI` | `DDJ-T1 (DDJ-T1)` | Raw MIDI (`Ch01.CC.000`, `Ch09.Note.C4`) |

- The native layer is Traktor's **built-in device definition**. Traktor talks to
  the hardware over HID with a proprietary protocol. The `.tsi` stores mappings
  against 137 named controls (full list extracted in §5). Controls Traktor does
  not expose show **"Not Assignable"** in Learn — PLAY/PAUSE, CUE, IN, OUT,
  MOVE/HOT CUE selector, DECK A/B/C/D, FUNCTION, etc. (SYSTEM_INSTRUCTIONS.md).
  This is the "second layer beyond the normal MIDI configuration" stevee
  described: the official Pioneer TSI's native device has a layer that is not
  accessible for remapping (forum).
- The MIDI layer is standard MIDI, **fully documented in the DDJ-T1 manual**
  ("List of MIDI Messages", pp. 27–29): Deck A–D on channels 0–3, Effect 1/2 on
  4/5, Browser/Mixer on 6, with a **SHIFT layer** (e.g. PLAY = note 11 normally,
  note 71 with SHIFT). LED feedback (computer→unit) is documented too.
- Pioneer's own factory TSI (`PIONEER_DDJ-T1_V103.tsi`, also in CMDR's test
  suite) contains **both devices**: the native `Pioneer.DDJ-T1` (HID, 353 rows)
  and a `Generic MIDI` device (MIDI port, 48 rows, 4113 DCDT definitions = a full
  MIDI note/CC table). "The HID and MIDI mappings are loaded" (Pioneer import
  guide, forum).

**Our mapping lives on the native layer** (verified): `mappings/current/…V07.tsi`
has one device, `Pioneer.DDJ-T1`, ports `HID:10e517`, 400 rows, all referencing
control names. There is no MIDI device in it.

## 2. Why SXM shows "genericDevice"

SXM (Swift, macOS, MIT, v1.3.1) (repo):

- Controller profiles are **JSON files** in
  `XtremeMapping/Resources/ControllerProfiles/` — 47 bundled, **none for DDJ-T1**
  (Pioneer entries are FLX4, FLX10, REV5, REV7, DJM-A9, DJM-S11, XDJ-RX3).
- A profile maps **physical controls → MIDI addresses** (note/CC + channel),
  backed by manufacturer evidence: source URL, SHA-256 of the archived manual,
  per-fact page/section locators, modes, unit maps, limitations. Example:
  `pioneer-dj-ddj-flx4-1.0.0.json` (694 controls, 404 evidence entries).
- SXM's TSI parser **preserves proprietary control names opaquely**
  (`TSIInterpreter.swift`: "Other native/proprietary names are preserved
  opaquely instead"). It opens the file and keeps the rows, but cannot resolve
  `Deck.A.Loop Active` to a MIDI address or a physical control — so the device
  falls back to generic, with no profile to name controls.
- **Even a DDJ-T1 profile would only cover the MIDI layer.** Profiles describe
  MIDI bindings; the native device's rows have no MIDI addresses to match
  against. The profile would let SXM name controls for a *Generic MIDI* device,
  not for the built-in `Pioneer.DDJ-T1`.

## 3. CMDR (cmdr-editor/cmdr)

C# WPF app + `cmdr.TsiLib` (GPLv3), last release 0.10.7 (2020) (repo):

- `Device.isGenericMidiDevice()` explicitly lists `Pioneer.DDJ-T1` and
  `Pioneer.DJM-T1` as **proprietary** (not generic). Commit `7b6d542`
  "added DDJ-T1 support" (Apr 2020) = adding the name to that list + crash fixes;
  `1229695` added S3/D2/DJM-T1 the same way. The MIDI definitions themselves come
  from the TSI's DCDT frames (MIDI name + ControlId + type).
- CMDR can read/write DDJ-T1 TSIs, but it is **Windows-only** (WPF/.NET
  Framework) and unmaintained since 2020. Not usable natively on the user's Mac.
- Its value to us: `cmdr.TsiLib` is the **reference implementation** of the TSI
  binary format, and `KnownCommands.cs` is the command ID → name table (497
  commands) used by our dumper.

## 4. The TSI format (now fully documented)

SXM's `XtremeMapping/docs/TSI-File-Format.md` (based on CMDR) documents the whole
format (repo): XML wrapper → base64 → big-endian frame tree
(DIOM → DEVS → DEVI → DDAT → DDDC/DDCB → DCDT/CMAS/DCBM → CMAI → CMAD).
CMAD is 30 fields: DeviceType, ControllerType, InteractionMode, Target,
AutoRepeat, Invert, SoftTakeover, sensitivities, ValueUI, SetValueTo, Comment,
2× conditions (M1–M8 = IDs 2548–2555), LED ranges, Resolution, UseFactoryMap.
Enum commands store small ints in the SetValueTo float's bit pattern.

## 5. What we built first: parser + dumper (2026-12-25)

`scripts/tsi_inspect.py` (parser), `scripts/tsi_dump.py` (dumper),
`scripts/traktor_commands.json` (497 command names from CMDR). These started out read-only because
the project contract still forbade scripted `.tsi` writing; that contract was lifted by the user
later the same day, and the tooling was extended into a writer — see **§5b**. Full dumps:
`reference/dumps/current_V07_dump.md` (400 rows), `reference/dumps/stock_dump.md` (353 rows).

Verified from the dumps (matches HANDOFF.md exactly):

- `Deck.A.HotCue 1/5` (×4 decks): Delete Hotcue (M1=1, M_del=1) → Mode Selector
  (value 2 = Loop) → Size Selector (value 8 = 4) → Move (0xffffffff = Back) →
  Beatjump (Hold, M_del=1) → Mixer FX Selector (M1=1, value 1).
- `FX1.Select 1`: PS1 Group (Beatmasher 2=7, Reverb=2, Delay T3=8) + Dry/Wet
  Inc/Dec under M7. `FX1.Select 2/3`: PS2 (Gater=6) / PS3 (Iceverb=20) with the
  known bug — extra Effect 2/3 Selector rows carrying the same value.
- 137 native controls total; the complete mappable tree matches
  SYSTEM_INSTRUCTIONS.md.

## 5b. The writer: scriptable editing (added 2026-12-26)

Section 5 describes the read-only parser. It was later extended into a full **writer**
(`scripts/tsi_write.py`), which is what makes this repository's mapping work possible without
clicking through Controller Manager one row at a time.

What made it feasible: the TSI is XML with base64 blobs, and the blobs are simple
big-endian, count-prefixed frames (`DCDT` control definitions, `CMAD` mapping settings,
`DCBM` MIDI bindings). Once the frame layout was known, editing became ordinary data
manipulation — change a float-encoded enum, retarget a binding, clone a row.

The writer supports: remove a binding, unbind a binding (leaves the row as `n.a.` = Traktor's
`Reset`), set a modifier condition, set an enum/`SetValueTo` value from its raw bits, set a
comment, and clone a row (new binding ID + new `CMAI` id at offset 8 + rewritten `CMAD` +
appended `DCBM` entry). Every write is verified by re-parsing: frame tiling, row count, bound
count, binding uniqueness, and the file order of the rows that matter.

Why this is the real unlock: a mapping change is now a **diffable commit** with a commit message
that explains intent, instead of 400 rows of `Add In…` in a 900 px dialog. Twenty mapping versions
were produced this way in one session. Practical consequences:

* `DCDT.ControlId` and `DCBM.BindingId` are independent namespaces, which is what makes cloning safe.
* Enum values are **float bit patterns**, so `Group = 0` and `Single = 1` are `0x00000000` and
  the denormal `1.4e-45` — writing an integer here silently produces nonsense.
* Generated files always get a new filename and stay experimental until imported and rig-tested.

## 6. Options considered (written 2026-12-25 — verdict column revised 2026-12-26)

| Option | What | Risk / cost | Verdict |
|---|---|---|---|
| **A. Extend the dumper** | Bulk read-only dumps, stock↔current diffs, verify HANDOFF claims, plan edits from text | None (read-only) | **Done — keep using** |
| **B. SXM DDJ-T1 profile** | JSON profile from the manual's MIDI table; PR to SXM | Only covers the **MIDI layer**; native device still uneditable there | Best "supportive role" contribution; does not fix the native device |
| **C. Programmatic TSI writing** | Generate/modify `.tsi` from scripts (format is fully known) | Needs live testing of every generated file; contract now permits it (see below) | **CHOSEN — this is the project's main workflow** |
| **D. CMDR** | Use the Windows editor | Windows-only, unmaintained, Traktor 3.5 compat unknown | Not practical on macOS |
| **E. MIDI-layer migration** | Rebuild the mapping on a Generic MIDI device using the manual's table | Loses native-device behavior (locked controls, HID LED feedback); full rebuild | Last resort |

**Recommendation (revised 2026-12-26):** **C is now the primary workflow.** The user lifted the
old "do not generate or modify a mapping by editing .tsi data" rule, so scripted edits are allowed
— generated files just have to use new filenames and stay experimental until they are imported and
rig-tested. A stays in daily use for verification (every write is re-parsed and dumped). B remains
a genuine contribution path but is not needed for our own work. This section is kept because the
reasoning behind the ❌ on D and E is still valid.

## Addendum 2026-12-25 (later session): FX mode vs. effect selection

Source: `cmdr` `cmdr.TsiLib/Enums/Effect.cs` → extracted to `scripts/traktor_effects.json` (44 named values).

Evidence from the stock/factory DDJ-T1 mapping (`mappings/stock/ddj-t1_mapping_backup.tsi`):

* The stock mapping has **no** FX Unit Mode Selector command on the FX Select buttons.
  Mode is only driven by the dedicated `FX1.Mode` / `FX2.Mode` buttons (bindings 443–446).
* Those two rows form a toggle using the mode itself as condition:
  * `setValueTo = 1` (Single) with `Cond1: 2301 target 0 = 0`
  * `setValueTo = 0` (Group) with `Cond1: 2301 target 0 = 1`
  * Only the reading "condition value 0 = Group, 1 = Single" is self-consistent, so a
    mode condition `2301:0=0` means "unit currently in Group".
* Stock select buttons use `Effect 1/2/3 Selector` in **Increment/Decrement** mode
  (interaction 5/6), never Direct-with-value.

Observed on the rig (custom mapping):

* V09 (mode set on every preset press): PS2↔PS3 needs the PS1 detour.
* V10 (mode row gated by `Cond2: 2301:0=0`, i.e. only fire when in Group): worse —
  PS2↔PS3 still two presses **and** PS1 regressed. Byte audit: V10 differed from V09
  by exactly 2 bytes (`Cond2Id` 0 → 2301 on bindings 903/911); no structural damage.

Working hypothesis: Traktor applies the FX unit mode change **deferred**, so a Direct
effect-select issued in the same button press is evaluated against the old panel state
and discarded. A second press then succeeds because the mode is already settled. If true,
**any preset that crosses modes costs two presses**, and no row ordering or condition can
fix it — the fix is to stop crossing modes.

Implication for the preset design: put all three presets in the same FX unit mode
(Group), so preset switching is pure slot selection with no mode transition.

Also worth noting: the preset effect indices in use (PS1 = 7/2/8, PS2 = 6, PS3 = 20) map to
Filter LFO / Flanger Pulse / Filter Pulse (Group slots), Phaser Flux, and an index outside
cmdr's enum (gap 20–23). The "Gater"/"Iceverb" labels in older HANDOFF notes are therefore
unverified; Gater = 17, Iceverb = 18.

## Addendum 2 (2026-12-26): the effect index space is MODE-SPECIFIC

Ground truth from Traktor's own Controller Manager, reading our probe rows back
(`reference/Screenshot 2026-12-26 at 22.31.26.pdf`):

| `SetValueTo` we wrote | Traktor displays | cmdr `Effect` enum says |
|---|---|---|
| 0 | `no Effect` | No Effect (0) — matches |
| 13 | **`Filter:92 Pulse`** | Delay (13) — **MISMATCH** |

So `scripts/traktor_effects.json` (extracted from cmdr `Enums/Effect.cs`) is **not** a
universal index table. The evidence fits one model:

* Traktor keeps a **different effect list per FX-unit mode** (Group vs Single).
* The Value dropdown is populated according to the **current mode of the target unit**,
  which is why FX Unit 1 (in Single) offered a list where 13 = `Filter:92 Pulse`.
* cmdr's enum matches the **Group** list, which is consistent with the right-hand unit's
  preset slots appearing correct (they are Group rows).
* The left-hand presets used Group indices (29/16/17/13-family) while their unit was in
  **Single**, so the values were out of range for that list and Traktor coerced them —
  which is exactly why every left preset produced the *same* effect (Tape Delay) and repeated
  presses changed nothing.

**Consequence for the writer:** effect values must be picked from the list of the mode the
target unit is in, and `traktor_effects.json` must carry a `mode` dimension (Group verified
against cmdr; Single still to be transcribed from Traktor's dropdown).

**Open item:** transcribe the Single-mode list from the Value dropdown of a `Direct` row whose
target unit is in Single mode; then map the three left presets onto real Single indices.

## Addendum 3 (2026-12-26): why FX mapping commands keep getting "ignored"

Sources:

* Flashflooder, *Instant Gratification style effects* — the canonical one-button FX stack.
* DJ TechTools, *4 Practical Traktor MIDI FX Mappings* — step-by-step recipe with mode + effect.
* NI *How to map instant effects in TRAKTOR* — the 7-command stack.
* DJ TechTools forum thread *One button: select AND enable effect* (2012) — our exact symptom.
* `pumpupthedj` write-up on Traktor 2.5's FX unit — explains the mechanism.
* Traktor Pro manual, Preferences → Effects — option wording.

### The mechanism

1. **Traktor stores a preset (snapshot) per effect**, holding Dry/Wet, on/off, parameters, and
   button states. "Restore parameters when switching FX" (Preferences → Effects) controls part of
   this behaviour.
2. Since Traktor 2.5 the preset is applied **after** all commands of one button press:
   `change effect/mode -> your commands -> preset applied`. So a mapping that changes the effect
   or the FX unit mode has its own settings **overwritten at the end of the same press**.
   Pre-2.5 the order was `change -> preset -> command`, which is why old recipes worked.
3. Switching mode Group -> Single restores the unit's saved state, so an effect selected in the
   same press can be discarded. The 2012 forum thread hit exactly this:
   *"traktor just ignores everything after the mode=single if the effects unit was in group mode
   previously"*.

### The documented workarounds

* **Uncheck `Restore parameters when switching FX`** (Preferences → Effects). Helps, but in 2.5+
  buttons are still reset on mode change.
* **Append `FX Store Preset` (command 326) as the LAST command on the button.** Then the order
  becomes `change -> your commands -> store -> apply`, and the applied preset is the state you
  just created. This is the trick that makes one-press preset buttons survive the snapshot
  restore.
* **A real "one button = exact sound" preset needs 5-7 commands**, per all three tutorials:
  `FX Unit Mode Selector` (Direct → Single/Group), `Effect 1/2/3 Selector` (Direct → effect),
  `Dry/Wet Adjust` + `Knob 1/2/3` (Direct → values), `Unit On` (in Single) or `Button 1/2/3`
  (in Group) to activate, and `FX Store Preset` last.
* In **Single** mode the effect is activated with `Unit On (FX Unit)`; in **Group** mode with
  `Button 1/2/3` (each slot has its own on/off). This is the "different philosophy" the user
  described, and it is why `Button 1/2/3` rows do nothing useful in Single mode.

### What this explains about our own dead ends

* Effect selection appearing to "only work in Group" — the selection did apply, then the mode
  switch applied the stored preset and reverted the unit.
* "Works once, then never again" — after the first press the unit already sits in the target
  mode, so no mode change (and no preset restore) happens, and a bare effect row is not enough
  to make the unit re-apply it.
* Two mode commands in one press behaving randomly — each mode change triggers a preset
  application.
