#!/usr/bin/env python3
"""Read a Traktor *settings* export (.tsi with no controller devices).

Exports made with "Controller Mappings" unchecked contain no DeviceIO.Config.Controller
entry, so scripts/tsi_inspect.py finds no devices there. This reader decodes the
preference entries that matter for the FX work instead.

Decoded here (and only these, to avoid guessing):
  Audio.FX.Selection      -> effect names, in Preferences > Effects order. Values are
                            Traktor internal effect IDs; names come from
                            scripts/traktor_effects.json ("group_internal_ids").
                            Position k (1-based) = positional index k in the "single" table.
  Status.4 FX Units       -> 1 = 4 FX Units enabled
  Status.FX Panel Mode    -> per FX unit 1..4: 1 = Single, 0 = Group
  Status.FX Restore Preset on Switch -> 1 = "Restore parameters when switching FX" checked
  Status.Effect Routing   -> raw values, not decoded (cmdr's FXRouting enum disagrees with the
                            Preferences screenshot; unresolved)

Usage:
    python3 scripts/tsi_settings.py reference/settings_export_other_categories_for_repo.tsi
    python3 scripts/tsi_settings.py <file> --all        # also dump every entry name=type:value
"""
import argparse
import json
import xml.etree.ElementTree as ET
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
EFFECTS = json.loads((REPO / 'scripts/traktor_effects.json').read_text())
INTERNAL = {int(k): v for k, v in EFFECTS['group_internal_ids'].items()}
POSITIONAL = {int(k): v for k, v in EFFECTS['single'].items()}


def load_entries(path):
    root = ET.parse(path).getroot()
    return {e.get('Name'): (e.get('Type'), e.get('Value')) for e in root.iter('Entry')}


def decode_fx_selection(value):
    ids = [int(x) for x in value.split(';') if x.strip() != '']
    out = []
    for pos, eid in enumerate(ids, start=1):
        out.append({'position': pos, 'internal_id': eid,
                    'name': INTERNAL.get(eid, f'?? id {eid}')})
    return out


def summarise(path):
    e = load_entries(path)
    lines = [f'settings file: {path}', f'entries: {len(e)}']
    if 'DeviceIO.Config.Controller' in e:
        lines.append('NOTE: contains a controller device block; use tsi_inspect.py for devices.')

    if 'Audio.FX.Selection' in e:
        sel = decode_fx_selection(e['Audio.FX.Selection'][1])
        lines.append(f'Audio.FX.Selection: {len(sel)} effects, positional order:')
        for row in sel:
            pos = row['position']
            table_name = POSITIONAL.get(pos, '?')
            flag = '' if table_name == row['name'] else f'   [positional table says: {table_name}]'
            lines.append(f"  {pos:2d}  id {row['internal_id']:3d}  {row['name']}{flag}")
    else:
        lines.append('Audio.FX.Selection: not present')

    if 'Status.4 FX Units' in e:
        lines.append(f"Status.4 FX Units: {e['Status.4 FX Units'][1]} (1 = 4 FX Units)")
    if 'Status.FX Panel Mode' in e:
        modes = e['Status.FX Panel Mode'][1].split(';')
        names = ['Single' if m == '1' else 'Group' for m in modes]
        lines.append('Status.FX Panel Mode: ' + ', '.join(f'FX{i+1} {n}' for i, n in enumerate(names)))
    if 'Status.FX Restore Preset on Switch' in e:
        v = e['Status.FX Restore Preset on Switch'][1]
        lines.append(f"Status.FX Restore Preset on Switch: {v} "
                     f"({'checked: restore parameters ON' if v == '1' else 'unchecked'})")
    if 'Status.Effect Routing' in e:
        lines.append(f"Status.Effect Routing (raw, unresolved): {e['Status.Effect Routing'][1]}")
    return e, lines


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path')
    ap.add_argument('--all', action='store_true', help='also dump every entry')
    a = ap.parse_args()
    e, lines = summarise(a.path)
    print('\n'.join(lines))
    if a.all:
        print()
        for name in sorted(e):
            t, v = e[name]
            print(f'{name}={t}:{v}')


if __name__ == '__main__':
    main()
