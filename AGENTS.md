# Agent Operating Contract

This contract applies to AI agents, GitHub Copilot, and Arena.ai Agent Mode working in this repository.

## Three separate environments

1. **Agent sandbox** — An ephemeral Linux/cloud workspace. It has no Traktor Pro 3.5, macOS, CoreMIDI, DDJ-T1, or Launchpad Mini. Agents cannot test mappings, send MIDI, verify UI dropdowns, or claim a `.tsi` works on hardware from this environment. Sandbox edits do not exist on the user's Mac or in Traktor until they are pushed or merged through GitHub and the user manually downloads and imports them.
2. **GitHub repository** — The remote source of truth for documentation, references, and user-exported `.tsi` backups. Commits and pull requests never load anything into Traktor automatically.
3. **User's local rig** — The user's macOS system with Traktor Pro 3.5 and the Pioneer DDJ-T1 (and, later, Launchpad Mini). This is the only environment where Traktor runs, `.tsi` files are imported or exported, and real hardware/MIDI behavior is tested.

Never imply that these environments are synchronized or interchangeable.

## Protected files and `.tsi` rules

- Never modify, overwrite, or delete anything in `mappings/stock/` or `reference/`.
- Treat `.tsi` files as encoded/binary Traktor device data for the built-in `Pioneer.DDJ-T1` device. Do not invent mapping rows or hardware specifications.
- Never present script/XML edits to a `.tsi` as verified. Do not generate or modify a mapping by editing `.tsi` data.
- Propose mapping changes as exact Traktor Controller Manager UI steps. If an experimental `.tsi` is specifically requested, label it experimental and require the user to import it and test it live before calling it working.
- Files in `mappings/current/` must be exports from Traktor that the user has tested on the local rig. Keep older milestone exports in `mappings/archive/`.
- Any scripts under `scripts/` are for read-only inspection only; they must not alter `.tsi` files.

## Mandatory reading and grounding order

1. Read `SYSTEM_INSTRUCTIONS.md` first for rules, locked hardware controls, and the required Traktor UI workflow order.
2. Read `HANDOFF.md` second for the current `Ist-Zustand`, `Soll-Zustand`, verified values, and `Next Safe Steps`.
3. If either file is still a placeholder, do not infer its missing contents. Ask the user for the full text before proceeding with work that depends on it.

Keep verified facts from the manual, screenshots, and user tests strictly separate from unverified inferences. Turn unknowns into short, concrete tests for the user to run on their Mac. State clearly which environment can perform each test, and never describe an inference as a verified fact.
