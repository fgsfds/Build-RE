"""Check symbolic module operands and their pinned LE relocation descriptors."""
from le import target_operand


def module_data_ranges(span, code=None):
    """Validate separately attributed embedded data and alignment bytes."""
    ranges = span.get("data_ranges", [])
    end = 0
    relocation_sites = {row[0] for row in span["relocations"] if row[3] == 1}
    for row in ranges:
        start, size, kind = row["offset"], row["size"], row["kind"]
        if start < end or size <= 0 or start + size > span["size"]:
            raise ValueError("Overlapping or out-of-bounds module data ranges")
        end = start + size
        for relocation in span["relocations"]:
            site = relocation[0]
            if site < end and site + 4 > start:
                if kind == "alignment":
                    raise ValueError("Relocation operand intersects alignment instructions")
                if kind == "dispatch_targets" and (site < start or site + 4 > end or (site - start) % 4 or relocation[3] != 1):
                    raise ValueError("Relocation operand must match a complete dispatch slot with a code-pointer target")
        if kind == "dispatch_targets":
            if size % 4 or any(site not in relocation_sites for site in range(start, end, 4)):
                raise ValueError("Dispatch data must contain relocated code-pointer entries")
        elif kind == "alignment":
            if code is not None:
                cursor = start
                while cursor < end:
                    opcode = code[cursor]
                    if opcode == 0x90:
                        cursor += 1
                    elif opcode in (0x89, 0x8b) and cursor + 2 <= end:
                        modrm = code[cursor + 1]
                        if modrm >> 6 != 3 or ((modrm >> 3) & 7) != (modrm & 7):
                            raise ValueError("Alignment MOV changes a register")
                        cursor += 2
                    elif opcode == 0x8d and cursor + 3 <= end:
                        modrm = code[cursor + 1]
                        if modrm >> 6 != 1 or (modrm & 7) == 4 or ((modrm >> 3) & 7) != (modrm & 7) or code[cursor + 2] != 0:
                            raise ValueError("Alignment LEA changes a register")
                        cursor += 3
                    else:
                        raise ValueError("Unrecognized module alignment instruction")
        else:
            raise ValueError("Unknown module data range kind")
    return ranges


def verify_module_relocations(code, span, image=None):
    module_data_ranges(span, code)
    expected = span["relocations"]
    arity = len(expected[0]) if expected else 6
    if arity not in (5, 6) or any(len(row) != arity for row in expected):
        raise ValueError("Invalid module relocation descriptor")
    keys = [tuple(row) if arity == 6 else row[0] for row in expected]
    if expected != sorted(expected) or len(set(keys)) != len(expected):
        raise ValueError("Unsorted or duplicate module relocation sites")
    operands = {}
    for row in expected:
        site, kind, flags, obj, target = row[:5]
        if kind != 7 or flags not in (0, 16) or obj not in (1, 2, 3):
            raise ValueError("Unsupported module relocation")
        if not 0 <= site <= len(code) - 4 or target_operand(code, site) != target:
            raise ValueError(f"{span['source']}: generated relocation operand mismatch at {site:#x}")
        if site in operands and operands[site] != row[1:5]:
            raise ValueError("Conflicting module relocation operands")
        operands[site] = row[1:5]
        if arity == 6:
            absolute = span["offset"] + site
            if row[5] not in (absolute // 4096, (absolute + 3) // 4096):
                raise ValueError("Module relocation record belongs to an unrelated page")
    if image is not None:
        actual = []
        start, end = span["offset"], span["offset"] + span["size"]
        for page, records in enumerate(image.fixup_pages):
            for kind, flags, offset, obj in records:
                site = page * 4096 + offset
                if start <= site < end:
                    row = [site - start, kind, flags, obj, target_operand(image.payload, site)]
                    actual.append(row + [page] if arity == 6 else row)
        if sorted(actual) != expected:
            raise ValueError(f"{span['source']}: reference LE relocation sites/targets differ")
