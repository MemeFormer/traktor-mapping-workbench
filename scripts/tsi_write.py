#!/usr/bin/env python3
"""TSI writer: modify Traktor .tsi files programmatically.

Reads a .tsi, applies row-level edits (remove mappings by binding ID),
and writes a new .tsi. Unchanged frames are preserved as raw bytes;
only modified containers are re-serialized.

Usage:
    python3 tsi_write.py <in.tsi> <out.tsi> --remove-bindings 907,909,915,917

The output is EXPERIMENTAL until tested on the rig. Never overwrites
the input file.
"""
import base64
import struct
import sys
import xml.etree.ElementTree as ET
from pathlib import Path

# ---- low-level frame helpers ---------------------------------------------

def read_frame(buf, off):
    fid = buf[off:off + 4].decode('ascii')
    (size,) = struct.unpack_from('>I', buf, off + 4)
    return fid, buf[off + 8:off + 8 + size], off + 8 + size

def write_frame(fid, payload):
    return fid.encode('ascii') + struct.pack('>I', len(payload)) + payload

def split_frames(buf):
    """Split a payload into [(fid, payload)] preserving order."""
    out = []
    off = 0
    while off < len(buf):
        fid, payload, off = read_frame(buf, off)
        out.append((fid, payload))
    return out

def join_frames(frames):
    return b''.join(write_frame(fid, p) for fid, p in frames)

def read_wide_string(buf, off):
    (n,) = struct.unpack_from('>I', buf, off)
    off += 4
    return buf[off:off + n * 2].decode('utf-16-be'), off + n * 2

def write_wide_string(s):
    enc = s.encode('utf-16-be')
    return struct.pack('>I', len(s)) + enc

# ---- counted-list helpers -------------------------------------------------

def read_counted(buf):
    """Read [count][frame]* from a counted-list payload. Returns (count, [(fid,payload)])."""
    (count,) = struct.unpack_from('>I', buf, 0)
    frames = []
    off = 4
    for _ in range(count):
        fid, payload, off = read_frame(buf, off)
        frames.append((fid, payload))
    return count, frames

def write_counted(frames):
    return struct.pack('>I', len(frames)) + join_frames(frames)

# ---- CMAI / DCBM binding-ID extraction ------------------------------------

def cmai_binding_id(cmai_payload):
    (bid,) = struct.unpack_from('>I', cmai_payload, 0)
    return bid

def dcbm_binding_id(dcbm_payload):
    (bid,) = struct.unpack_from('>I', dcbm_payload, 0)
    return bid

# ---- tree surgery ----------------------------------------------------------

def remove_bindings_from_ddcb(ddcb_payload, remove_ids):
    """Remove CMAI rows and DCBM entries whose binding ID is in remove_ids.
    Returns (new_ddcb_payload, removed_count)."""
    removed = 0
    new_frames = []
    for fid, payload in split_frames(ddcb_payload):
        if fid == 'CMAS':
            count, cmais = read_counted(payload)
            kept = []
            for cfid, cpayload in cmais:
                assert cfid == 'CMAI'
                if cmai_binding_id(cpayload) in remove_ids:
                    removed += 1
                else:
                    kept.append((cfid, cpayload))
            new_frames.append((fid, write_counted(kept)))
        elif fid == 'DCBM':
            count, dcbms = read_counted(payload)
            kept = []
            for dfid, dpayload in dcbms:
                assert dfid == 'DCBM'
                if dcbm_binding_id(dpayload) in remove_ids:
                    pass  # drop orphaned binding
                else:
                    kept.append((dfid, dpayload))
            new_frames.append((fid, write_counted(kept)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames), removed

def remove_bindings_from_ddat(ddat_payload, remove_ids):
    new_frames = []
    for fid, payload in split_frames(ddat_payload):
        if fid == 'DDCB':
            new_payload, removed = remove_bindings_from_ddcb(payload, remove_ids)
            new_frames.append((fid, new_payload))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)

def remove_bindings_from_devi(devi_payload, remove_ids):
    name, off = read_wide_string(devi_payload, 0)
    prefix = devi_payload[:off]  # name bytes, preserved exactly
    fid, ddat, _ = read_frame(devi_payload, off)
    assert fid == 'DDAT'
    new_ddat = remove_bindings_from_ddat(ddat, remove_ids)
    return prefix + write_frame('DDAT', new_ddat)

def remove_bindings_from_diom(diom_payload, remove_ids):
    new_frames = []
    for fid, payload in split_frames(diom_payload):
        if fid == 'DEVS':
            count, devis = read_counted(payload)
            new_devis = []
            for dfid, dpayload in devis:
                assert dfid == 'DEVI'
                new_devis.append((dfid, remove_bindings_from_devi(dpayload, remove_ids)))
            new_frames.append((fid, write_counted(new_devis)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)

# ---- top-level read/write ---------------------------------------------------

def load_tsi(path):
    """Load a TSI file. Returns (xml_root, [(entry_name, diom_payload)])."""
    tree = ET.parse(path)
    root = tree.getroot()
    entries = []
    for entry in root.iter('Entry'):
        if entry.get('Name') == 'DeviceIO.Config.Controller':
            raw = base64.b64decode(entry.get('Value'))
            for fid, payload in split_frames(raw):
                if fid == 'DIOM':
                    entries.append((entry, payload))
    return root, entries

def write_tsi(root, entries, out_path):
    """Serialize back. entries = [(entry_element, new_diom_payload)]."""
    for entry, diom_payload in entries:
        raw = write_frame('DIOM', diom_payload)
        entry.set('Value', base64.b64encode(raw).decode('ascii'))
    tree = ET.ElementTree(root)
    tree.write(out_path, encoding='UTF-8', xml_declaration=True)

def remove_bindings(in_path, out_path, remove_ids):
    """Remove mappings with the given binding IDs. Returns count removed."""
    root, entries = load_tsi(in_path)
    total_removed = 0
    new_entries = []
    for entry, diom_payload in entries:
        # count removals by comparing CMAI counts before/after
        new_diom = remove_bindings_from_diom(diom_payload, remove_ids)
        new_entries.append((entry, new_diom))
    write_tsi(root, new_entries, out_path)
    # verify by re-parsing
    sys.path.insert(0, str(Path(__file__).parent))
    from tsi_inspect import parse_tsi
    before = parse_tsi(in_path)
    after = parse_tsi(out_path)
    total_removed = sum(len(d['Mappings']) for d in before) - sum(len(d['Mappings']) for d in after)
    return total_removed

# ---- CLI ---------------------------------------------------------------------

def main():
    args = sys.argv[1:]
    in_path = args[0]
    out_path = args[1]
    remove_ids = set()
    for i, a in enumerate(args):
        if a == '--remove-bindings':
            remove_ids = {int(x) for x in args[i + 1].split(',') if x.strip()}
    if not remove_ids:
        print('nothing to do: pass --remove-bindings ID,ID,...', file=sys.stderr)
        sys.exit(1)
    removed = remove_bindings(in_path, out_path, remove_ids)
    print(f'removed {removed} mapping rows -> {out_path}')

if __name__ == '__main__':
    main()
