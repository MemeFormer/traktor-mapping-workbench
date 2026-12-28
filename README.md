# Traktor Pro 3.5 Controller Mapping

This repository centralizes the custom Pioneer DDJ-T1 mapping project for Traktor Pro 3.5 on macOS, with no track preparation. The project focuses on live loop editing, beatjumps, Mixer FX and LEDs, and Flux Reverse; FX presets and a Novation Launchpad Mini are planned for later.

## Folders

- `mappings/stock/` — untouched factory `.tsi` backup; read-only.
- `mappings/current/` — latest tested and exported working `.tsi`.
- `mappings/archive/` — older milestone exports.
- `reference/` — curated reference PDF and stock Controller Manager screenshots; read-only.
- `scripts/` — `.tsi` reader (`tsi_inspect.py`, `tsi_dump.py`, `tsi_coverage.py`) and **writer**
  (`tsi_write.py`), plus command/effect tables. The format is documented in
  `reference/RESEARCH_2026-12-25_tsi_tooling.md`, so mapping edits can be scripted instead of
  clicked. Scripts write to **new** filenames only; never touch `mappings/stock/` or `reference/`.

## Importing and exporting

Use Traktor's Controller Manager: import with `Add… › Import TSI › Import Other…` and export with `Edit… › Export`. **Never use the global Import button.**

## Starting an AI session

Read [`SYSTEM_INSTRUCTIONS.md`](SYSTEM_INSTRUCTIONS.md) first, then [`HANDOFF.md`](HANDOFF.md). They define the operating rules and current project state.
