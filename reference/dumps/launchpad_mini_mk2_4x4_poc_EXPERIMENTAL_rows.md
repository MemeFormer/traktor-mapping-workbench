# Launchpad Mini MK2 4x4 PoC: row dump (EXPERIMENTAL, generated, untested on rig)

> **SUPERSEDED, DO NOT TEST (2026-12-31, second pass).** These rows use the full-size MK2 grid
> (notes 11-88), which is wrong for the bi-colour Launchpad Mini MK2 (legacy X-Y: Key = 16*Row + Column).
> Pad 11 also breaks the verified Single order (it needs `mode GROUP` -> effect -> `mode SINGLE`), and effect
> pads should be `Hold`, not `Toggle`. Kept only as a record.

Generated from `mappings/current/launchpad_mini_mk2_4x4_poc_EXPERIMENTAL.tsi` by re-parsing it. Source of truth for the rows: `scripts/tsi_build_generic.py` (`ROWS`).

Target column: `Deck X` for Mixer routing rows; `FX Unit N` for FX rows (cmdr MappingTargetDeck: FX1=0, FX2=1, FX3=2, FX4=3). Value column: floats shown as decimals, enums as raw integers.

| # | Pad (note) | Traktor name | Command | Mode | Target | Value | Comment |
|---|---|---|---|---|---|---|---|
| 1 | B-1 | Ch01.Note.B-1 | FX Unit Mode Selector | Direct | FX Unit 3 | 1 | pad11 FX3 SINGLE mode |
| 2 | B-1 | Ch01.Note.B-1 | Effect 1 Selector | Direct | FX Unit 3 | 7 | pad11 FX3 SINGLE effect index 7 |
| 3 | B-1 | Ch01.Note.B-1 | Dry/Wet Adjust (FX Unit) | Direct | FX Unit 3 | 0.5 | pad11 FX3 SINGLE dry/wet 0.5 |
| 4 | B-1 | Ch01.Note.B-1 | Knob 1 | Direct | FX Unit 3 | 0.5 | pad11 FX3 SINGLE knob1 0.5 |
| 5 | B-1 | Ch01.Note.B-1 | Knob 2 | Direct | FX Unit 3 | 0.5 | pad11 FX3 SINGLE knob2 0.5 |
| 6 | B-1 | Ch01.Note.B-1 | Knob 3 | Direct | FX Unit 3 | 0.5 | pad11 FX3 SINGLE knob3 0.5 |
| 7 | B-1 | Ch01.Note.B-1 | Unit On (FX Unit) | Toggle | FX Unit 3 | 0 | pad11 FX3 SINGLE unit on |
| 8 | B-1 | Ch01.Note.B-1 | FX Store Preset | Trigger | FX Unit 3 | 0 | pad11 FX3 SINGLE FX STORE PRESET (last) |
| 9 | C0 | Ch01.Note.C0 | FX Unit Mode Selector | Direct | FX Unit 4 | 0 | pad12 FX4 GROUP slot1 mode |
| 10 | C0 | Ch01.Note.C0 | Effect 1 Selector | Direct | FX Unit 4 | 6 | pad12 FX4 GROUP slot1 effect index 6 |
| 11 | C0 | Ch01.Note.C0 | Dry/Wet Adjust (FX Unit) | Direct | FX Unit 4 | 0.5 | pad12 FX4 GROUP slot1 dry/wet 0.5 |
| 12 | C0 | Ch01.Note.C0 | Knob 1 | Direct | FX Unit 4 | 0.5 | pad12 FX4 GROUP slot1 knob1 0.5 |
| 13 | C0 | Ch01.Note.C0 | Knob 2 | Direct | FX Unit 4 | 0.5 | pad12 FX4 GROUP slot1 knob2 0.5 |
| 14 | C0 | Ch01.Note.C0 | Knob 3 | Direct | FX Unit 4 | 0.5 | pad12 FX4 GROUP slot1 knob3 0.5 |
| 15 | C0 | Ch01.Note.C0 | Button 1 | Toggle | FX Unit 4 | 0 | pad12 FX4 GROUP slot1 group slot on |
| 16 | C0 | Ch01.Note.C0 | FX Store Preset | Trigger | FX Unit 4 | 0 | pad12 FX4 GROUP slot1 FX STORE PRESET (last) |
| 17 | C#0 | Ch01.Note.C#0 | FX Unit Mode Selector | Direct | FX Unit 4 | 0 | pad13 FX4 GROUP slot2 mode |
| 18 | C#0 | Ch01.Note.C#0 | Effect 2 Selector | Direct | FX Unit 4 | 29 | pad13 FX4 GROUP slot2 effect index 29 |
| 19 | C#0 | Ch01.Note.C#0 | Dry/Wet Adjust (FX Unit) | Direct | FX Unit 4 | 0.5 | pad13 FX4 GROUP slot2 dry/wet 0.5 |
| 20 | C#0 | Ch01.Note.C#0 | Knob 1 | Direct | FX Unit 4 | 0.5 | pad13 FX4 GROUP slot2 knob1 0.5 |
| 21 | C#0 | Ch01.Note.C#0 | Knob 2 | Direct | FX Unit 4 | 0.5 | pad13 FX4 GROUP slot2 knob2 0.5 |
| 22 | C#0 | Ch01.Note.C#0 | Knob 3 | Direct | FX Unit 4 | 0.5 | pad13 FX4 GROUP slot2 knob3 0.5 |
| 23 | C#0 | Ch01.Note.C#0 | Button 2 | Toggle | FX Unit 4 | 0 | pad13 FX4 GROUP slot2 group slot on |
| 24 | C#0 | Ch01.Note.C#0 | FX Store Preset | Trigger | FX Unit 4 | 0 | pad13 FX4 GROUP slot2 FX STORE PRESET (last) |
| 25 | D0 | Ch01.Note.D0 | FX Unit Mode Selector | Direct | FX Unit 4 | 0 | pad14 FX4 GROUP mode |
| 26 | D0 | Ch01.Note.D0 | Effect 3 Selector | Direct | FX Unit 4 | 12 | pad14 FX4 GROUP slot3 effect |
| 27 | D0 | Ch01.Note.D0 | Dry/Wet Adjust (FX Unit) | Direct | FX Unit 4 | 0.5 | pad14 FX4 dry/wet |
| 28 | D0 | Ch01.Note.D0 | Knob 1 | Direct | FX Unit 4 | 0.5 | pad14 FX4 knob1 |
| 29 | D0 | Ch01.Note.D0 | Knob 2 | Direct | FX Unit 4 | 0.5 | pad14 FX4 knob2 |
| 30 | D0 | Ch01.Note.D0 | Knob 3 | Direct | FX Unit 4 | 0.5 | pad14 FX4 knob3 |
| 31 | D0 | Ch01.Note.D0 | Button 3 | Toggle | FX Unit 4 | 0 | pad14 FX4 group slot3 on |
| 32 | D0 | Ch01.Note.D0 | FX Store Preset | Trigger | FX Unit 4 | 0 | pad14 FX4 FX STORE PRESET (last) |
| 33 | A0 | Ch01.Note.A0 | FX Unit 3 On | Toggle | Deck A | 0 | FX3 routing to deck A |
| 34 | A#0 | Ch01.Note.A#0 | FX Unit 3 On | Toggle | Deck C | 0 | FX3 routing to deck C |
| 35 | B0 | Ch01.Note.B0 | FX Unit 3 On | Toggle | Deck B | 0 | FX3 routing to deck B |
| 36 | C1 | Ch01.Note.C1 | FX Unit 3 On | Toggle | Deck D | 0 | FX3 routing to deck D |
| 37 | G1 | Ch01.Note.G1 | FX Unit 4 On | Toggle | Deck A | 0 | FX4 routing to deck A |
| 38 | G#1 | Ch01.Note.G#1 | FX Unit 4 On | Toggle | Deck C | 0 | FX4 routing to deck C |
| 39 | A1 | Ch01.Note.A1 | FX Unit 4 On | Toggle | Deck B | 0 | FX4 routing to deck B |
| 40 | A#1 | Ch01.Note.A#1 | FX Unit 4 On | Toggle | Deck D | 0 | FX4 routing to deck D |
