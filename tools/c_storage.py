"""Compare complete OMF data contributions with the release catalogs."""
from dataclasses import replace
from hashlib import sha256
from struct import pack, unpack_from

from audio_random_data import DATA_SHA256 as RANDOM_DATA_SHA256
from c_literals import literal_index, module_at
import keyboard_data
import keyboard_header_retention
import keyboard_names
from mact_random_tail_data import random_tail_field, verify_fields as verify_random_tail
from compiler_buffer_residue import residue_fields, verify_fields as verify_residue
from omf_fixups import same_data_targets
from watcom_demand import address_ranges
from watcom_library_data import callback_sites


def data_fields(spans):
    for row in spans["extra_object_sources"]:
        if row["object"] == 3:
            yield row
    # This early source registration stores a payload offset and a separate
    # DGROUP binding. The caller needs its object-relative position.
    if "angle_table.asm" in spans:
        _, size, digest = spans["angle_table.asm"]
        yield dict(source="angle_table.asm", offset=spans["bindings"]["ANG_TABLE"],
                   size=size, sha256=digest, relocations=[])


def data_targets(debug, code_start, sections, definitions, private, externals, local_indices, fixups):
    """Check original ownership and scope before verifying the complete data section."""
    targets = same_data_targets(sections, definitions, private, externals, local_indices, fixups)
    if not targets:
        return {}
    owner = module_at(debug, 1, code_start, 1)
    data = {}
    for index, (segment, offset, name) in targets.items():
        key = owner, 3, 3 if index in local_indices else 2, name.encode("ascii")
        entries = [addr for addr, obj, mod, kind, label in debug.globals if (mod, obj, kind, label) == key]
        if len(entries) != 1:
            raise ValueError("Wrong data target owner or scope")
        data[index] = segment, offset, entries[0]
    return data


def callback_targets(debug, base, size, code, publics, private, externals, local_indices, fixups):
    """Resolve same-object function pointers by OMF scope and original entry."""
    wanted = {f.target[1] for f in fixups if f.segment != code and f.target[0] == 2}
    if not wanted:
        return {}
    owner = module_at(debug, 1, base, 1)
    targets = {}
    for index in wanted:
        if not 0 < index < len(externals):
            raise ValueError("Missing callback external")
        name = externals[index]
        local = index in local_indices
        sites = [off for idx, off, label in publics if idx == code and label == name]
        if len(sites) != 1 or not 0 <= sites[0] < size:
            raise ValueError("Expected a unique callback in this CODE contribution")
        off = sites[0]
        if ((code, off, name) in private) != local:
            raise ValueError("Wrong OMF callback scope")
        key = owner, 1, 5 if local else 4, name.encode("ascii")
        entries = [addr for addr, obj, mod, kind, label in debug.globals if (mod, obj, kind, label) == key]
        if entries != [base + off]:
            raise ValueError("Wrong callback entry or owner")
        targets[index] = name, base + off
    return targets


def aligned_strings(release, base, data, sections, fixups, index, *, pointer_segment=None):
    """Check every ASCIIZ literal and each reference from code or a verified pointer bank."""
    fields = sorted((at, text) for text, sites in literal_index(release).items()
                    for at in sites if base <= at < base + len(data))
    starts, gaps = set(), set()
    cursor = base
    for at, text in fields:
        if at != ((cursor + 3) & ~3) or data[at - base:at - base + len(text)] != text:
            raise ValueError("String alignment, contents or order differ")
        if at != cursor:
            gaps.add((cursor, at - cursor))
        starts.add(at - base)
        cursor = at + len(text)
    if not starts or base % 4 or cursor != base + len(data):
        raise ValueError("Incomplete aligned string block")
    used = set()
    for fixup in fixups:
        if fixup.target != (0, index):
            continue
        source = sections[fixup.segment]
        bank = (fixup.segment == pointer_segment and source["cls"] == "DATA"
                and source["name"] == "_DATA")
        if ((source["cls"] != "CODE" and not bank) or fixup.relative or (fixup.location, fixup.width) != (9, 4)
                or not 0 <= fixup.offset <= len(source["data"]) - 4):
            raise ValueError("Expected a direct reference to a string")
        addend = unpack_from("<i", source["data"], fixup.offset)[0] + fixup.displacement
        if addend not in starts:
            raise ValueError("Reference outside a string start")
        used.add(addend)
    if used != starts:
        raise ValueError("Unreferenced aligned strings")
    return gaps


