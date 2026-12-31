#!/usr/bin/env python3
"""Build an EXPERIMENTAL Generic MIDI (Launchpad) .tsi from a row table.

!! SUPERSEDED ROW TABLE (2026-12-31, second pass). The ROWS below use the full-size Launchpad MK2
!! grid (notes 11-88) and the wrong Single order for pad 11, and they use Toggle for effect pads.
!! The Launchpad Mini MK2 is bi-colour with the legacy X-Y grid (Key = 16*Row + Column, origin
!! top-left). Do not build from ROWS until the grid is confirmed on the rig and the rows are rewritten.

Why this exists: scripts/tsi_write.py only edits rows inside an existing device.
A Launchpad is a *Generic MIDI* device (DeviceType 4), so its DDCB rows
(CMAI/DCBM) have to be synthesised. This script writes a new file that
contains exactly ONE device: Generic MIDI. It never contains a
Pioneer.DDJ-T1 device, so it cannot create a second active DDJ-T1.

Sources (never committed):
  --stock     the user's own backup, used for the NIXML root entries and DIOI
              (mappings/stock/ddj-t1_mapping_backup.tsi)
  --template  a Generic MIDI device with its DDCI/DDCO control list, i.e. the
              4113 DCDT definitions. Fetch once with:
                gh api repos/cmdr-editor/cmdr/contents/tests/traktor-ready/PIONEER_DDJ-T1_V103.tsi \
                   -H 'Accept: application/vnd.github.raw' > /tmp/pio.tsi
              (cmdr-editor/cmdr test fixture, GPL-3.0; the fixture itself is not committed. The generated .tsi embeds its control list, so check the licence before committing that file.)

Output is EXPERIMENTAL. Never presented as verified: only the user's rig
can verify it. Re-parse after writing (done automatically below).

Usage:
    python3 scripts/tsi_build_generic.py --out mappings/current/<name>_EXPERIMENTAL.tsi
"""
import argparse
import struct
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
from tsi_write import (load_tsi, write_tsi, split_frames, read_frame,  # noqa: E402
                       read_wide_string, write_wide_string, write_frame,
                       join_frames, rebuild_cmad)
from tsi_inspect import parse_tsi  # noqa: E402
from tsi_dump import cmd_name  # noqa: E402

REPO = Path(__file__).resolve().parent.parent
DEFAULT_STOCK = REPO / 'mappings/stock/ddj-t1_mapping_backup.tsi'
DEFAULT_TEMPLATE = Path('/tmp/pio.tsi')
DEFAULT_PORT = 'Launchpad Mini MK2'  # UNVERIFIED: set to the exact name Traktor shows

# Traktor FX-unit targets (cmdr MappingTargetDeck; stock FX2 rows confirm FX2 = 1).
TGT_FX1, TGT_FX2, TGT_FX3, TGT_FX4 = 0, 1, 2, 3
# Track targets for Mixer routing (Deck A/B/C/D).
DECK_A, DECK_B, DECK_C, DECK_D = 0, 1, 2, 3

# Interaction modes (cmdr MappingInteractionMode).
TRIGGER, TOGGLE, HOLD, DIRECT = 0, 1, 2, 3

# Command IDs (scripts/traktor_commands.json); names are asserted at build time.
CMD = {
    'mode': (2301, 'FX Unit Mode Selector'),
    'eff1': (362, 'Effect 1 Selector'),
    'eff2': (363, 'Effect 2 Selector'),
    'drywet': (365, 'Dry/Wet Adjust (FX Unit)'),
    'knob1': (366, 'Knob 1'),
    'knob2': (367, 'Knob 2'),
    'knob3': (368, 'Knob 3'),
    'unit_on': (369, 'Unit On (FX Unit)'),
    'btn1': (370, 'Button 1'),
    'btn2': (371, 'Button 2'),
    'store': (326, 'FX Store Preset'),
    'fx3_on': (338, 'FX Unit 3 On'),
    'fx4_on': (339, 'FX Unit 4 On'),
}

# Enum/float encodings: enums are raw uint32; floats are IEEE-754 bits.
def f32bits(v):
    return struct.unpack('>I', struct.pack('>f', v))[0]

