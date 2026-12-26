# The Case for a Full MIDI Rebuild — Evidence Ledger

**Status:** living document, opened 2026-12-25
**Purpose:** collect concrete, verifiable cases where the DDJ-T1's **native / proprietary layer**
(`Pioneer.DDJ-T1`, the HID device) forces us into second-best solutions, so that a future
decision about rebuilding the mapping on the **Generic MIDI** layer is based on accumulated
evidence rather than on frustration.

**The point is not to talk ourselves into a rebuild.** It is to find out whether the
limitations add up to "we are losing real capability" or stay at "this is mildly annoying".
Both outcomes are useful: the first justifies the work, the second saves us from it.

---

## How to use this document

Append one entry per case. Do not delete old entries — strike them through if they turn out
to be false. Every entry must carry an evidence tag so we know how much to trust it.

### Severity scale

| Level | Meaning |
|---|---|
| **S1 — Annoyance** | Costs an extra press, extra setup, or a cosmetic compromise. No capability lost. |
| **S2 — Forced 2nd best** | The feature exists but is compromised: needs two hands, sits in the wrong place, is unreliable live, or has a worse mental model. |
| **S3 — Blocked** | The capability cannot be built on the native layer at all. |

### Rebuild verdict

| Mark | Meaning |
|---|---|
| ✅ | A Generic MIDI rebuild would plausibly remove the limitation. |
| ❓ | Unclear — needs an experiment on the rig before it counts as an argument. |
| ❌ | Would **not** be fixed by a rebuild (often a Traktor-internal limitation). Keeps the ledger honest. |

### Evidence tags

* `[tsi]` — verified by reading the mapping file with `scripts/tsi_dump.py` / `tsi_inspect.py`
* `[rig]` — reported from actual hardware testing by the user
* `[manual]` — DDJ-T1 manual MIDI table in `reference/`
* `[forum]` — external report (DJ TechTools / Pioneer docs), link given
* `[hypo]` — our current hypothesis, **not yet proven**

### Entry template

```
### R-0XX — <short title>
* **Severity:** S2 · **Rebuild verdict:** ✅/❓/❌ · **Status:** open / worked around / disproven
* **What we wanted:**
* **What we got instead:**
* **Why the native layer blocks it:**
* **Evidence:**
* **Cost in practice:**
```

---

## Summary

| ID | Title | Sev | Rebuild |
|---|---|---|---|
| R-001 | Jog wheel is "Not Assignable" on the native layer | S3 | ✅ |
| R-002 | Native rows are opaque to every third-party editor | S3 | ✅ |
| R-003 | A single hardware control cannot be borrowed for a foreign function | S2 | ✅ |
| R-004 | LED feedback is owned by the native layer and breaks silently | S2 | ✅ |
| R-005 | FX unit mode cannot be changed reliably from the controller | S2 | ❌ |
| R-006 | No way to validate or diff a mapping outside Traktor's UI | S2 | ✅ |

Counters: **S3 = 2 · S2 = 4 · S1 = 0** — rebuild-positive: 5 · rebuild-neutral: 1

---

## Entries

### R-001 — Jog wheel is "Not Assignable" on the native layer

* **Severity:** S3 · **Rebuild verdict:** ✅ · **Status:** open
* **What we wanted:** treat the jog wheel as a real control: custom scratch behaviour, an
  adjustable nudge amount for beatmatching, or jog-as-encoder for browsing/scrubbing.
* **What we got instead:** nothing. The jog is locked to Traktor's built-in behaviour on the
  native device.
* **Why the native layer blocks it:** the proprietary device exposes named functions, not MIDI
  addresses. Jog turn/touch/nudge are not among the assignable native controls, so Controller
  Manager's Learn shows **"Not Assignable"** when you touch the wheel on the native device.