def check_initializers(spans, base, data, fixups, constants, records, callbacks=None, *,
                       release=None, gaps=(), data_refs=None):
    """Require contiguous pinned fields, checking pointers relative to each field."""
    limit = base + len(data)
    fields = (row for row in data_fields(spans)
              if row["offset"] < limit
              and base < row["offset"] + row["size"])
    cursor = base
    pending = iter(sorted(fixups, key=lambda f: f.offset))
    fixup = next(pending, None)
    for row in sorted(fields, key=lambda f: f["offset"]):
        begin, end = row["offset"], row["offset"] + row["size"]
        if begin != cursor or not begin < end <= limit:
            raise ValueError("Initializer fields overlap or leave gaps")
        body = data[begin - base:end - base]
        local = []
        while fixup is not None and base + fixup.offset < end:
            local.append(replace(fixup, offset=base + fixup.offset - begin))
            fixup = next(pending, None)
        if records is not None and records(begin, len(body)) != row["relocations"]:
            raise ValueError("Data relocations differ from the LE loader")
        if local or row["relocations"]:
            if records is None or not local or not row["relocations"]:
                raise ValueError("Initializer needs matching OMF and LE relocations")
            check_pointer_field(row, body, local, constants, callbacks, data_refs)
        elif row["source"] == keyboard_header_retention.SOURCE and any(
                at <= begin and end <= at + size for at, size in gaps):
            # The restored scan-code declarations account only for bytes
            # skipped by the compiler between two verified name strings.
            bindings = row["bindings"]
            variant = keyboard_header_retention.VARIANTS.index(release)
            if bindings.get("TEXT_VARIANT") != variant:
                raise ValueError("Wrong keyboard declaration release")
            group = keyboard_header_retention.selected(variant, bindings.get("HEADER_RETENTION_PART"))
            keyboard_header_retention.verify_span(row, group.body)
            if sha256(group.body).hexdigest() != row["sha256"]:
                raise ValueError("Wrong keyboard declaration digest")
        elif row["source"] == "compiler_buffer_residue.s" and any(
                at <= begin and end <= at + size for at, size in gaps):
            # One gap can contain both a pinned metadata byte and residue.
            # Only a complete residue field inside the gap can vary.
            # Its exact historical contents remain part of the assembly build.
            ranges = row.get("data_ranges", [])
            if len(ranges) != 1 or ranges[0].get("release") != release:
                raise ValueError("Missing compiler residue provenance")
            verify_residue(row, ranges[0])
            original = residue_fields(release)[ranges[0]["field"]]
            if original.origin != begin or sha256(original.body).hexdigest() != row["sha256"]:
                raise ValueError("Invalid compiler residue digest or origin")
        elif sha256(body).hexdigest() != row["sha256"]:
            raise ValueError(f"Initializer mismatch in {row['source']} at {begin:#x}")
        cursor = end
    if cursor != limit or fixup is not None:
        raise ValueError("Incomplete initializer coverage")


def separate_random_tail(spans, base, size, section, release):
    """Require the published table and index, then a separate pinned retail field."""
    if release is None or section["name"] != "_DATA" or section["cls"] != "DATA":
        return False
    data = section["data"]
    tail = random_tail_field(release)
    end = base + len(data)
    if (not tail or end != tail.origin or size != len(data) + tail.size
            or sha256(data).hexdigest() != RANDOM_DATA_SHA256):
        return False
    rows = [row for row in data_fields(spans)
            if row["offset"] < base + size and end < row["offset"] + row["size"]]
    if len(rows) != 1 or len(rows[0].get("data_ranges", [])) != 1:
        return False
    if (rows[0]["offset"] != end or rows[0]["sha256"] != sha256(tail.body).hexdigest()
            or rows[0]["data_ranges"][0].get("release") != release):
        return False
    verify_random_tail(rows[0], rows[0]["data_ranges"][0], tail.body)
    return True


def verified_alignment(spans, base, size, section, has_pointers):
    """Accept only a complete, separately pinned linker alignment field."""
    end = base + len(section["data"])
    gap = base + size - end
    names = ("_DATA",) if has_pointers else ("CONST", "CONST2", "_DATA")
    if (section["name"] not in names or section["cls"] != "DATA"
            or not 0 < gap < 4 or (end + gap) % 4):
        return False
    rows = [field for field in data_fields(spans)
            if field["offset"] < end + gap and end < field["offset"] + field["size"]]
    if len(rows) != 1:
        return False
    field = rows[0]
    if (section["name"] == "_DATA" and not has_pointers
            and field.get("source") != "module_contribution_alignment.s"):
        return False
    ranges = field.get("data_ranges", [])
    return (field["offset"] == end and field["size"] == gap and not field["relocations"]
            and field["sha256"] == sha256(bytes(gap)).hexdigest()
            and len(ranges) == 1 and ranges[0].get("kind") == "zero_alignment"
            and ranges[0].get("boundary") == 4 and ranges[0].get("offset") == 0
            and ranges[0].get("size") == gap)


