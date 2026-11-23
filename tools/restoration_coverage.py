"""Report exact instruction-source coverage separately from generated data."""
import json

from build_powerslave import INPUTS, TARGETS
from source_modules import module_data_ranges


def coverage():
    manifest = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    result = {}
    for release, *_ in TARGETS:
        spans = manifest[release]
        code_spans = [spans[source][:2] for source in ("random.asm", "angle.asm", "engine_math.asm")]
        code_spans += [[row["offset"], row["size"]] for row in spans.get("extra_sources", [])]
        end = 0
        for offset, size in sorted(code_spans):
            if offset < end or size <= 0 or offset + size > spans["code_object_size"]:
                raise ValueError(f"{release}: overlapping or out-of-bounds code coverage")
            end = offset + size
        data_ranges = [row for span in spans.get("extra_sources", []) for row in module_data_ranges(span)]
        dispatch = sum(row["size"] for row in data_ranges if row["kind"] == "dispatch_targets")
        alignment = sum(row["size"] for row in data_ranges if row["kind"] == "alignment")
        restored = sum(size for _, size in code_spans) - dispatch - alignment
        total = spans["code_object_size"]
        result[release] = dict(instruction_source_bytes=restored, code_object_bytes=total,
                               instruction_percent=100 * restored / total,
                               generated_table_bytes=spans["angle_table.asm"][1],
                               generated_dispatch_table_bytes=dispatch,
                               code_alignment_bytes=alignment,
                               self_contained_executable=False)
    return result


if __name__ == "__main__":
    print(json.dumps(coverage(), indent=2))
