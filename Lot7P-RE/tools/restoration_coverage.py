"""Measure compiler and assembly instructions from an audited five-image build."""

from collections import Counter
import hashlib
import re

from build_c import REPLACEMENTS, c_attribution, c_byte_kinds
from build_dos_stub import STUB_SIZE
from verify import PATCH, RETAIL, TARGETS

START, END = "<!-- code-attribution:start -->", "<!-- code-attribution:end -->"
# Watcom hand assembly, indexed interrupt slots and Build's self-modifying loops and patchers.
KEEP = {
    # The full FDFS, DOSIO and DOSERROR assembly members.
    "src/game/double_to_float_bits.asm", "src/game/dos_buffer_read_write.asm",
    "src/game/dos_carry_to_errno.asm",
    # DOSGTIME and STK in the pinned Watcom 9.01 runtime.
    "src/game/get_dos_date.asm", "src/game/get_dos_time.asm",
    "src/game/save_stack_selector.asm", "src/game/stack_probe.asm",
    "src/game/check_stack_limit.asm", "src/game/stack_overflow.asm",
    "src/game/fill_pattern.asm", "src/game/compare_strings_words.asm",
    # Watcom 9.01 INT386XA includes the frame loaders and both dispatchers.
    "src/game/execute_dos_interrupt.asm", "src/game/load_interrupt_registers.asm",
    "src/game/execute_extended_interrupt.asm", "src/game/load_extended_interrupt_registers.asm",
    "src/game/interrupt_stubs.asm",
    # Gravis GF1INIT2 and GF1SEM. Preserve the incoming flags for LOOPNE
    # and the interrupt state across nested entries and pending callbacks.
    "src/game/voice_support_35b89.asm", "src/game/voice_support_35b9d.asm",
    "src/game/voice_support_35c03.asm", "src/game/voice_support_35c22.asm",
    "src/game/heap_allocate.asm", "src/game/heap_release.asm",
    "src/game/truncate_floating_integer.asm", "src/game/probe_fpu_generation.asm",
    # MATH387R. The two stack wrappers compile separately from C.
    "src/game/initialize_fpu_runtime.asm", "src/game/install_fpu_handler.asm",
    "src/game/build_fpu_interrupt_gate.asm", "src/game/install_fpu_vector.asm",
    "src/game/configure_machine_fpu.asm", "src/game/shutdown_fpu_runtime.asm",
    "src/game/restore_fpu_vector.asm", "src/game/update_fpu_machine_flags.asm",
    "src/game/floating_power.asm", "src/game/floating_integer_power.asm",
    "src/game/floating_exp_entry.asm", "src/game/floating_exponential.asm",
    # Watcom AMODF386 and I64TS386. The CS-relative power table is data.
    "src/game/runtime_decimal_digits.asm", "src/game/split_floating_fraction.asm",
    "src/game/runtime_output_and_digits.asm", "src/game/get_decimal_power_table.asm",
    "src/game/renderer_columns.asm", "src/game/renderer_patch_modes.asm",
    "src/game/renderer_patch_setup.asm", "src/game/renderer_span_3bbfa.asm",
    "src/game/renderer_span_3bd6c.asm",
}
OTHER, C, DATA, INLINE, ASM, HAND = range(6)

