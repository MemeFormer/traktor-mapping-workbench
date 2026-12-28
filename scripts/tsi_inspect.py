#!/usr/bin/env python3
"""Read-only TSI (Traktor Settings Interface) inspector.

Parses the XML wrapper + base64 binary frame structure documented in
Super Xtreme Mapper's TSI-File-Format.md (itself based on CMDR).

Usage: python3 tsi_inspect.py <file.tsi> [--dump]
"""
import base64
import struct
import sys
import xml.etree.ElementTree as ET

# ---- frame helpers -------------------------------------------------------

def read_wide_string(buf, off):
    (n,) = struct.unpack_from('>I', buf, off)
    off += 4
    s = buf[off:off + n * 2].decode('utf-16-be', 'replace')
    return s, off + n * 2

def read_frame(buf, off):
    """Return (id, payload_bytes, next_off)."""
    fid = buf[off:off + 4].decode('ascii', 'replace')
    (size,) = struct.unpack_from('>I', buf, off + 4)
    return fid, buf[off + 8:off + 8 + size], off + 8 + size

def frames(buf):
    off = 0
    while off < len(buf):
        fid, payload, off = read_frame(buf, off)
        yield fid, payload

# ---- CMAD decoding -------------------------------------------------------

DEVICE_TYPES = {1: 'Proprietary_Synth', 2: 'Proprietary_Audio',
                3: 'Proprietary_Controller', 4: 'GenericMidi'}
CONTROLLER_TYPES = {0: 'Button', 1: 'FaderOrKnob', 2: 'Encoder', 65535: 'LED'}
INTERACTION_MODES = {0: 'Trigger', 1: 'Toggle', 2: 'Hold', 3: 'Direct',
                     4: 'Relative', 5: 'Increment', 6: 'Decrement',
                     7: 'Reset', 8: 'Output'}
MIDI_CONTROL_TYPES = {1: 'Button', 2: 'FaderOrKnob', 4: 'PushEncoder',
                      5: 'Encoder', 7: 'GenericIn', 8: 'Out', 16: 'Jog'}

def decode_cmad(payload):
    """Decode the canonical 30-field CMAD. Returns dict or None if short."""
    if len(payload) < 48:
        return None
    u = lambda o: struct.unpack_from('>I', payload, o)[0]
    i = lambda o: struct.unpack_from('>i', payload, o)[0]
    f = lambda o: struct.unpack_from('>f', payload, o)[0]
    d = {
        'DeviceType': u(0), 'ControllerType': u(4), 'InteractionMode': u(8),
        'Target': i(12), 'AutoRepeat': u(16), 'Invert': u(20),
        'SoftTakeover': u(24), 'RotarySensitivity': f(28),
        'RotaryAcceleration': f(32), 'HasValueUI': u(36),
        'ValueUIType': u(40), 'SetValueTo': f(44),
    }
    off = 48
    comment, off = read_wide_string(payload, off)
    d['Comment'] = comment
    rest = payload[off:]
    if len(rest) >= 4 * 17:
        keys = ['Cond1Id', 'Cond1Target', 'Cond1Value', 'Cond2Id',
                'Cond2Target', 'Cond2Value', 'LedMinCtrlType',
                'LedMinCtrlRange', 'LedMaxCtrlType', 'LedMaxCtrlRange',
                'LedMinMidi', 'LedMaxMidi', 'LedInvert', 'LedBlend',
                'UnknownValueUIType', 'Resolution', 'UseFactoryMap']
        for k, v in zip(keys, struct.unpack('>' + 'I' * 17, rest[:68])):
            d[k] = v
        d['TrailingBytes'] = len(rest) - 68
    else:
        d['TrailingBytes'] = len(rest)
    return d

# ---- device decoding -----------------------------------------------------

