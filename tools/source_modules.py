"""Check symbolic module operands and their pinned LE relocation descriptors."""
from le import target_operand


def verify_module_relocations(code, span, image=None):
    expected = span["relocations"]
    if expected != sorted(expected) or len({row[0] for row in expected}) != len(expected):
        raise ValueError("Unsorted or duplicate module relocation sites")
    for site, kind, flags, obj, target in expected:
        if kind != 7 or flags not in (0, 16) or obj not in (1, 2, 3):
            raise ValueError("Unsupported module relocation")
        if not 0 <= site <= len(code) - 4 or target_operand(code, site) != target:
            raise ValueError(f"{span['source']}: generated relocation operand mismatch at {site:#x}")
    if image is not None:
        actual = []
        start, end = span["offset"], span["offset"] + span["size"]
        for page, records in enumerate(image.fixup_pages):
            for kind, flags, offset, obj in records:
                site = page * 4096 + offset
                if start <= site < end:
                    actual.append([site - start, kind, flags, obj, target_operand(image.payload, site)])
        if sorted(actual) != expected:
            raise ValueError(f"{span['source']}: reference LE relocation sites/targets differ")
