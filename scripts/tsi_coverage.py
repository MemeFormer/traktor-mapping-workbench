#!/usr/bin/env python3
"""Coverage audit for a native TSI: which hardware controls are described by the
mapping, and which are not.

The native layer has two kinds of "not in the mapping":

1. A control with no rows at all          -> if it still does something, the
                                             behaviour is hidden/native.
2. A control with In rows but no Out rows -> if its LED still lights up, the
                                             LED is driven by native code.

Both are evidence of behaviour that lives outside the TSI. A Generic MIDI
rebuild does not inherit that behaviour, so these counts bound the risk.

Usage:
    python3 tsi_coverage.py <file.tsi> [--out report.md]
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tsi_inspect import parse_tsi


def coverage(path):
    dev = parse_tsi(path)[0]
    controls = [c['MidiNote'] for c in dev['DCDT']]
    bindings = {b['BindingId']: b['MidiNote'] for b in dev['DCBM']}
    ins, outs = {}, {}
    for m in dev['Mappings']:
        name = bindings.get(m['BindingId'], '?')
        bucket = ins if m['MappingType'] == 0 else outs
        bucket[name] = bucket.get(name, 0) + 1
    rows = []
    for c in controls:
        rows.append((c, ins.get(c, 0), outs.get(c, 0)))
    return dev, rows


def main():
    args = sys.argv[1:]
    if not args:
        print(__doc__, file=sys.stderr)
        sys.exit(1)
    path = args[0]
    out = None
    for i, a in enumerate(args):
        if a == '--out':
            out = args[i + 1]

    dev, rows = coverage(path)
    total = len(rows)
    no_in = [r for r in rows if r[1] == 0]
    no_out = [r for r in rows if r[2] == 0]
    no_led_both = [r for r in rows if r[1] == 0 and r[2] == 0]

    lines = []
    lines.append(f'# Native coverage audit — {Path(path).name}\n')
    lines.append(f'Device: `{dev["Name"]}` ({dev.get("Version")}, rev '
                 f'{dev.get("MappingFileRevision")}), {len(dev["Mappings"])} rows, '
                 f'{total} control definitions\n')
    lines.append('## Summary\n')
    lines.append(f'* controls defined by the device: **{total}**')
    lines.append(f'* controls with at least one **In** row: **{total - len(no_in)}**')
    lines.append(f'* controls with at least one **Out/LED** row: **{total - len(no_out)}**')
    lines.append(f'* controls with **no rows of any kind**: **{len(no_led_both)}**\n')
    lines.append('Interpretation: an In-less control that still does something, or an '
                 'Out-less control whose LED still lights, proves that Traktor\'s native '
                 'device handling — not the TSI — is driving it.\n')

    lines.append('## Controls with no In rows (candidates for hidden behaviour)\n')
    if no_in:
        lines.append('| Control | In | Out |')
        lines.append('|---|---|---|')
        for c, i_, o_ in no_in:
            lines.append(f'| `{c}` | {i_} | {o_} |')
    else:
        lines.append('_None._')
    lines.append('')

    lines.append('## Controls with In rows but no Out/LED rows\n')
    lines.append(f'{len(no_out)} of {total} controls. If any of these LEDs lights up on '
                 'the hardware, that LED is native-driven.\n')
    lines.append('| Control | In rows |')
    lines.append('|---|---|')
    for c, i_, o_ in no_out:
        lines.append(f'| `{c}` | {i_} |')
    lines.append('')

    text = '\n'.join(lines)
    if out:
        Path(out).write_text(text)
        print(f'wrote {out}')
    else:
        print(text)


if __name__ == '__main__':
    main()