MNEMONICS = set("""
aaa aad aam aas adc add and arpl bsf bsr bswap bt btc btr bts call cbw cdq clc cld cli
cmc cmp cmpsb cmpsw cmpsd cwd cwde daa das dec div enter hlt idiv imul in inc insb insw
insd int int3 into iret iretd jmp jcxz jecxz lahf lar lds lea leave les lfs lgdt lgs
lidt lodsb lodsw lodsd loop loope loopne loopz loopnz lss mov movsb movsw movsd movsx
movzx mul neg nop not or out outsb outsw outsd pop popa popad popf popfd popfw push
pusha pushad pushf pushfd pushfw rcl rcr ret retn retf rol ror sahf sal sar sbb scasb
scasw scasd shl shld shr shrd sidt smsw stc std sti stosb stosw stosd sub test wait
xchg xlat xlatb xor
""".split())
MNEMONICS.update("""f2xm1 fabs fadd faddp fbld fbstp fchs fclex fcom fcomi fcomip fcomp
fcompp fcos fdecstp fdiv fdivp fdivr fdivrp ffree fiadd ficom ficomp fidiv fidivr
fild fimul fincstp finit fist fistp fisub fisubr fld fld1 fldcw fldenv fldl2e fldl2t
fldlg2 fldln2 fldpi fldz fmul fmulp fnclex fninit fnop fnsave fnstcw fnstenv fnstsw
fpatan fprem fprem1 fptan frndint frstor fsave fscale fsin fsincos fsqrt fst fstcw
fstenv fstp fstsw fsub fsubp fsubr fsubrp ftst fucom fucomi fucomip fucomp fucompp
fwait fxam fxch fxtract fyl2x fyl2xp1""".split())
MNEMONICS.update(p + c for p in ("j", "set") for c in
                 "a ae b be c e g ge l le na nae nb nbe nc ne ng nge nl nle no np ns nz o p pe po s z".split())
PREFIXES = set("cs ds es fs gs ss o16 o32 a16 a32 lock rep repe repne repz repnz".split())
DIRECTIVES = set("db dw dd dq dt times".split())
ROW = re.compile(r"^\s*\d+\s+([0-9A-F]{8})\s+(.*)$")
LABEL = re.compile(r"^(?:<\d+>\s*)*(?:[\w.$?]+:\s*)?")


def mnemonic(text):
    words = text.lower().split()
    return next((word.rstrip(",") for word in words if word not in PREFIXES), "")


def instruction_map(listing, size):
    """Use NASM's emitted offsets. One source line may span multiple listing rows."""
    rows, definitions = [], {}
    for line in listing.splitlines():
        match = ROW.match(line)
        if not match:
            # NASM strips comments when it lists a macro expansion. Recover
            # annotations only from an identical source line in its definition.
            if ";" in line:
                decl = re.match(r"^\s*(\d+)\s+(d[bwd]\s+[^;]+);\s*(.*)$", line)
                if decl:
                    definitions[decl[1], decl[2].strip()] = decl[3]
            continue
        offset = int(match[1], 16)
        parts = re.split(r"\s{2,}", match[2], maxsplit=1)
        source = LABEL.sub("", parts[1].strip(), count=1) if len(parts) > 1 else ""
        if source:
            if "<" in match[2] and ";" not in source:
                note = definitions.get((line.split()[0], source))
                if note:
                    source += " ; " + note
            rows.append((offset, source))
        elif not rows:
            raise ValueError("NASM listing starts with a continuation")
    if size and (not rows or rows[0][0]):
        raise ValueError("Incomplete NASM listing")
    labels = bytearray(size)
    operand = ""
    for i, (start, source) in enumerate(rows):
        end = rows[i + 1][0] if i + 1 < len(rows) else size
        if not 0 <= start <= end <= size:
            raise ValueError("Nonlinear NASM listing")
        code, _, note = source.partition(";")
        op = mnemonic(code)
        if op in DIRECTIVES:
            # Some NASM encodings use db for the opcode and a following dd
            # for the indexed displacement. Never infer code from raw bytes.
            part = op == "dd" and operand and (code.split()[1] in operand or
                                               "disp32" in operand or "imm32" in operand)
            encoded = op != "times" and (mnemonic(note) in MNEMONICS or note.strip().startswith("@code"))
            operand = note if encoded and op == "db" else ""
            if not (part or encoded):
                continue
        elif op not in MNEMONICS:
            raise ValueError(f"Unclassified NASM emission at {start:#x}: {source}")
        else:
            operand = ""
        if not 1 <= end - start <= 15:
            raise ValueError(f"Invalid instruction size at {start:#x}: {source}")
        labels[start:end] = bytes([ASM]) * (end - start)
    return labels


