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

# ---- CMAD field modification ------------------------------------------------

def modify_cmad_conditions(cmad_payload, cond2_id=None, cond2_target=None,
                           cond2_value=None, set_value_raw=None, cond1_value=None,
                           comment=None, target=None, cond1_id=None):
    if comment is not None or target is not None:
        return rebuild_cmad(cmad_payload, comment=comment, target=target,
                            set_value_raw=set_value_raw, cond1_id=cond1_id,
                            cond1_value=cond1_value, cond2_id=cond2_id,
                            cond2_value=cond2_value)
    """Modify CMAD fields in a CMAD payload. Returns new payload.
    CMAD layout: 12x uint32/float (48 bytes) + comment (wide string) +
    Cond1Id/Target/Value (12) + Cond2Id/Target/Value (12) + ...

    set_value_raw writes a raw uint32 bit pattern into SetValueTo (offset 44);
    Traktor stores enums (effect index, unit mode) as float-encoded integers,
    so e.g. effect 17 is stored as the float whose bits are 0x00000011."""
    buf = bytearray(cmad_payload)
    if set_value_raw is not None:
        struct.pack_into('>I', buf, 44, set_value_raw)
    # skip 48-byte header, then comment wide string
    _, off = read_wide_string(bytes(buf), 48)
    # Cond1: off..off+12, Cond2: off+12..off+24
    if cond1_value is not None:
        struct.pack_into('>I', buf, off + 8, cond1_value)
    cond2_off = off + 12
    if cond2_id is not None:
        struct.pack_into('>I', buf, cond2_off, cond2_id)
    if cond2_target is not None:
        struct.pack_into('>I', buf, cond2_off + 4, cond2_target)
    if cond2_value is not None:
        struct.pack_into('>I', buf, cond2_off + 8, cond2_value)
    return bytes(buf)

def modify_cmai_conditions(cmai_payload, **kwargs):
    """Modify conditions in a CMAI payload's CMAD frame. Returns new payload."""
    # CMAI: [BindingId(4)][MappingType(4)][TraktorControlId(4)][CMAD frame]
    prefix = cmai_payload[:12]
    fid, cmad_payload, _ = read_frame(cmai_payload, 12)
    assert fid == 'CMAD', fid
    new_cmad = modify_cmad_conditions(cmad_payload, **kwargs)
    return prefix + write_frame('CMAD', new_cmad)

