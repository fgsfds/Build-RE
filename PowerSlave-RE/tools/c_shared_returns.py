"""Prove Watcom's common epilogues in both public orders, for verification only.

A partial translation unit can reuse exactly the same return instructions
with a different near-jump distance. Assemble the original, unchanged GAS
procedures in both orders. Never modify the compiler output or the LE image.
"""
from collections import Counter, defaultdict
from pathlib import Path
import re
from struct import unpack_from
import subprocess
import tempfile

from gnu_assembly import assemble_gnu, select_tools


BRANCH = re.compile(r"^ +\{disp32\} (jmp|je|jne|jl|jge|jle) (\w+)$", re.M)
OPCODE = {
    "jmp": b"\xe9", "je": b"\x0f\x84", "jne": b"\x0f\x85",
    "jl": b"\x0f\x8c", "jge": b"\x0f\x8d", "jle": b"\x0f\x8e",
}
# Optional local stack release, saved registers and a near return.
RETURN = re.compile(rb"(?:\x83\xc4(.))?([\x58-\x5b\x5d-\x5f]+)(?:\xc3|\xc2(..))", re.S)


def check_return(code):
    match = RETURN.fullmatch(code)
    if not match:
        raise ValueError("Expected a complete shared return")
    release, pops, args = match.groups()
    if (len(set(pops)) != len(pops)
            or release and (not 0 < release[0] < 128 or release[0] % 4)
            or args and (args == b"\0\0" or int.from_bytes(args, "little") % 4)):
        raise ValueError("Invalid shared return stack cleanup")


def split_procedures(text, names, selected):
    """Mark only explicit near transfers into another selected procedure."""
    labels = "|".join(map(re.escape, names))
    pieces = re.split(rf"(?m)^(?=(?:{labels}|ps_module_end):$)", text)
    if len(pieces) != len(names) + 2 or not pieces[-1].startswith("ps_module_end:"):
        raise ValueError("Missing or duplicate assembly procedure")
    bodies = dict(zip(names, pieces[1:-1], strict=True))
    owners = {}
    for name, body in bodies.items():
        if not body.startswith(name + ":\n"):
            raise ValueError("Assembly procedure order disagrees with debug records")
        for label in re.findall(r"^(\w+):$", body, re.M):
            if label in owners:
                raise ValueError("Ambiguous assembly label")
            owners[label] = name

    transfers = []
    for name in selected:
        def mark(match):
            mnemonic, label = match.groups()
            other = owners.get(label)
            if other == name or other not in selected:
                return match[0]
            marker = f"ps_shared_return_{len(transfers)}"
            transfers.append((name, marker, mnemonic, other, label))
            return marker + ":\n" + match[0]

        bodies[name] = BRANCH.sub(mark, bodies[name])
    return pieces[0], bodies, pieces[-1], transfers


def assemble_order(directory, tools, bindings, text):
    source = directory / "order.s"
    source.write_text(text, encoding="ascii")
    data = assemble_gnu(source, directory, bindings, tools=tools)
    symbols = subprocess.check_output(
        [tools["nm"], "-P", "--defined-only", str(directory / "gnu-module.linked")], text=True)
    offsets = {}
    for line in symbols.splitlines():
        fields = line.split()
        if len(fields) >= 3 and fields[1].upper() == "T":
            name = fields[0]
            if name in offsets:
                raise ValueError("Duplicate assembly symbol")
            offsets[name] = int(fields[2], 16) - bindings["CODE_ORG"]
    return data, offsets


def boundaries(publics, size):
    names = [name for _, name in publics]
    starts = [start for start, _ in publics]
    if (not starts or starts[0] or starts[-1] >= size or len(set(names)) != len(starts)
            or starts != sorted(set(starts))):
        raise ValueError("Expected distinct, ordered procedure boundaries")
    return dict(zip(names, zip(starts, starts[1:] + [size], strict=True), strict=True))