# Independently assembled entries into the end of a compiled routine.
# Require the entire suffix and carry through its per-byte inline accounting.
SHARED_RETURNS = {
    "src/game/wall_vertex_return.asm": ("src/game/angle_and_sqrt.asm", 345, bytes.fromhex("89d85e5a595bc3")),
    "src/game/acknowledge_audio_interrupt.asm": (
        "src/game/communications_interrupts.asm", 588, bytes.fromhex("ba2000000089d0ee0fa90fa1071f61cf")),
}


def shared_return_kinds(manifest, image, piece, blob, compiled, kinds):
    alias = manifest["assemblies"][piece["assembly"]]["source"]
    owner, site, tail = SHARED_RETURNS[alias]
    if owner not in compiled:
        return kinds
    pieces = {name: [p for p in image["pieces"] if manifest["assemblies"][p["assembly"]]["source"] == name]
              for name in (owner, alias)}
    if len(pieces[owner]) != 1 or pieces[alias] != [piece]:
        raise ValueError(f"Missing or duplicate shared return for {alias}")
    root = pieces[owner][0]
    start = root["offset"] + site
    if (root["start"] or root["size"] != site + len(tail) or piece["start"] or piece["size"] != len(tail)
            or piece["offset"] != start or kinds != bytes([ASM]) * len(tail)
            or compiled[owner].data[site:] != tail or blob[start:start+len(tail)] != tail):
        raise ValueError(f"Invalid shared return for {alias}")
    return c_byte_kinds(REPLACEMENTS[owner])[site:]


def retained_assembly(source, kinds):
    if source in KEEP:
        return kinds.replace(bytes([ASM]), bytes([HAND]))
    if source == "src/game/dos_close_open_helpers.asm":
        # DOSFILE ends after the second RET. The adjacent six-byte errno
        # setter is a separate C candidate in the same NASM source.
        if kinds != bytes([ASM]) * 36:
            raise ValueError("Incorrect DOSFILE or adjacent errno setter extent")
        return bytes([HAND]) * 30 + kinds[30:]
    return kinds


def measure(manifest, compiled, audit, images, native=None):
    """Only count actual placements in pinned files. The shared launcher occurs once."""
    cache, rows, used = {}, [], set()
    native = native or {}
    stub = instruction_map((audit / "dos-stub.lst").read_text(errors="replace"), STUB_SIZE)
    expected = c_attribution(manifest, compiled)
    for image, attribution in zip(manifest["images"], expected["images"]):
        version, program = image["version"], image["program"]
        path = (images if version == "shared" else images / version) / program
        blob = path.read_bytes()
        if len(blob) != image["size"] or hashlib.sha256(blob).hexdigest() != image["sha256"]:
            raise ValueError(f"Unverified image {path}")
        labels, linked = bytearray(len(blob)), bytearray(len(blob))
        if image["prefix_size"]:
            labels[:STUB_SIZE] = stub
        for piece in image["pieces"]:
            index = piece["assembly"]
            entry = manifest["assemblies"][index]
            source = entry["source"]
            if index not in cache:
                if source in compiled:
                    kinds = c_byte_kinds(REPLACEMENTS[source])
                else:
                    listing = (audit / f"assembly-{index:05}.lst").read_text(errors="replace")
                    kinds = retained_assembly(source, instruction_map(listing, entry["size"]))
                cache[index] = kinds
            start, count, offset = piece["start"], piece["size"], piece["offset"]
            kinds = cache[index][start:start + count]
            if len(kinds) != count or offset < 0 or offset + count > len(labels):
                raise ValueError(f"Invalid coverage slice for {source}")
            if source in SHARED_RETURNS:
                kinds = shared_return_kinds(manifest, image, piece, blob, compiled, kinds)
            if source in native:
                if start or not native[source].covers(compiled.get(source), entry["defines"],
                                                      blob[offset:offset+count]):
                    raise ValueError(f"WLINK bytes differ at {path}+{offset:#x}")
                used.add(source)
                linked[offset:offset+count] = bytes(kind in (C, INLINE, ASM, HAND) for kind in kinds)
            for at, kind in enumerate(kinds, offset):
                if kind:
                    if labels[at] not in (OTHER, kind):
                        raise ValueError(f"Conflicting coverage at {path}+{at:#x}")
                    labels[at] = kind
        counts = Counter(labels)
        for kind, key in ((C, "c_code_bytes"), (DATA, "c_data_bytes"),
                          (INLINE, "inline_assembly_instruction_bytes")):
            if counts[kind] != attribution[key]:
                raise ValueError(f"Incorrect {key} attribution in {path}")
        rows.append(dict(version=version, program=program, c=counts[C], c_data=counts[DATA],
                         asm=counts[ASM], hand=counts[HAND], inline=counts[INLINE], other=counts[OTHER],
                         wlink=linked.count(1)))
    if used != set(native):
        raise ValueError("Unused WLINK claim")
    counts = coverage_totals(rows)
    if counts["code"] + counts["c_data"] + counts["other"] != expected["total_file_bytes"]:
        raise ValueError("Inconsistent coverage denominator")
    return dict(images=rows, totals=counts)