def verify_table(debug, spans, code_start, sections, fixups, records):
    """Bind a private, pointer-free CONST2 by its complete field and module."""
    indices = [i for i, s in enumerate(sections)
               if s and s["name"] == "CONST2" and s["data"]]
    if len(indices) != 1:
        raise ValueError("Expected a single nonempty CONST2")
    index, = indices
    section = sections[index]
    if section["cls"] != "DATA" or any(f.segment == index for f in fixups):
        raise ValueError("Expected fixed CONST2 bytes")
    owner = module_at(debug, 1, code_start, 1)
    data = section["data"]
    digest = sha256(data).hexdigest()
    starts = {f["offset"] for f in data_fields(spans)
              if f["size"] == len(data) and f["sha256"] == digest and not f["relocations"]}
    matches = []
    for _, (module, obj, base, size) in address_ranges(debug.segments):
        if module != owner or obj != 3 or base not in starts:
            continue
        if base + size > spans["other_object_stored_sizes"]["3"]:
            continue
        if size == len(data) or verified_alignment(spans, base, size, section, False):
            matches.append((base, size))
    if len(matches) != 1:
        raise ValueError("Expected one matching CONST2 contribution")
    base, size = matches[0]
    check_initializers(spans, base, data, (), {}, records)
    if records is not None and records(base, size):
        raise ValueError("Unexpected relocation in CONST2")
    return {index: base}


def check_pointer_field(field, data, fixups, constants, callbacks=None, data_refs=None):
    """Check pointers to verified constants, writable data or exact code entries."""
    # A page crossing has two records for the same four-byte operand.
    expected = {off: (kind, flags, obj, target)
                for off, kind, flags, obj, target, page in field["relocations"]}
    digest = sha256()
    pos = 0
    for fixup in sorted(fixups, key=lambda f: f.offset):
        method, index = fixup.target
        off = fixup.offset
        if (fixup.relative or (fixup.location, fixup.width) != (9, 4)
                or not pos <= off <= len(data) - 4):
            raise ValueError("Invalid initializer pointer fixup")
        addend = unpack_from("<i", data, off)[0] + fixup.displacement
        if method == 0 and index in constants:
            start, block = constants[index]
            if not 0 <= addend < len(block):
                raise ValueError("Pointer outside CONST")
            obj, address = 3, start + addend
        elif method == 2 and data_refs and index in data_refs:
            if addend or fixup.displacement or fixup.frame != (5, None):
                raise ValueError("Invalid named data initializer")
            obj, address = 3, data_refs[index]
        elif method == 2 and callbacks and index in callbacks:
            # Two aliases can share a RET. The typed field identifies which
            # one the compiler must name, even when both addresses match.
            name, address = callbacks[index]
            bindings = field.get("bindings", {})
            group = bindings.get("WATCOM_LIBRARY_FIELD_GROUP")
            if (addend or fixup.displacement or callback_sites(group).get(off) != name
                    or bindings.get(name) != address):
                raise ValueError("Wrong callback initializer")
            obj = 1
        else:
            raise ValueError("Unsupported initializer pointer target")
        if expected.pop(off, None) != (7, 16 if address > 0xffff else 0, obj, address):
            raise ValueError("Incorrect initializer pointer")
        digest.update(data[pos:off])
        digest.update(pack("<I", address))
        pos = off + 4
    digest.update(data[pos:])
    if expected or digest.hexdigest() != field["sha256"]:
        raise ValueError("Incomplete or incorrect pointer field")


def keyboard_layout(release, groups, actual, publics, pointers):
    """Prove the name bank, the Pause alignment gap and the final byte-sized scan code."""
    names = keyboard_names.restored_names(release)
    if (len(groups) != 3 or [s["name"] for _, s in actual] != ["CONST", "_DATA", "_BSS"]
            or actual[1][1]["cls"] != "DATA"):
        raise ValueError("Unexpected keyboard contributions")
    (text, _), (base, size), (bss, extent) = groups
    _, (data_index, data), (bss_index, state) = actual
    gap = len(keyboard_data.packed_part(0))
    vector = (gap + 3) & ~3
    bank = names.bank_offset - base
    last = len(state["data"]) - 1
    if (names.fields[0].offset != text or len(data["data"]) != size
            or size != bank + len(names.bank) + len(keyboard_data.packed_part(2))
            or (data_index, vector, "_oldkeyboardisr") not in publics
            or (data_index, bank, "_ScanStrings") not in publics
            or sorted(f.offset for f in pointers.get(data_index, ())) != list(range(bank, bank + len(names.bank), 4))
            or state["cls"] != "BSS" or (bss_index, last, "_KB_LastScan") not in publics
            or (bss + last) % 4 or extent != last + 4):
        raise ValueError("Wrong keyboard name bank, vector or scan byte")
    return data_index, (base + gap, vector - gap), bss_index