def prove_transfer(transfer, original, ordered, raw, occupied, fixed_calls=()):
    caller, marker, mnemonic, owner, target = transfer
    opcode = OPCODE[mnemonic]
    width = len(opcode) + 4

    def location(layout):
        data, symbols, limits = layout
        a, b = limits[caller]
        x, y = limits[owner]
        site, tail = symbols[marker], symbols[target]
        if (not a <= site <= b - width or not x < tail < y
                or data[site:site + len(opcode)] != opcode
                or site + width + unpack_from("<i", data, site + len(opcode))[0] != tail):
            raise ValueError("Invalid shared return instruction or destination")
        return site - a, tail - x, data[tail:y]

    expected = location(original)
    if location(ordered) != expected:
        raise ValueError("Shared return changed owner offset or cleanup")
    within, _, suffix = expected
    data, symbols, _ = ordered
    site, tail = symbols[marker], symbols[target]
    # A jump to an unchanged CALL and register pops keeps its ordinary
    # byte comparison. No different instruction is accepted for this case.
    if (tail + 1 in fixed_calls and suffix[:1] == b"\xe8"
            and mnemonic == "jmp" and original[1][marker] == site
            and original[1][target] == tail):
        check_return(suffix[5:])
        if (not occupied.isdisjoint(range(site, site + width))
                or raw[site:site + width] != original[0][site:site + width]
                or raw[tail:tail + 1] != suffix[:1]
                or raw[tail + 5:tail + len(suffix)] != suffix[5:]
                or tail in occupied
                or not occupied.isdisjoint(range(tail + 5, tail + len(suffix)))):
            raise ValueError("Changed fixed tail call or jump")
        return None
    check_return(suffix)
    for start, size in ((site, width), (tail, len(suffix))):
        if (not occupied.isdisjoint(range(start, start + size))
                or raw[start:start + size] != data[start:start + size]):
            raise ValueError("Shared return differs from the compiler object or overlaps a fixup")
    return within, data[site:site + width]


def dispatch_preambles(bodies, ref_limits, got_limits):
    """Keep a following switch table with its unselected public in either order.

    First separate only the symbolic directives. The caller must verify the
    exact split against the original LE relocations and dispatch instructions.
    """
    prefixes, markers = {}, {}
    names = list(ref_limits)
    pads = ("", "    nop\n", "    {load} mov eax, eax\n", "    {disp8} lea eax, [eax]\n")
    for i, name in enumerate(names):
        if name not in got_limits:
            continue
        lo, hi = ref_limits[name]
        start, stop = got_limits[name]
        suffix = (hi - lo) - (stop - start)
        if not suffix:
            continue
        count, pad = divmod(suffix, 4)
        if count < 2 or i + 1 == len(names) or names[i + 1] in got_limits:
            raise ValueError(f"Assembly boundary mismatch for {name}")
        body = bodies[name]
        match = re.search(r"(?m)^" + re.escape(pads[pad])
                          + rf"(?:\w+:\n    \.long \w+\n){{{count}}}\Z", body)
        if not match:
            raise ValueError(f"Expected an aligned switch table after {name}")
        marker = f"ps_dispatch_start_{i}"
        markers[name] = marker
        bodies[name] = body[:match.start()] + marker + ":\n"
        prefixes[names[i + 1]] = match[0]
    return prefixes, markers


