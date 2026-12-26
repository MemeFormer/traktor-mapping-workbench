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

## 5. What we built: read-only parser + dumper

`scripts/tsi_inspect.py` (parser), `scripts/tsi_dump.py` (dumper),
`scripts/traktor_commands.json` (497 command names from CMDR). Read-only, per
AGENTS.md. Full dumps: `reference/dumps/current_V07_dump.md` (400 rows),
`reference/dumps/stock_dump.md` (353 rows).

Verified from the dumps (matches HANDOFF.md exactly):

- `Deck.A.HotCue 1/5` (×4 decks): Delete Hotcue (M1=1, M_del=1) → Mode Selector
  (value 2 = Loop) → Size Selector (value 8 = 4) → Move (0xffffffff = Back) →
  Beatjump (Hold, M_del=1) → Mixer FX Selector (M1=1, value 1).
- `FX1.Select 1`: PS1 Group (Beatmasher 2=7, Reverb=2, Delay T3=8) + Dry/Wet
  Inc/Dec under M7. `FX1.Select 2/3`: PS2 (Gater=6) / PS3 (Iceverb=20) with the
  known bug — extra Effect 2/3 Selector rows carrying the same value.
- 137 native controls total; the complete mappable tree matches
  SYSTEM_INSTRUCTIONS.md.

## 6. Options going forward

| Option | What | Risk / cost | Verdict |
|---|---|---|---|
| **A. Extend the dumper** | Bulk read-only dumps, stock↔current diffs, verify HANDOFF claims, plan edits from text | None (read-only) | **Done — keep using** |
| **B. SXM DDJ-T1 profile** | JSON profile from the manual's MIDI table; PR to SXM | Only covers the **MIDI layer**; native device still uneditable there | Best "supportive role" contribution; does not fix the native device |
| **C. Programmatic TSI writing** | Generate/modify `.tsi` from scripts (format is fully known) | **Violates AGENTS.md** ("do not generate or modify a mapping by editing .tsi data"); needs explicit contract override + live testing | Powerful but out of contract |
| **D. CMDR** | Use the Windows editor | Windows-only, unmaintained, Traktor 3.5 compat unknown | Not practical on macOS |
| **E. MIDI-layer migration** | Rebuild the mapping on a Generic MIDI device using the manual's table | Loses native-device behavior (locked controls, HID LED feedback); full rebuild | Last resort |

**Recommendation:** A is in place. B is the genuine contribution path (the manual
gives us everything a profile needs). C is technically feasible — the format is
fully reverse-engineered — but it breaks the project's operating contract and
must not be done without an explicit decision to change that contract.