def set_conditions_from_ddcb(ddcb_payload, modifications):
    """Apply condition modifications. modifications = {binding_id: kwargs}.
    Returns new DDCB payload."""
    new_frames = []
    for fid, payload in split_frames(ddcb_payload):
        if fid == 'CMAS':
            count, cmais = read_counted(payload)
            new_cmais = []
            for cfid, cpayload in cmais:
                assert cfid == 'CMAI'
                bid = cmai_binding_id(cpayload)
                if bid in modifications:
                    cpayload = modify_cmai_conditions(cpayload, **modifications[bid])
                new_cmais.append((cfid, cpayload))
            new_frames.append((fid, write_counted(new_cmais)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)

def set_conditions_from_ddat(ddat_payload, modifications):
    new_frames = []
    for fid, payload in split_frames(ddat_payload):
        if fid == 'DDCB':
            new_frames.append((fid, set_conditions_from_ddcb(payload, modifications)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)

def set_conditions_from_devi(devi_payload, modifications):
    name, off = read_wide_string(devi_payload, 0)
    prefix = devi_payload[:off]
    fid, ddat, _ = read_frame(devi_payload, off)
    assert fid == 'DDAT'
    new_ddat = set_conditions_from_ddat(ddat, modifications)
    return prefix + write_frame('DDAT', new_ddat)

def set_conditions_from_diom(diom_payload, modifications):
    new_frames = []
    for fid, payload in split_frames(diom_payload):
        if fid == 'DEVS':
            count, devis = read_counted(payload)
            new_devis = []
            for dfid, dpayload in devis:
                assert dfid == 'DEVI'
                new_devis.append((dfid, set_conditions_from_devi(dpayload, modifications)))
            new_frames.append((fid, write_counted(new_devis)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)

# ---- row cloning -------------------------------------------------------------

def rebuild_cmad(cmad_payload, target=None, set_value_raw=None, comment=None,
                 cond1_id=None, cond1_value=None, cond2_id=None, cond2_value=None,
                 interaction_mode=None):
    """Return a CMAD payload with individual fields replaced.

    The comment is a wide string that sits between the 48-byte header and the
    condition block, so when the comment length changes the trailing bytes are
    carried over verbatim and the condition offsets are recomputed."""
    cmad = bytes(cmad_payload)
    header = bytearray(cmad[:48])
    if target is not None:
        struct.pack_into('>i', header, 12, target)
    if interaction_mode is not None:
        struct.pack_into('>I', header, 8, interaction_mode)
    if set_value_raw is not None:
        struct.pack_into('>I', header, 44, set_value_raw)
    body = cmad[48:]
    old_comment, off = read_wide_string(body, 0)
    trailing = bytearray(body[off:])
    text = old_comment if comment is None else comment
    # `trailing` begins right after the comment's length prefix + UTF-16 text,
    # so the condition block starts at its offset 0
    cond_off = 0
    if cond1_id is not None:
        struct.pack_into('>I', trailing, cond_off, cond1_id)
    if cond1_value is not None:
        struct.pack_into('>I', trailing, cond_off + 8, cond1_value)
    if cond2_id is not None:
        struct.pack_into('>I', trailing, cond_off + 12, cond2_id)
    if cond2_value is not None:
        struct.pack_into('>I', trailing, cond_off + 20, cond2_value)
    return bytes(header) + write_wide_string(text) + bytes(trailing)


def clone_cmai(template_payload, new_binding_id, control_id=None, **cmad_fields):
    """Clone a CMAI payload: new binding ID, optionally a different Traktor
    command ID (offset 8) and different CMAD fields."""
    buf = bytearray(template_payload)
    struct.pack_into('>I', buf, 0, new_binding_id)
    if control_id is not None:
        struct.pack_into('>I', buf, 8, control_id)
    fid, cmad_payload, off = read_frame(bytes(buf), 12)
    assert fid == 'CMAD', fid
    new_cmad = rebuild_cmad(cmad_payload, **cmad_fields)
    return bytes(buf[:12]) + write_frame('CMAD', new_cmad)


def apply_edits_to_ddcb(ddcb_payload, remove_ids=frozenset(), modifications=None,
                        clones=(), unbind_ids=frozenset()):
    """One pass over a DDCB payload: drop rows, edit rows, append cloned rows and
    their DCBM control bindings."""
    modifications = modifications or {}
    # pass 1: capture clone templates before anything is removed
    templates = {}
    for fid, payload in split_frames(ddcb_payload):
        if fid != 'CMAS':
            continue
        _, cmais = read_counted(payload)
        for cfid, cpayload in cmais:
            templates[cmai_binding_id(cpayload)] = cpayload

    new_frames = []
    for fid, payload in split_frames(ddcb_payload):
        if fid == 'CMAS':
            _, cmais = read_counted(payload)
            kept = []

            def emit_clone(spec):
                src = templates.get(spec['src'])
                if src is None:
                    raise SystemExit(f"clone template binding {spec['src']} not found")
                control_id = spec.get('control_id')
                fields = {k: v for k, v in spec.items()
                          if k in ('target', 'set_value_raw', 'comment',
                                   'cond1_id', 'cond1_value', 'cond2_id',
                                   'cond2_value', 'interaction_mode')}
                kept.append(('CMAI', clone_cmai(src, spec['new_binding_id'],
                                                control_id, **fields)))

            for cfid, cpayload in cmais:
                bid = cmai_binding_id(cpayload)
                if bid in remove_ids:
                    continue
                # clones scheduled to sit immediately before this row
                for spec in clones:
                    if spec.get('insert_before') == bid:
                        emit_clone(spec)
                if bid in modifications:
                    cpayload = modify_cmai_conditions(cpayload, **modifications[bid])
                kept.append((cfid, cpayload))
            for spec in clones:
                if 'insert_before' not in spec:
                    emit_clone(spec)
            new_frames.append((fid, write_counted(kept)))
        elif fid == 'DCBM':
            _, dcbms = read_counted(payload)
            kept = []
            for dfid, dpayload in dcbms:
                bid = dcbm_binding_id(dpayload)
                if bid in remove_ids or bid in unbind_ids:
                    # unbind_ids: Traktor's "Reset" (n.a.) — the row survives
                    # with its command, but no control is bound to it any more
                    continue
                kept.append((dfid, dpayload))
            for spec in clones:
                payload_new = struct.pack('>I', spec['new_binding_id']) + \
                    write_wide_string(spec['control_name'])
                kept.append(('DCBM', payload_new))
            new_frames.append((fid, write_counted(kept)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)


def apply_edits_to_ddat(ddat_payload, **kwargs):
    new_frames = []
    for fid, payload in split_frames(ddat_payload):
        if fid == 'DDCB':
            new_frames.append((fid, apply_edits_to_ddcb(payload, **kwargs)))
        else:
            new_frames.append((fid, payload))
    return join_frames(new_frames)


def apply_edits_to_devi(devi_payload, **kwargs):
    _, off = read_wide_string(devi_payload, 0)
    prefix = devi_payload[:off]
    fid, ddat, _ = read_frame(devi_payload, off)
    assert fid == 'DDAT'
    return prefix + write_frame('DDAT', apply_edits_to_ddat(ddat, **kwargs))


def apply_edits_to_diom(diom_payload, **kwargs):
    new_frames = []
    for fid, payload in split_frames(diom_payload):
        if fid == 'DEVS':
            _, devis = read_counted(payload)
            new_devis = [(dfid, apply_edits_to_devi(dpayload, **kwargs))
                         for dfid, dpayload in devis]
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
    new_entries = []
    for entry, diom_payload in entries:
        new_diom = remove_bindings_from_diom(diom_payload, remove_ids)
        new_entries.append((entry, new_diom))
    write_tsi(root, new_entries, out_path)
    sys.path.insert(0, str(Path(__file__).parent))
    from tsi_inspect import parse_tsi
    before = parse_tsi(in_path)
    after = parse_tsi(out_path)
    return sum(len(d['Mappings']) for d in before) - sum(len(d['Mappings']) for d in after)

def set_conditions(in_path, out_path, modifications):
    """Set Cond2 fields on mappings. modifications = {binding_id: {cond2_id, cond2_target, cond2_value}}."""
    root, entries = load_tsi(in_path)
    new_entries = []
    for entry, diom_payload in entries:
        new_diom = set_conditions_from_diom(diom_payload, modifications)
        new_entries.append((entry, new_diom))
    write_tsi(root, new_entries, out_path)
    return len(modifications)

def edit_tsi(in_path, out_path, remove_ids=None, modifications=None, clones=None,
             unbind_ids=None):
    """Apply removals, condition/value modifications and cloned rows in one pass."""
    root, entries = load_tsi(in_path)
    new_entries = []
    for entry, diom_payload in entries:
        new_diom = apply_edits_to_diom(
            diom_payload,
            remove_ids=frozenset(remove_ids or ()),
            modifications=modifications or {},
            clones=clones or (),
            unbind_ids=frozenset(unbind_ids or ()),
        )
        new_entries.append((entry, new_diom))
    write_tsi(root, new_entries, out_path)

# ---- CLI ---------------------------------------------------------------------

def main():
    args = sys.argv[1:]
    in_path = args[0]
    out_path = args[1]
    remove_ids = set()
    modifications = {}
    clones = []
    unbind_ids = set()
    for i, a in enumerate(args):
        if a == '--unbind-bindings':
            unbind_ids = {int(x) for x in args[i + 1].split(',') if x.strip()}
        if a == '--remove-bindings':
            remove_ids = {int(x) for x in args[i + 1].split(',') if x.strip()}
        if a == '--set-cond2':
            # format: bindId:condId:target:value (repeatable)
            bid, cid, tgt, val = args[i + 1].split(':')
            modifications.setdefault(int(bid), {}).update({
                'cond2_id': int(cid), 'cond2_target': int(tgt), 'cond2_value': int(val)})
        if a == '--clone':
            # format: srcBind|newBind|cmdId|target|value|ControlName|comment
            #   cmdId / target / value may be empty to inherit from the template
            parts = args[i + 1].split('|')
            parts += [''] * (8 - len(parts))
            src, new_b, cmd_id, tgt, val, ctrl, cmt, before = parts[:8]
            extra = parts[8].split(',') if len(parts) > 8 and parts[8].strip() else []
            imode = parts[9] if len(parts) > 9 else ''
            spec = {
                'src': int(src),
                'new_binding_id': int(new_b),
                'control_name': ctrl,
            }
            if cmd_id.strip():
                spec['control_id'] = int(cmd_id)
            if tgt.strip():
                spec['target'] = int(tgt)
            if val.strip():
                spec['set_value_raw'] = int(val)
            if cmt.strip():
                spec['comment'] = cmt
            if before.strip():
                spec['insert_before'] = int(before)
            # optional 9th field: cond1id,cond1val,cond2id,cond2val (- means keep)
            names = ('cond1_id', 'cond1_value', 'cond2_id', 'cond2_value')
            for name, v in zip(names, extra):
                if v.strip() and v.strip() != '-':
                    spec[name] = int(v)
            if imode.strip() and imode.strip() != '-':
                spec['interaction_mode'] = int(imode)
            clones.append(spec)
        if a == '--set-comment':
            # format: bindId:comment text
            bid, text = args[i + 1].split(':', 1)
            modifications.setdefault(int(bid), {}).update({'comment': text})
        if a == '--set-value-raw':
            # format: bindId:int  (writes uint32 bit pattern into SetValueTo,
            # which Traktor uses for float-encoded enums such as effect index)
            bid, val = args[i + 1].split(':')
            modifications.setdefault(int(bid), {}).update({'set_value_raw': int(val)})
    if not remove_ids and not modifications and not clones and not unbind_ids:
        print('nothing to do: pass --remove-bindings, --set-cond2, --set-value-raw '
              'and/or --clone', file=sys.stderr)
        sys.exit(1)
    edit_tsi(in_path, out_path, remove_ids or None, modifications or None, clones or None,
             unbind_ids or None)
    print(f'wrote {out_path}')

if __name__ == '__main__':
    main()
