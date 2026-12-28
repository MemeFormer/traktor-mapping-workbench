# Native coverage audit — ddj_t1_custom_loopIN-OUT_backANDfor_Beatjump_ABCD-4DeckFXwith_shift_V22_storePreset_EXPERIMENTAL.tsi

> Regenerated 2026-12-26 from V22 (the current candidate). The counts below — 137 controls,
> 137 with In rows, 44 with Out rows, 93 without — were identical when first measured on V12,
> so the finding holds regardless of which FX version is loaded.

Device: `Pioneer.DDJ-T1` (1.2.8 Dev, rev 116), 421 rows, 137 control definitions

## Summary

* controls defined by the device: **137**
* controls with at least one **In** row: **137**
* controls with at least one **Out/LED** row: **44**
* controls with **no rows of any kind**: **0**

Interpretation: an In-less control that still does something, or an Out-less control whose LED still lights, proves that Traktor's native device handling — not the TSI — is driving it.

## Controls with no In rows (candidates for hidden behaviour)

_None._

## Controls with In rows but no Out/LED rows

93 of 137 controls. If any of these LEDs lights up on the hardware, that LED is native-driven.

| Control | In rows |
|---|---|
| `Deck.A.Auto Loop` | 1 |
| `Deck.B.Auto Loop` | 1 |
| `Deck.C.Auto Loop` | 1 |
| `Deck.D.Auto Loop` | 1 |
| `Deck.A.HotCue 1/5` | 6 |
| `Deck.B.HotCue 1/5` | 6 |
| `Deck.C.HotCue 1/5` | 6 |
| `Deck.D.HotCue 1/5` | 6 |
| `Deck.A.HotCue 2/6` | 6 |
| `Deck.B.HotCue 2/6` | 6 |
| `Deck.C.HotCue 2/6` | 6 |
| `Deck.D.HotCue 2/6` | 6 |
| `Deck.A.HotCue 3/7` | 6 |
| `Deck.B.HotCue 3/7` | 6 |
| `Deck.C.HotCue 3/7` | 6 |
| `Deck.D.HotCue 3/7` | 6 |
| `Deck.A.HotCue 4/8` | 6 |
| `Deck.B.HotCue 4/8` | 6 |
| `Deck.C.HotCue 4/8` | 6 |
| `Deck.D.HotCue 4/8` | 6 |
| `Deck.A.Needle.Function 1` | 1 |
| `Deck.B.Needle.Function 1` | 1 |
| `Deck.C.Needle.Function 1` | 1 |
| `Deck.D.Needle.Function 1` | 1 |
| `Deck.A.Needle.Function 2` | 1 |
| `Deck.B.Needle.Function 2` | 1 |
| `Deck.C.Needle.Function 2` | 1 |
| `Deck.D.Needle.Function 2` | 1 |
| `Deck.A.Needle.Function 3` | 1 |
| `Deck.B.Needle.Function 3` | 1 |
| `Deck.C.Needle.Function 3` | 1 |
| `Deck.D.Needle.Function 3` | 1 |
| `Deck.A.Needle.Function 4` | 1 |
| `Deck.B.Needle.Function 4` | 1 |
| `Deck.C.Needle.Function 4` | 1 |
| `Deck.D.Needle.Function 4` | 1 |
| `Deck.A.Needle.Function 5` | 4 |
| `Deck.B.Needle.Function 5` | 4 |
| `Deck.C.Needle.Function 5` | 4 |
| `Deck.D.Needle.Function 5` | 4 |
| `Deck.A.Loop Size` | 2 |
| `Deck.B.Loop Size` | 2 |
| `Deck.C.Loop Size` | 2 |
| `Deck.D.Loop Size` | 2 |
| `Deck.A.Needle.Search` | 1 |
| `Deck.B.Needle.Search` | 1 |
| `Deck.C.Needle.Search` | 1 |
| `Deck.D.Needle.Search` | 1 |
| `Mixer.A.EQ.High` | 1 |
| `Mixer.B.EQ.High` | 1 |
| `Mixer.C.EQ.High` | 1 |
| `Mixer.D.EQ.High` | 1 |
| `Mixer.A.EQ.Mid` | 1 |
| `Mixer.B.EQ.Mid` | 1 |
| `Mixer.C.EQ.Mid` | 1 |
| `Mixer.D.EQ.Mid` | 1 |
| `Mixer.A.EQ.Low` | 1 |
| `Mixer.B.EQ.Low` | 1 |
| `Mixer.C.EQ.Low` | 1 |
| `Mixer.D.EQ.Low` | 1 |
| `Mixer.A.Vol` | 1 |
| `Mixer.B.Vol` | 1 |
| `Mixer.C.Vol` | 1 |
| `Mixer.D.Vol` | 1 |
| `Mixer.X Fader` | 1 |
| `FX1.Mode` | 2 |
| `FX2.Mode` | 1 |
| `FX1.Select 1` | 3 |
| `FX2.Select 1` | 3 |
| `FX1.Select 2` | 3 |
| `FX2.Select 2` | 3 |
| `FX1.Select 3` | 3 |
| `FX2.Select 3` | 3 |
| `FX1.Dry/Wet` | 2 |
| `FX2.Dry/Wet` | 2 |
| `FX1.Parameter 1` | 2 |
| `FX2.Parameter 1` | 2 |
| `FX1.Parameter 2` | 2 |
| `FX2.Parameter 2` | 2 |
| `FX1.Parameter 3` | 2 |
| `FX2.Parameter 3` | 2 |
| `Mixer.Browse` | 4 |
| `Mixer.Browse Push` | 2 |
| `Mixer.Browse Tree` | 1 |
| `Mixer.Favorites/Rec` | 2 |
| `Mixer.Main Vol` | 1 |
| `Mixer.HP Mix` | 1 |
| `Mixer.HP Vol` | 1 |
| `Mixer.A.Load` | 2 |
| `Mixer.B.Load` | 2 |
| `Mixer.C.Load` | 2 |
| `Mixer.D.Load` | 2 |
| `Shift` | 1 |