def verify(source, bindings, reference, ref_pubs, raw, got_pubs, fixups, selected, expected, *,
           dispatch_end=None):
    """Return only instructions proved in the exact assembly and compiler layouts."""
    # PAUL begins with the typed DrawTheMap data in both assembly orders.
    # The C object contains procedures only. Never count the data as code.
    lead = b""
    if ref_pubs and ref_pubs[0][0]:
        from map_menu_data import packed_records
        lead = packed_records()
        if ref_pubs[0][0] != len(lead) or not reference.startswith(lead):
            raise ValueError("Unverified data before first assembly procedure")
    size = len(lead)
    ref_limits = boundaries([(a - size, n) for a, n in ref_pubs], len(reference) - size)
    got_limits = boundaries(got_pubs, len(raw))
    if (set(selected) != got_limits.keys() or len(selected) != len(got_limits)
            or not got_limits.keys() <= ref_limits.keys()):
        raise ValueError("Shared returns require all compiler entries")
    head, bodies, end, transfers = split_procedures(
        source.read_text(encoding="ascii"), ref_limits, got_limits)
    if lead and not head.endswith('    .include "map_menu.generated.inc"\n'):
        raise ValueError("Missing typed DrawTheMap table")
    # PE/COFF GAS suppresses symbols starting with L as private labels.
    # Keep the public boundaries visible to nm in both verification builds.
    head += "".join(f".globl {name}\n" for name in ref_limits if name.startswith("L"))
    if type(expected) is not int or expected <= 0 or len(transfers) != expected:
        raise ValueError("Unexpected number of shared returns")
    prefixes, markers = {}, {}
    if dispatch_end is not None:
        prefixes, markers = dispatch_preambles(bodies, ref_limits, got_limits)
    ordered = [*got_limits, *(name for name in ref_limits if name not in got_limits)]
    tools = select_tools()
    with tempfile.TemporaryDirectory() as scratch:
        def assemble(names, limits):
            text = head + "".join(prefixes.get(n, "") + bodies[n] for n in names) + end
            data, symbols = assemble_order(Path(scratch), tools, bindings, text)
            if lead:
                if not data.startswith(lead):
                    raise ValueError("Changed DrawTheMap data while reordering procedures")
                data = data[size:]
                symbols = {name: off - size for name, off in symbols.items()}
            for name, (start, stop) in limits.items():
                lo, hi = ref_limits[name]
                if name in markers:
                    a, b = got_limits[name]
                    if symbols.get(markers[name]) != start + b - a:
                        raise ValueError(f"Moved dispatch boundary for {name}")
                elif stop - start != hi - lo:
                    raise ValueError(f"Assembly boundary mismatch for {name}")
                if symbols.get(name) != start:
                    raise ValueError(f"Assembly boundary mismatch for {name}")
            return data, symbols, limits

        original = assemble(ref_limits, ref_limits)
        if original[0] != reference[size:]:
            raise ValueError("Marked assembly changed the original image")
        alternate = assemble(ordered, got_limits)
    uses = Counter(p for f in fixups for p in range(f.offset, f.offset + f.width))
    occupied = set(uses)
    if any(x != y and i not in occupied for i, (x, y) in
           enumerate(zip(raw, alternate[0][:len(raw)], strict=True))):
        raise ValueError("Compiler order differs from assembly outside OMF fixups")
    # The unchanged InitEnergyTile jump ends at ClearCinemaSeen's
    # external memset. Only one relative OMF fixup can own its operand.
    # The normal link pass must still resolve that call and compare it.
    fixed_calls = {
        f.offset for f in fixups
        if lead and f.relative and f.location == 9 and f.width == 4
        and f.target[0] == 2 and f.displacement == 0
        and raw[f.offset:f.offset + 4] == bytes(4)
        and all(uses[i] == 1 for i in range(f.offset, f.offset + 4))
    }
    result = defaultdict(list)
    for transfer in transfers:
        proof = prove_transfer(transfer, original, alternate, raw, occupied, fixed_calls)
        if proof is not None:
            result[transfer[0]].append(proof)
    for name, marker in markers.items():
        start, end = ref_limits[name]
        if dispatch_end(start + size, end + size, result.get(name, ())) != original[1][marker] + size:
            raise ValueError(f"Unproved dispatch boundary for {name}")
    return result


def compare(got, reference, transfers):
    """Use the second exact encoding only at a proved branch instruction."""
    cursor = 0
    for start, instruction in transfers:
        end = start + len(instruction)
        if (start < cursor or got[cursor:start] != reference[cursor:start]
                or got[start:end] != instruction):
            return False
        cursor = end
    return got[cursor:] == reference[cursor:]
