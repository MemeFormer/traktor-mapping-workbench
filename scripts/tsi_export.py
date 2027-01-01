#!/usr/bin/env python3
"""Export every mapping row of a .tsi device to CSV and/or JSON.

Reads the file with scripts/tsi_inspect.py (parse_tsi), so the export reflects the
stored bytes, not a hand-written table. It does not write to the .tsi.

Columns (CSV) / keys (JSON), one row per mapping:
  device, device_port_in, device_port_out, row_index, binding_id, mapping_type,
  midi_note_name, midi_note_number, traktor_control_id, traktor_command,
  interaction_mode, target_raw, invert, auto_repeat, soft_takeover,
  set_value_raw_uint32, set_value_float, comment,
  cond1_id, cond1_target, cond1_value, cond2_id, cond2_target, cond2_value,
  device_type, controller_type

Notes:
  - midi_note_number is computed from the name (Traktor note 0 = C-1). Only Ch01.Note.* names are converted.
  - set_value_raw_uint32 is the stored bit pattern. Enum values (mode, effect, unit) are the raw integer.
    Float controls (Dry/Wet, Knobs) are the IEEE-754 float, and the raw bits equal the float's bits.
  - target_raw is the stored CMAD Target. Its meaning depends on the command (see the build notes).

Usage:
    python3 scripts/tsi_export.py <file.tsi> --csv out.csv --json out.json
"""
import argparse
import csv
import json
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tsi_inspect import parse_tsi  # noqa: E402
from tsi_dump import cmd_name  # noqa: E402

PITCH = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
MODE = {0: 'Trigger', 1: 'Toggle', 2: 'Hold', 3: 'Direct', 4: 'Relative',
        5: 'Increment', 6: 'Decrement', 7: 'Reset', 8: 'Output'}
MAPPING_TYPE = {0: 'In', 1: 'Out'}
COLUMNS = ['device', 'device_port_in', 'device_port_out', 'row_index', 'binding_id',
           'mapping_type', 'midi_note_name', 'midi_note_number', 'traktor_control_id',
           'traktor_command', 'interaction_mode', 'target_raw', 'invert', 'auto_repeat',
           'soft_takeover', 'set_value_raw_uint32', 'set_value_float', 'comment',
           'cond1_id', 'cond1_target', 'cond1_value', 'cond2_id', 'cond2_target',
           'cond2_value', 'device_type', 'controller_type']


def note_number(name):
    """'Ch01.Note.C#-1' -> 1 (Traktor note 0 = C-1). Returns None for non-note names."""
    prefix = 'Ch01.Note.'
    if not name.startswith(prefix):
        return None
    body = name[len(prefix):]
    # split pitch class (letter + optional #) from signed octave
    i = 1 + (1 if len(body) > 1 and body[1] == '#' else 0)
    letter, octave = body[:i], int(body[i:])
    return PITCH.index(letter) + 12 * (octave + 1)


def raw_bits(value):
    return struct.unpack('>I', struct.pack('>f', value))[0]


def export_rows(path):
    devices = parse_tsi(str(path))
    rows = []
    for dev in devices:
        bind_name = {b['BindingId']: b['MidiNote'] for b in dev['DCBM']}
        for idx, m in enumerate(dev['Mappings'], start=1):
            c = m['CMAD'] or {}
            name = bind_name.get(m['BindingId'], '')
            raw = raw_bits(c['SetValueTo']) if 'SetValueTo' in c else None
            rows.append({
                'device': dev['Name'],
                'device_port_in': dev.get('InPort', ''),
                'device_port_out': dev.get('OutPort', ''),
                'row_index': idx,
                'binding_id': m['BindingId'],
                'mapping_type': MAPPING_TYPE.get(m['MappingType'], m['MappingType']),
                'midi_note_name': name,
                'midi_note_number': note_number(name),
                'traktor_control_id': m['TraktorControlId'],
                'traktor_command': cmd_name(m['TraktorControlId']),
                'interaction_mode': MODE.get(c.get('InteractionMode'), c.get('InteractionMode')),
                'target_raw': c.get('Target'),
                'invert': bool(c.get('Invert', 0)),
                'auto_repeat': bool(c.get('AutoRepeat', 0)),
                'soft_takeover': bool(c.get('SoftTakeover', 0)),
                'set_value_raw_uint32': raw,
                'set_value_float': c.get('SetValueTo'),
                'comment': c.get('Comment', ''),
                'cond1_id': c.get('Cond1Id'), 'cond1_target': c.get('Cond1Target'),
                'cond1_value': c.get('Cond1Value'),
                'cond2_id': c.get('Cond2Id'), 'cond2_target': c.get('Cond2Target'),
                'cond2_value': c.get('Cond2Value'),
                'device_type': c.get('DeviceType'),
                'controller_type': c.get('ControllerType'),
            })
    return rows


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('path')
    ap.add_argument('--csv')
    ap.add_argument('--json')
    a = ap.parse_args()
    rows = export_rows(a.path)
    if a.csv:
        with open(a.csv, 'w', newline='') as f:
            w = csv.DictWriter(f, fieldnames=COLUMNS)
            w.writeheader()
            w.writerows(rows)
    if a.json:
        doc = {'source_file': str(a.path), 'row_count': len(rows), 'columns': COLUMNS, 'rows': rows}
        with open(a.json, 'w') as f:
            json.dump(doc, f, indent=2)
    print(f'{len(rows)} rows exported from {a.path}')


if __name__ == '__main__':
    main()