# Traktor note naming: note 0 = C-1, so name = pitch + octave (floor(n/12)-1).
PITCH = ['C', 'C#', 'D', 'D#', 'E', 'F', 'F#', 'G', 'G#', 'A', 'A#', 'B']
def traktor_note(n):
    return f'Ch01.Note.{PITCH[n % 12]}{n // 12 - 1}'

# ---- the 4x4 proof-of-concept row table -----------------------------------
# SUPERSEDED: see the banner in the module docstring. Kept only as a record of the first build.
# Session notes (Launchpad MK2 layout, channel 1): row r (1 bottom..8 top),
# column c (1..8) -> note 10*r + c. Pads 41-44 are deliberately unassigned.
# Placeholder effect picks/values (user retunes): Traktor 3 positional indices.
EFF_SINGLE = 7    # Beatmasher 2      (FX3, Single)
EFF_SLOT1 = 6     # Gater             (FX4 Group slot 1)
EFF_SLOT2 = 29    # Tape Delay        (FX4 Group slot 2)
EFF_SLOT3 = 12    # Filter:92 LFO     (FX4 Group slot 3)
PLACEHOLDER = 0.5  # Dry/Wet and Knob 1-3 start value (float)

def preset_rows(pad, unit_tgt, mode_raw, eff_cmd, eff_raw, btn_cmd, label):
    """One trigger pad = the 'exact sound' recipe, top-down, FX Store Preset last."""
    rows = [
        (pad, CMD['mode'], DIRECT, unit_tgt, mode_raw, f'{label} mode'),
        (pad, eff_cmd, DIRECT, unit_tgt, eff_raw, f'{label} effect index {eff_raw}'),
        (pad, CMD['drywet'], DIRECT, unit_tgt, PLACEHOLDER, f'{label} dry/wet {PLACEHOLDER}'),
        (pad, CMD['knob1'], DIRECT, unit_tgt, PLACEHOLDER, f'{label} knob1 {PLACEHOLDER}'),
        (pad, CMD['knob2'], DIRECT, unit_tgt, PLACEHOLDER, f'{label} knob2 {PLACEHOLDER}'),
        (pad, CMD['knob3'], DIRECT, unit_tgt, PLACEHOLDER, f'{label} knob3 {PLACEHOLDER}'),
    ]
    if btn_cmd is None:  # Single: Unit On
        rows.append((pad, CMD['unit_on'], TOGGLE, unit_tgt, None, f'{label} unit on'))
    else:                # Group: Button N
        rows.append((pad, btn_cmd, TOGGLE, unit_tgt, None, f'{label} group slot on'))
    rows.append((pad, CMD['store'], TRIGGER, unit_tgt, None, f'{label} FX STORE PRESET (last)'))
    return rows

ROWS = []
# Row 1 (notes 11-14): the four effect slots.
ROWS += preset_rows(11, TGT_FX3, 1, CMD['eff1'], EFF_SINGLE, None,
                    'pad11 FX3 SINGLE')
ROWS += preset_rows(12, TGT_FX4, 0, CMD['eff1'], EFF_SLOT1, CMD['btn1'],
                    'pad12 FX4 GROUP slot1')
ROWS += preset_rows(13, TGT_FX4, 0, CMD['eff2'], EFF_SLOT2, CMD['btn2'],
                    'pad13 FX4 GROUP slot2')
ROWS += [
    (14, CMD['mode'], DIRECT, TGT_FX4, 0, 'pad14 FX4 GROUP mode'),
    (14, (364, 'Effect 3 Selector'), DIRECT, TGT_FX4, EFF_SLOT3,
     'pad14 FX4 GROUP slot3 effect'),
    (14, CMD['drywet'], DIRECT, TGT_FX4, PLACEHOLDER, 'pad14 FX4 dry/wet'),
    (14, CMD['knob1'], DIRECT, TGT_FX4, PLACEHOLDER, 'pad14 FX4 knob1'),
    (14, CMD['knob2'], DIRECT, TGT_FX4, PLACEHOLDER, 'pad14 FX4 knob2'),
    (14, CMD['knob3'], DIRECT, TGT_FX4, PLACEHOLDER, 'pad14 FX4 knob3'),
    (14, (372, 'Button 3'), TOGGLE, TGT_FX4, None, 'pad14 FX4 group slot3 on'),
    (14, CMD['store'], TRIGGER, TGT_FX4, None, 'pad14 FX4 FX STORE PRESET (last)'),
]
# Row 2 (notes 21-24): FX3 routing to decks A, C, B, D.
for pad, deck, lab in [(21, DECK_A, 'A'), (22, DECK_C, 'C'), (23, DECK_B, 'B'), (24, DECK_D, 'D')]:
    ROWS.append((pad, CMD['fx3_on'], TOGGLE, deck, None, f'FX3 routing to deck {lab}'))