* **Evidence:** `[forum]`
  [DJ TechTools — DDJ-T1 jog "Not Assignable"](https://forum.djtechtools.com/showthread.php?t=77615);
  [DJ TechTools — Stewe on jog touch+turn CCs](https://forum.djtechtools.com/showthread.php?t=66861).
  The same wheel *does* emit MIDI (touch + turn + side-nudge CCs) on the Generic MIDI device of
  the factory TSI, which is exactly why the MIDI layer can reach it and the native one cannot.
* **Cost in practice:** the biggest single capability gap. Nudging and scrubbing are core DJ
  actions and we have zero influence over how they behave.

### R-002 — Native rows are opaque to every third-party editor

* **Severity:** S3 · **Rebuild verdict:** ✅ · **Status:** open
* **What we wanted:** edit the mapping in something other than Controller Manager's tiny
  assignment table — bulk edits, searchable tables, diffing, external review.
* **What we got instead:** Controller Manager only, one row at a time.
* **Why the native layer blocks it:** native rows reference proprietary control names
  (`Deck.A.HotCue 1/5`, `FX1.Select 2`, …) instead of MIDI addresses. Tooling that reads TSI
  files treats those structures as opaque: **cmdr** explicitly special-cases
  `Pioneer.DDJ-T1` as a non-generic device, and **SuperXtremeMapper** has no DDJ-T1 profile and
  documents profile generation as evidence-backed work that it cannot do for proprietary rows.
* **Evidence:** `[tsi]` 137 proprietary `DCDT` control definitions in the current mapping;
  cmdr `Device.isGenericMidiDevice` treats `Pioneer.DDJ-T1`/`DJM-T1` as proprietary; SXM
  profile catalogue has no DDJ-T1 and no issue asking for one.
* **Cost in practice:** this project's central pain. Every change is hand-edited in a UI that
  was not built for 380+ rows. It is also why we had to write our own reader/writer.

### R-003 — A single hardware control cannot be borrowed for a foreign function

* **Severity:** S2 · **Rebuild verdict:** ✅ · **Status:** open (needs precise repro)
* **What we wanted:** use `Loop Active` **held** as an alternative shift/modifier for loop
  functions, because it sits much closer to the loop controls than the real SHIFT button, and
  one-handed combos are the norm — most actions here already need two hands.
* **What we got instead:** the compromise version — loop actions gated behind conditions on
  the real SHIFT modifier (`M1`), so the reach problem remains.
* **Why the native layer blocks it:** each native control is permanently bound to its own
  function *and* its own LED state machine. Repurposing it means stacking extra rows on the
  same control and gating them with conditions; the native function never truly goes away, and
  two roles on one button fight each other. On a MIDI layer the same button is just a note/CC
  and can be assigned to anything, with no residual native behaviour.
* **Evidence:** `[tsi]` the current mapping is built on `M1` (hardware SHIFT) as the primary
  modifier: 152 rows test `M1`, versus 31 for `M2` and 28 for `M3` (used for cue-delete).
  `[rig]` user report: the compromise is a real ergonomic loss during performance.
* **Cost in practice:** live ergonomics — the difference between a one-handed combo and
  reaching across the unit.

### R-004 — LED feedback is owned by the native layer and breaks silently

* **Severity:** S2 · **Rebuild verdict:** ✅ · **Status:** worked around
* **What we wanted:** predictable, hardware-accurate LED feedback, and the option to use LEDs
  as indicators for mapping state (which layer/modifier is active, which bank is selected).
* **What we got instead:** LEDs that mirror Traktor's internal state, with behaviour that
  changes when an unrelated duplicate row exists.
* **Why the native layer blocks it:** the Out rows are native-control LED bindings with
  Min/Max range semantics; duplicate rows on the same control interact (one row can blank the
  LED that another row lights), and the semantics are only partly understood.
* **Evidence:** `[tsi]` Deck A carried a **duplicate** `Mixer FX On (Out)` row (binding 690,
  `ledMaxMidi=127`, `blend=0`) while decks B/C/D had exactly one row (`ledMaxMidi=1`,
  `blend=1`). `[rig]` removing that single row fixed the reported "Mixer FX turns itself off
  when switching slots on Deck A" symptom (V09). The mapping currently has **no LED feedback
  at all** on the FX preset buttons (`FX1.Select`), so preset state is invisible on the unit.
* **Cost in practice:** debugging is blind — a bad LED row looks like a broken function, and
  we cannot build state indicators at all.

### R-005 — FX unit mode cannot be changed reliably from the controller

* **Severity:** S2 · **Rebuild verdict:** ❌ · **Status:** worked around by redesign
* **What we wanted:** three performance presets per FX unit, freely mixing Group and Single
  ("advanced") modes — e.g. a macro bank next to two single-effect presets.
* **What we got instead:** one mode per unit, forever: left = Single, right = Group.
* **Why:** Traktor applies an FX unit mode change **deferred**, so a Direct effect-select in
  the same button press is evaluated against the old panel and discarded; the preset only lands
  on the second press. Proven empirically: gating the mode row with conditions made things
  *worse*, not better, and the byte-level edit was verified to be clean (V10 vs V09 differed by
  2 bytes).
* **Evidence:** `[rig]` V08/V09/V10 tests; `[tsi]` the stock mapping also never changes FX mode
  from the Select buttons; it only toggles mode from the MODE button and uses
  Increment/Decrement for effect selection.
* **Rebuild verdict ❌:** this is a Traktor-internal behaviour, not a property of the native
  layer. A MIDI rebuild would hit the same wall. Recorded here so we do not later blame the
  native layer for it.
* **Cost in practice:** the preset architecture is constrained to one mode per unit.

### R-006 — No way to validate or diff a mapping outside Traktor's UI

* **Severity:** S2 · **Rebuild verdict:** ✅ · **Status:** partially solved in-house
* **What we wanted:** change something and prove, before touching hardware, that nothing else
  moved.
* **What we got instead:** a self-built reader/dumper/writer (`scripts/tsi_inspect.py`,
  `tsi_dump.py`, `tsi_write.py`) plus before/after dumps, because no existing tool covers
  native DDJ-T1 rows.
* **Why the native layer blocks it:** see R-002 — proprietary rows are opaque to cmdr and SXM.
  A Generic MIDI mapping would be editable in cmdr/SXM and inspectable with their schemas.
* **Evidence:** `[tsi]` our three scripts exist only because of this gap.
* **Cost in practice:** we own and maintain custom tooling; every structural question ("does
  this row do what we think?") costs a rig test instead of a tool query.

---

## What a rebuild would cost us (the honest other side)

A full MIDI rebuild is not free, and the ledger should show that too.

* **The factory TSI already ships two devices.** `Pioneer.DDJ-T1` (native, proprietary, HID
  port) plus a second `Generic MIDI` device carrying 4113 `DCDT` definitions and only 48
  mapping rows. That means a Generic MIDI layer **already exists on this hardware** — the
  question is only how much of the mapping we move onto it.
* **What we would lose:** the native device's built-in behaviour that we currently get for
  nothing (notably whatever the jog does today, and Traktor's own LED state machine), unless we
  re-implement it. Unknowns here must be tested, not assumed.
* **Migration can be incremental.** Because both devices see the same hardware, a control can
  be moved to the Generic MIDI layer one at a time (delete the native rows, add the MIDI rows),
  with the rest of the mapping untouched. It does not have to be a big-bang rewrite — a test
  device can live next to the working one while we learn what each MIDI message actually is.
* **Effort driver:** the DDJ-T1 manual already contains the MIDI message tables
  (`reference/_home_httpd_data_media-data_4_DDJ-T1_manual_EN-.pdf`), so the address map is
  documented — the work is volume (hundreds of rows), not archaeology.

---

## Go / no-go threshold (draft, to be agreed)

Deliberately not decided yet. A first proposal to react to:

* **Go** if the ledger reaches **2+ S3 entries that affect live performance** (not just
  editing comfort) **or 6+ total rebuild-positive entries**, *and* at least one S3 has been
  independently confirmed on the rig.
* **No-go** if entries keep landing as S1, or if a workaround proves good enough that the entry
  gets closed as "solved".
* Either way: R-005 shows the ledger needs the ❌ column, or it will inflate the case with
  problems a rebuild cannot fix.