def decode_device(payload):
    """DEVI payload: [name wide string][DDAT frame]."""
    name, off = read_wide_string(payload, 0)
    dev = {'Name': name, 'DCDT': [], 'Mappings': [], 'DCBM': []}
    fid, ddat, _ = read_frame(payload, off)
    assert fid == 'DDAT', fid
    for fid2, p2 in frames(ddat):
        if fid2 == 'DDIF':
            dev['DeviceTarget'] = struct.unpack('>I', p2[:4])[0]
        elif fid2 == 'DDIV':
            ver, o = read_wide_string(p2, 0)
            dev['Version'] = ver
            dev['MappingFileRevision'] = struct.unpack('>I', p2[o:o + 4])[0]
        elif fid2 == 'DDIC':
            dev['Comment'], _ = read_wide_string(p2, 0)
        elif fid2 == 'DDPT':
            inp, o = read_wide_string(p2, 0)
            outp, _ = read_wide_string(p2, o)
            dev['InPort'], dev['OutPort'] = inp, outp
        elif fid2 == 'DDDC':
            for fid3, p3 in frames(p2):
                if fid3 == 'DDCI':
                    (count,) = struct.unpack('>I', p3[:4])
                    o = 4
                    for _ in range(count):
                        fid4, p4, o = read_frame(p3, o)
                        assert fid4 == 'DCDT', fid4
                        note, oo = read_wide_string(p4, 0)
                        mtype, mn, mx, enc, cid = struct.unpack_from('>IffIi', p4, oo)
                        dev['DCDT'].append({
                            'MidiNote': note, 'MidiControlType': mtype,
                            'Min': mn, 'Max': mx, 'EncoderMode': enc,
                            'ControlId': cid})
        elif fid2 == 'DDCB':
            for fid3, p3 in frames(p2):
                if fid3 == 'CMAS':
                    (count,) = struct.unpack('>I', p3[:4])
                    o = 4
                    for _ in range(count):
                        fid4, p4, o = read_frame(p3, o)
                        assert fid4 == 'CMAI', fid4
                        bind_id, mtype, ctrl_id = struct.unpack_from('>IIi', p4, 0)
                        cmad = None
                        for fid5, p5 in frames(p4[12:]):
                            if fid5 == 'CMAD':
                                cmad = decode_cmad(p5)
                        dev['Mappings'].append({
                            'BindingId': bind_id, 'MappingType': mtype,
                            'TraktorControlId': ctrl_id, 'CMAD': cmad})
                elif fid3 == 'DCBM':
                    (count,) = struct.unpack('>I', p3[:4])
                    o = 4
                    for _ in range(count):
                        fid4, p4, o = read_frame(p3, o)
                        assert fid4 == 'DCBM', fid4
                        bid, = struct.unpack_from('>I', p4, 0)
                        note, _ = read_wide_string(p4, 4)
                        dev['DCBM'].append({'BindingId': bid, 'MidiNote': note})
    return dev

def parse_tsi(path):
    tree = ET.parse(path)
    root = tree.getroot()
    devices = []
    for entry in root.iter('Entry'):
        if entry.get('Name') == 'DeviceIO.Config.Controller':
            raw = base64.b64decode(entry.get('Value'))
            for fid, p in frames(raw):
                if fid == 'DIOM':
                    for fid2, p2 in frames(p):
                        if fid2 == 'DEVS':
                            (count,) = struct.unpack('>I', p2[:4])
                            o = 4
                            for _ in range(count):
                                fid3, p3, o = read_frame(p2, o)
                                assert fid3 == 'DEVI', fid3
                                devices.append(decode_device(p3))
    return devices

# ---- reporting -----------------------------------------------------------

def main():
    path = sys.argv[1]
    dump = '--dump' in sys.argv
    devices = parse_tsi(path)
    print(f'=== {path} ===')
    print(f'Devices: {len(devices)}')
    for dev in devices:
        print(f"\n--- Device: {dev['Name']!r} ---")
        print(f"  Version: {dev.get('Version')} rev={dev.get('MappingFileRevision')}")
        print(f"  Comment: {dev.get('Comment')!r}")
        print(f"  Ports: In={dev.get('InPort')!r} Out={dev.get('OutPort')!r}")
        print(f"  DeviceTarget: {dev.get('DeviceTarget')}")
        print(f"  DCDT definitions: {len(dev['DCDT'])}")
        print(f"  Mappings (CMAI): {len(dev['Mappings'])}")
        print(f"  DCBM bindings: {len(dev['DCBM'])}")
        # DeviceType distribution across mappings
        from collections import Counter
        dt = Counter()
        ct = Counter()
        for m in dev['Mappings']:
            if m['CMAD']:
                dt[DEVICE_TYPES.get(m['CMAD']['DeviceType'], m['CMAD']['DeviceType'])] += 1
                ct[CONTROLLER_TYPES.get(m['CMAD']['ControllerType'], m['CMAD']['ControllerType'])] += 1
        print(f"  DeviceType distribution: {dict(dt)}")
        print(f"  ControllerType distribution: {dict(ct)}")
        # ControlId distribution in DCDT
        cids = Counter(d['ControlId'] for d in dev['DCDT'])
        print(f"  DCDT ControlId values: {sorted(cids.items())[:20]}")
        # MIDI note samples
        print(f"  DCDT sample: {dev['DCDT'][:5]}")
        print(f"  DCBM sample: {dev['DCBM'][:5]}")
        if dump:
            bindings = {b['BindingId']: b['MidiNote'] for b in dev['DCBM']}
            for m in dev['Mappings']:
                c = m['CMAD'] or {}
                print(f"    bind={m['BindingId']} midi={bindings.get(m['BindingId'])!r} "
                      f"type={m['MappingType']} ctrlId={m['TraktorControlId']} "
                      f"devType={DEVICE_TYPES.get(c.get('DeviceType'))} "
                      f"ctlType={CONTROLLER_TYPES.get(c.get('ControllerType'))} "
                      f"mode={INTERACTION_MODES.get(c.get('InteractionMode'))} "
                      f"target={c.get('Target')} comment={c.get('Comment')!r}")

if __name__ == '__main__':
    main()