# Row 3 (notes 31-34): FX4 routing to decks A, C, B, D.
for pad, deck, lab in [(31, DECK_A, 'A'), (32, DECK_C, 'C'), (33, DECK_B, 'B'), (34, DECK_D, 'D')]:
    ROWS.append((pad, CMD['fx4_on'], TOGGLE, deck, None, f'FX4 routing to deck {lab}'))


def build_cmai(binding_id, note, cmd, mode, target, value, comment, cmad_template):
    cmd_id, cmd_name_expected = cmd
    assert cmd_name(cmd_id) == cmd_name_expected, (cmd_id, cmd_name(cmd_id), cmd_name_expected)
    name = traktor_note(note)
    # Patch the template's header: AutoRepeat=0, Invert=0 (never Auto Repeat).
    buf = bytearray(cmad_template)
    struct.pack_into('>I', buf, 16, 0)
    struct.pack_into('>I', buf, 20, 0)
    raw = 0 if value is None else (f32bits(value) if isinstance(value, float) else value)
    cmad = rebuild_cmad(bytes(buf), target=target, interaction_mode=mode,
                        set_value_raw=raw, comment=comment,
                        cond1_id=0, cond1_value=0, cond2_id=0, cond2_value=0)
    cmai = struct.pack('>IIi', binding_id, 0, cmd_id) + write_frame('CMAD', cmad)
    return name, write_frame('CMAI', cmai)


def build_device(template_devi_payload, port, comment):
    """Return the DEVI payload: name + DDAT, with new DDPT/DDIC/DDCB."""
    name, off = read_wide_string(template_devi_payload, 0)
    assert name == 'Generic MIDI', name
    ddat_frame = read_frame(template_devi_payload, off)
    frames_tpl = split_frames(ddat_frame[1])
    tpl = dict(frames_tpl)
    # Template CMAD: first CMAI of the template Generic device.
    ddcb = [p for f, p in frames_tpl if f == 'DDCB'][0]
    cmai_tpl = None
    for fid, sub in split_frames(ddcb):
        if fid == 'CMAS':
            cnt = struct.unpack('>I', sub[:4])[0]
            first = split_frames(sub[4:])[0][1]
            cmai_tpl = first[12:]  # skip binding, mapping type, control id
            break
    cmad_tpl = split_frames(cmai_tpl)[0][1]
    assert cmad_tpl and struct.unpack('>I', cmad_tpl[4:8])[0] == 0, 'template must be a Button'

    cmai_frames, dcbm_frames = [], []
    for i, (note, cmd, mode, target, value, label) in enumerate(ROWS, start=1):
        assert 0 <= target <= 3
        name_ = traktor_note(note)
        cmai = build_cmai(i, note, cmd, mode, target, value, label, cmad_tpl)[1]
        cmai_frames.append(('CMAI', cmai[8:]))  # strip frame header; re-wrapped below
        dcbm_frames.append(('DCBM', struct.pack('>I', i) + write_wide_string(name_)))
    cmas = struct.pack('>I', len(cmai_frames)) + join_frames(cmai_frames)
    dcbm = struct.pack('>I', len(dcbm_frames)) + join_frames(dcbm_frames)
    new_ddcb = write_frame('CMAS', cmas) + write_frame('DCBM', dcbm)

    ddpt = write_wide_string(port) + write_wide_string(port)
    new = []
    for fid, payload in frames_tpl:
        if fid == 'DDIC':
            new.append(('DDIC', write_wide_string(comment)))
        elif fid == 'DDPT':
            new.append(('DDPT', ddpt))
        elif fid == 'DDCB':
            new.append(('DDCB', new_ddcb))
        else:
            new.append((fid, payload))
    ddat = join_frames(new)
    return write_wide_string('Generic MIDI') + write_frame('DDAT', ddat)


