# Traktor Pro 3.5 Controller Mapping

This repository centralizes the custom Pioneer DDJ-T1 mapping project for Traktor Pro 3.5 on macOS, with no track preparation. Live loop editing, beatjumps, Mixer FX, LED feedback and Flux Reverse are built and rig-tested; the FX preset layer is the area currently under construction, and a Novation Launchpad Mini is planned for later.

## Folders

- `mappings/stock/` — untouched factory `.tsi` backup; read-only.
- `mappings/current/` — the active development line: the last rig-tested export plus newer
  script builds. A file without `_EXPERIMENTAL` in its name has been tested on the rig; anything
  marked `_EXPERIMENTAL` has **not** and may not work.
- `mappings/archive/` — superseded milestone exports.
- `reference/` — curated reference PDFs and stock Controller Manager screenshots (never edit the
  PDFs), plus project-written documents: the TSI format research, the MIDI-rebuild ledger and
  the native-coverage audit. `chat_thread_FULL.md` is a **historical transcript**: it contains
  rules that have since been reversed (e.g. the old ban on scripted `.tsi` editing). `AGENTS.md`
  is the only current contract.
- `scripts/` — `.tsi` reader (`tsi_inspect.py`, `tsi_dump.py`, `tsi_coverage.py`) and **writer**
  (`tsi_write.py`), plus command/effect tables. The format is documented in
  `reference/RESEARCH_2026-12-25_tsi_tooling.md`, so mapping edits can be scripted instead of
  clicked. Scripts write to **new** filenames only; never touch `mappings/stock/` or `reference/`.

## Importing and exporting

Use Traktor's Controller Manager: import with `Add… › Import TSI › Import Other…` and export with `Edit… › Export`. **Never use the global Import button.**

## Starting an AI session

Read [`SYSTEM_INSTRUCTIONS.md`](SYSTEM_INSTRUCTIONS.md) first, then [`HANDOFF.md`](HANDOFF.md). They define the operating rules and current project state.
