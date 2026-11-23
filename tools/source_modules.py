"""Check symbolic module operands and their pinned LE relocation descriptors."""
from le import target_operand


def verify_module_relocations(code, span, image=None):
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