def verify_storage(debug, spans, code_start, sections, publics, fixups, *,
                   records=None, initialized_only=False, callbacks=None, data_targets=None, string_release=None,
                   include_private=False, random_release=None, keyboard=False):
    """Use CODE ownership to disambiguate duplicate basenames and public names."""
    owner = module_at(debug, 1, code_start, 1)
    stored = spans["other_object_stored_sizes"]["3"]
    groups = sorted((base, size) for _, (module, obj, base, size) in address_ranges(debug.segments)
                    if module == owner and obj == 3 and size
                    and (not initialized_only or base < stored))
    actual = [(i, s) for i, s in enumerate(sections)
              if s and s["cls"] in ("DATA", "BSS") and s["data"]]
    if not groups or len(groups) != len(actual):
        raise ValueError("Data contribution count differs")
    if any(a + n > b for (a, n), (b, _) in zip(groups, groups[1:])):
        raise ValueError("Overlapping data contributions")
    extent = spans["other_object_sizes"]["3"]
    locations = []
    indices = {i for i, _ in actual}
    code = {i for i, s in enumerate(sections) if s and s["cls"] == "CODE"}
    if any(s and s["data"] and i not in indices | code for i, s in enumerate(sections)):
        raise ValueError("Unexpected storage section")
    constants = {i: (base, s["data"]) for (base, _), (i, s) in zip(groups, actual, strict=True)
                 if s["name"] == "CONST" and s["cls"] == "DATA"}
    if string_release is not None and (len(constants) != 1 or records is None):
        raise ValueError("Expected one aligned string block with loader evidence")
    pointers = {}
    for fixup in fixups:
        if fixup.segment in code:
            continue
        if (records is None or fixup.segment not in indices
                or sections[fixup.segment]["name"] != "_DATA" or sections[fixup.segment]["cls"] != "DATA"):
            raise ValueError("Unexpected data fixup")
        pointers.setdefault(fixup.segment, []).append(fixup)
    if any(i not in indices | code for i, _, _ in publics):
        raise ValueError("Public outside a data contribution")
    pointer_segment = pause_gap = scan_bss = None
    if keyboard:
        if string_release is None or initialized_only:
            raise ValueError("Keyboard tables require aligned strings and complete BSS")
        pointer_segment, pause_gap, scan_bss = keyboard_layout(string_release, groups, actual, publics, pointers)
    for (base, size), (index, section) in zip(groups, actual, strict=True):
        data = section["data"]
        if base + size > extent:
            raise ValueError(f"Data outside DGROUP in {section['name']}")
        if len(data) != size:
            if not (index == scan_bss
                    or verified_alignment(spans, base, size, section, index in pointers)
                    or (index not in pointers and separate_random_tail(
                        spans, base, size, section, random_release))):
                raise ValueError(f"Data extent differs in {section['name']}")
            if records is not None and records(base + len(data), size - len(data)):
                raise ValueError("Unexpected relocation in linker alignment")
        if base >= stored:
            if section["cls"] != "BSS" or any(data):
                raise ValueError("Expected zero-filled BSS")
        else:
            if section["cls"] != "DATA" or base + size > stored:
                raise ValueError("Expected initialized data")
            gaps = (pause_gap,) if index == pointer_segment else ()
            if string_release is not None and index in constants:
                gaps = aligned_strings(string_release, base, data, sections, fixups, index,
                                       pointer_segment=pointer_segment)
            refs = {}
            for external, (segment, off, address) in (data_targets or {}).items():
                if segment == index:
                    if base + off != address:
                        raise ValueError("Moved writable data target")
                    refs[external] = address
            check_initializers(spans, base, data, pointers.get(index, ()), constants, records,
                               callbacks, release=string_release, gaps=gaps, data_refs=refs)
        for seg, off, name in publics:
            if seg == index:
                if not 0 <= off < len(data):
                    raise ValueError(f"Invalid public offset for {name}")
                locations.append((base + off, name))
    expected = [(address, name.decode("ascii")) for address, obj, module, _, name in debug.globals
                if module == owner and obj == 3 and (not initialized_only or address < stored)]
    if sorted(locations) != sorted(expected):
        raise ValueError("Public data names or offsets differ")
    verified = {index: base for index, (base, _) in constants.items()}
    if include_private and not initialized_only:
        # A function-local static may have a segment fixup and no PUBDEF.
        # Use only the module's completely verified data and BSS contributions.
        for (base, _), (index, section) in zip(groups, actual, strict=True):
            if (section["name"], section["cls"]) in (("_DATA", "DATA"), ("_BSS", "BSS")):
                verified[index] = base
    return verified