def coverage_totals(rows):
    counts = {k: sum(row[k] for row in rows) for k in ("c", "c_data", "asm", "hand", "inline", "other", "wlink")}
    # Both current build modes supply all instructions from source.
    counts["precompiled"] = sum(row.get("precompiled", 0) for row in rows)
    counts["code"] = sum(counts[k] for k in ("c", "asm", "hand", "inline", "precompiled"))
    return counts


def progress_cell(count, total):
    """Render a percentage and a 24-cell bar, reserving empty and full for exact endpoints."""
    if total <= 0 or not 0 <= count <= total:
        raise ValueError("Inconsistent CODE attribution")
    ticks = round(192 * count / total)
    if 0 < count < total:
        ticks = min(191, max(1, ticks))
    full, part = divmod(ticks, 8)
    fill = "█" * full + (" ▏▎▍▌▋▊▉"[part] if part else "")
    return f"**{count / total:.3%}** `{fill.ljust(24, '░')}`"


def progress_table(report):
    """Count the shared launcher once in each edition and once in the overall audit."""
    rows = report["images"]
    expected = {("shared" if name == "75.EXE" else version, name) for version, name in TARGETS}
    if len(rows) != len(expected) or {(r["version"], r["program"]) for r in rows} != expected:
        raise ValueError("Expected both campaign and prologue pairs and one shared launcher")
    if coverage_totals(rows) != report["totals"]:
        raise ValueError("Inconsistent CODE attribution")

    def column(version):
        counts = coverage_totals([row for row in rows if row["version"] in (version, "shared")])
        total = counts["code"]
        return {
            "Restored C": progress_cell(counts["c"], total),
            "ASM to reconstruct": progress_cell(counts["asm"], total),
            "ASM to keep": progress_cell(counts["hand"] + counts["inline"], total),
            "WMAKE / WLINK": progress_cell(counts["wlink"], total),
            "Precompiled code": progress_cell(counts["precompiled"], total),
        }

    retail, update = column(RETAIL), column(PATCH)
    lines = ["| Measure | Retail 1.00 | Update (1994-11-04) |", "| --- | ---: | ---: |"]
    lines.extend(f"| {label} | {retail[label]} | {update[label]} |" for label in retail)
    return "\n".join(lines)


def readme_text(text, report):
    if text.count(START) != 1 or text.count(END) != 1 or text.index(START) > text.index(END):
        raise ValueError("Expected one Markdown attribution block")
    return (text.split(START)[0] + START + "\n\n" + progress_table(report) +
            "\n\n" + END + text.split(END)[1])