def build(stock, template, out, port):
    # 1) Template Generic device (DDCI/DDCO kept verbatim).
    tpl_devs = parse_tsi(str(template))
    assert any(d['Name'] == 'Generic MIDI' for d in tpl_devs), 'template has no Generic MIDI'
    tpl_raw = None
    import base64
    import xml.etree.ElementTree as ET
    for e in ET.parse(template).getroot().iter('Entry'):
        if e.get('Name') == 'DeviceIO.Config.Controller':
            tpl_raw = base64.b64decode(e.get('Value'))
    diom = [p for f, p in split_frames(tpl_raw) if f == 'DIOM'][0]
    devs = [p for f, p in split_frames(diom) if f == 'DEVS'][0]
    o, gen = 4, None
    for _ in range(struct.unpack('>I', devs[:4])[0]):
        f, p, o = read_frame(devs, o)
        if read_wide_string(p, 0)[0] == 'Generic MIDI':
            gen = p
    assert gen is not None

    # 2) Stock root: keep NIXML root and DIOI; replace DEVS with our single device.
    root, entries = load_tsi(str(stock))
    assert len(entries) == 1, 'expected one DeviceIO.Config.Controller entry'
    entry, stock_diom = entries[0]
    dioi = [p for f, p in split_frames(stock_diom) if f == 'DIOI'][0]
    new_devi = build_device(gen, port, 'Launchpad Mini MK2 4x4 PoC - EXPERIMENTAL (generated, untested on rig)')
    devs_payload = struct.pack('>I', 1) + write_frame('DEVI', new_devi)
    new_diom = write_frame('DIOI', dioi) + write_frame('DEVS', devs_payload)
    out.parent.mkdir(parents=True, exist_ok=True)
    write_tsi(root, [(entry, new_diom)], str(out))
    return out


def verify(path):
    devs = parse_tsi(str(path))
    assert len(devs) == 1, f'expected 1 device, got {len(devs)}'
    d = devs[0]
    assert d['Name'] == 'Generic MIDI', d['Name']
    assert not any(x['Name'].startswith('Pioneer.DDJ') for x in devs)
    assert len(d['Mappings']) == len(ROWS) == len(d['DCBM']), (len(d['Mappings']), len(ROWS), len(d['DCBM']))
    dcdt_names = {x['MidiNote'] for x in d['DCDT']}
    bind_names = {b['BindingId']: b['MidiNote'] for b in d['DCBM']}
    for m in d['Mappings']:
        c = m['CMAD']
        assert c['DeviceType'] == 4 and c['ControllerType'] == 0, m['BindingId']
        assert c['AutoRepeat'] == 0 and c['Invert'] == 0, ('auto repeat / invert set', m['BindingId'])
        assert c['Cond1Id'] == 0 and c['Cond2Id'] == 0, ('conditions set', m['BindingId'])
        assert c['Target'] in (0, 1, 2, 3), (m['BindingId'], c['Target'])
        assert bind_names[m['BindingId']] in dcdt_names, bind_names[m['BindingId']]
    return d


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--stock', default=str(DEFAULT_STOCK))
    ap.add_argument('--template', default=str(DEFAULT_TEMPLATE))
    ap.add_argument('--port', default=DEFAULT_PORT, help='exact Traktor MIDI port name (unverified)')
    ap.add_argument('--out', required=True)
    a = ap.parse_args()
    out = Path(a.out)
    assert out.suffix == '.tsi' and '_EXPERIMENTAL' in out.name, 'name must end with _EXPERIMENTAL.tsi'
    assert out.resolve() != Path(a.stock).resolve(), 'never overwrite stock'
    build(Path(a.stock), Path(a.template), out, a.port)
    d = verify(out)
    print(f'wrote {out}  device={d["Name"]} mappings={len(d["Mappings"])} '
          f'DCDT={len(d["DCDT"])} in={d.get("InPort")!r}')


if __name__ == '__main__':
    main()
