"""Report exact instruction-source coverage separately from generated data."""
import json

from build_powerslave import INPUTS, TARGETS
from object_sources import object_source_spans
from source_modules import BASE_INSTRUCTION_SOURCES, covered_source_spans, module_data_ranges
from dos_stub_sources import LOAD_BASE, STUB_SIZE, restored_le_padding, stub_source_bytes, stub_source_spans


def coverage():
    manifest = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    result = {}
    for release, *_ in TARGETS:
        spans = manifest[release]
        covered = covered_source_spans(spans)
        code_spans = [spans[source][:2] for source in BASE_INSTRUCTION_SOURCES if source not in covered]
        code_spans += [[row["offset"], row["size"]] for row in spans.get("extra_sources", [])]
        data_ranges = [row for span in spans.get("extra_sources", []) for row in module_data_ranges(span)]
        dispatch = sum(row["size"] for row in data_ranges if row["kind"] in ("dispatch_targets", "nullable_dispatch_targets"))
        alignment = sum(row["size"] for row in data_ranges if row["kind"] in ("alignment", "zero_alignment"))
        pitch = sum(row["size"] for row in data_ranges if row["kind"] == "midi_pitch_table")
        cases = sum(row["size"] for row in data_ranges if row["kind"] == "switch_values")
        emulator = sum(row["size"] for row in data_ranges if row["kind"] == "emu387_data")
        radix = sum(row["size"] for row in data_ranges if row["kind"] == "radix_digits")
        maps = sum(row["size"] for row in data_ranges if row["kind"] == "map_menu_data")
        powers = sum(row["size"] for row in data_ranges if row["kind"] == "bigint_powers")
        startup = sum(row["size"] for row in data_ranges if row["kind"].startswith("watcom_"))
        debugger = sum(row["size"] for row in data_ranges if row["kind"] == "debugger_signature")
        prefixes = sum(row["size"] for row in data_ranges if row["kind"] in ("command_line_prefixes", "dll_lx_signature_defaults", "title_skull_deadlines"))
        restored = sum(size for _, size in code_spans) - dispatch - alignment - pitch - cases - emulator - radix - maps - powers - startup - debugger - prefixes
        total = spans["code_object_size"]
        other_spans = object_source_spans(spans)
        objects = {}
        for obj in sorted({row["object"] for row in other_spans}):
            rows = [row for row in other_spans if row["object"] == obj]
            source_bytes = sum(row["size"] for row in rows)
            data_bytes = sum(data["size"] for row in rows for data in module_data_ranges(row))
            if obj == 3:
                # Legacy AngTable is already source-built in this object.
                source_bytes += spans["angle_table.asm"][1]
                data_bytes += spans["angle_table.asm"][1]
            size = spans["other_object_sizes"][str(obj)]
            stored = spans.get("other_object_stored_sizes", {}).get(str(obj), size)
            objects[str(obj)] = dict(object_bytes=size, stored_bytes=stored, source_bytes=source_bytes,
                                    instruction_source_bytes=source_bytes - data_bytes,
                                    data_and_alignment_bytes=data_bytes,
                                    source_percent=100 * source_bytes / stored)
        stub_bytes = stub_source_bytes(stub_source_spans())
        code_covered = sum(size for _, size in code_spans) == total
        other_covered = bool(objects) and all(info["source_bytes"] == info["stored_bytes"] for info in objects.values())
        result[release] = dict(instruction_source_bytes=restored, code_object_bytes=total,
                               instruction_percent=100 * restored / total,
                               generated_table_bytes=spans["angle_table.asm"][1],
                               generated_dispatch_table_bytes=dispatch,
                               generated_pitch_table_bytes=pitch,
                               generated_switch_value_bytes=cases,
                               generated_emulator_data_bytes=emulator,
                               generated_radix_digit_bytes=radix,
                               generated_map_record_bytes=maps,
                               generated_bigint_power_bytes=powers,
                               generated_startup_data_bytes=startup,
                               debugger_signature_bytes=debugger,
                               named_static_field_bytes=prefixes,
                               code_alignment_bytes=alignment,
                               other_object_sources=objects,
                               dos_stub_sources=dict(stored_bytes=STUB_SIZE,
                                   source_bytes=stub_bytes,
                                   header_source_bytes=LOAD_BASE,
                                   le_alignment_source_bytes=len(restored_le_padding()),
                                   instruction_source_bytes=sum(span["instruction_bytes"] for span in stub_source_spans())),
                               self_contained_executable=code_covered and other_covered and stub_bytes == STUB_SIZE)
    return result


if __name__ == "__main__":
    print(json.dumps(coverage(), indent=2))
