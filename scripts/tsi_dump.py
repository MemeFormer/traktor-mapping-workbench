#!/usr/bin/env python3
"""Read-only TSI mapping dumper.

Decodes a Traktor .tsi (XML + base64 binary frames, format documented in
Super Xtreme Mapper's TSI-File-Format.md, itself based on CMDR) and prints
every mapping row grouped by physical control, with Traktor command names,
interaction modes, modifier conditions and values.

Usage:
    python3 tsi_dump.py <file.tsi> [--control NAME] [--out FILE] [--json]

Read-only: never writes to the .tsi.
"""
import json
import struct
import sys
from collections import defaultdict
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tsi_inspect import parse_tsi, DEVICE_TYPES, CONTROLLER_TYPES, INTERACTION_MODES

COMMANDS = json.loads((Path(__file__).parent / 'traktor_commands.json').read_text())

TARGETS = {-1: 'DeviceTarget', 0: 'Deck A', 1: 'Deck B', 2: 'Deck C',
           3: 'Deck D', 4: 'FX Unit 1', 5: 'FX Unit 2', 6: 'FX Unit 3',
           7: 'FX Unit 4'}

def cmd_name(cid):
    e = COMMANDS.get(str(cid))
    return e[1] if e else f'Unknown({cid})'

def cond_str(cid, value):
    if cid == 0:
        return None
    if 2548 <= cid <= 2555:
        return f'M{cid - 2547}={value}'
    return f'cmd{cid}={value}'

def fmt_value(v):
    """Enum commands store small ints in the float's bit pattern."""
    if v != v:  # NaN: show raw bits
        return f"bits=0x{struct.unpack('>I', struct.pack('>f', v))[0]:08x}"
    if abs(v) < 1e-30:  # denormal => integer bit pattern
        return str(struct.unpack('>I', struct.pack('>f', v))[0])
    return f'{v:g}'

def value_str(c):
    """Human-readable SetValueTo / range info."""
    bits = []
    if c.get('HasValueUI'):
        bits.append(f"value={fmt_value(c['SetValueTo'])}")
    if c.get('AutoRepeat'):
        bits.append('AutoRepeat')
    if c.get('Invert'):
        bits.append('Invert')
    if c.get('SoftTakeover'):
        bits.append('SoftTakeover')
    if c.get('Resolution'):
        r = c['Resolution']
        # Resolution is a float bit pattern for continuous commands
        rf = struct.unpack('>f', struct.pack('>I', r))[0]
        bits.append(f"res={rf:g}" if 0 < rf < 1000 else f"res={r}")
    if c.get('UseFactoryMap'):
        bits.append('FactoryMap')
    return ' '.join(bits)

def dump(path, control_filter=None):
    devices = parse_tsi(path)
    lines = []
    for dev in devices:
        lines.append(f"# Device: {dev['Name']}  (Traktor {dev.get('Version')}, "
                     f"rev {dev.get('MappingFileRevision')})")
        lines.append(f"# Comment: {dev.get('Comment')!r}  "
                     f"Ports: In={dev.get('InPort')!r} Out={dev.get('OutPort')!r}")
        lines.append(f"# {len(dev['Mappings'])} mapping rows, "
                     f"{len(dev['DCDT'])} control definitions")
        lines.append('')
        bindings = {b['BindingId']: b['MidiNote'] for b in dev['DCBM']}
        by_control = defaultdict(list)
        for m in dev['Mappings']:
            ctrl = bindings.get(m['BindingId'], f'<unassigned bind={m["BindingId"]}>')
            by_control[ctrl].append(m)
        for ctrl in sorted(by_control):
            if control_filter and control_filter not in ctrl:
                continue
            lines.append(f"## {ctrl}")
            for m in by_control[ctrl]:
                c = m['CMAD'] or {}
                io = 'In ' if m['MappingType'] == 0 else 'Out'
                mode = INTERACTION_MODES.get(c.get('InteractionMode'), c.get('InteractionMode'))
                tgt = TARGETS.get(c.get('Target'), c.get('Target'))
                conds = [s for s in (cond_str(c.get('Cond1Id', 0), c.get('Cond1Value', 0)),
                                     cond_str(c.get('Cond2Id', 0), c.get('Cond2Value', 0))) if s]
                cond_s = f"  [{', '.join(conds)}]" if conds else ''
                comment = c.get('Comment') or ''
                comment_s = f"  ; {comment}" if comment else ''
                lines.append(f"  {io} {cmd_name(m['TraktorControlId'])} "
                             f"({mode}, {tgt}){cond_s} {value_str(c)}{comment_s}")
            lines.append('')
    return '\n'.join(lines)

def main():
    args = [a for a in sys.argv[1:] if not a.startswith('--')]
    path = args[0]
    control = None
    out = None
    for i, a in enumerate(sys.argv):
        if a == '--control':
            control = sys.argv[i + 1]
        if a == '--out':
            out = sys.argv[i + 1]
    text = dump(path, control)
    if out:
        Path(out).write_text(text)
        print(f'wrote {out}')
    else:
        print(text)

if __name__ == '__main__':
    main()
