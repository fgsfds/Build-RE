"""Assemble and verify the reconstructed spans without the historical executables."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from build_powerslave import INPUTS, TARGETS, assemble, select_nasm
from watcom_metadata import restored_debug
from watcom_debug import encode_debug
from le_metadata import restored_layout, STUB_SIZE
from object_sources import object_source_spans
from source_modules import covered_source_spans, verify_covered_subspans, verify_module_relocations
from dos_stub_sources import restored_le_padding, restored_mz_header, stub_source_spans, verify_stub_code


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--nasm", help="NASM executable or absolute path")
    nasm = select_nasm(parser.parse_args().nasm)
    manifest = json.loads((INPUTS / "source-spans.json").read_text(encoding="utf-8"))
    with TemporaryDirectory(prefix="ps-source-", dir=Path.cwd()) as temporary:
        scratch = Path(temporary)
        for release, _, _, _, _, seed, shared_return in TARGETS:
            spans = manifest[release]
            covered = covered_source_spans(spans)
            symbols = spans["bindings"]
            bindings = {
                "random.asm": dict(SEED_A=seed, SEED_B=seed + 4, SEED_C=seed + 8),
                "angle.asm": dict(ANG_TABLE=symbols["ANG_TABLE"]),
                "angle_table.asm": {},
                "engine_math.asm": dict(
                    CODE_ORG=symbols["CODE_ORG"], SHARED_RETURN=shared_return,
                    SQRT_TABLE=symbols["SQRT_TABLE"], SQRT_BIAS=symbols["SQRT_TABLE"] - 2,
                    RECIP_TABLE=symbols["RECIP_TABLE"], FPU_TEMP=symbols["FPU_TEMP"],
                ),
            }
            total = 0
            for source, defines in bindings.items():
                offset, size, digest = spans[source]
                code = assemble(nasm, scratch, source, **defines)
                if (len(code), sha256(code).hexdigest()) != (size, digest):
                    raise ValueError(f"{release}/{source} at payload offset {offset:#x} failed verification")
                if source not in covered:
                    total += len(code)
            for span in spans.get("extra_sources", []):
                code = assemble(nasm, scratch, span["source"], **span["bindings"])
                if (len(code), sha256(code).hexdigest()) != (span["size"], span["sha256"]):
                    raise ValueError(f"{release}/{span['source']} failed verification")
                verify_module_relocations(code, span)
                verify_covered_subspans(spans, span, code)
                total += len(code)
            for span in object_source_spans(spans):
                code = assemble(nasm, scratch, span["source"], **span["bindings"])
                if (len(code), sha256(code).hexdigest()) != (span["size"], span["sha256"]):
                    raise ValueError(f"{release}/{span['source']} failed verification")
                verify_module_relocations(code, span)
                total += len(code)
            trailer = encode_debug(restored_debug(release))
            loader = restored_layout(release).loader(bytes(STUB_SIZE))
            print(f"{release}: verified {total:,} assembled bytes, {len(loader) - STUB_SIZE:,} generated LE bytes and {len(trailer):,} generated debug bytes")
        stub_spans = stub_source_spans()
        stub_total = len(restored_mz_header(stub_spans)) + len(restored_le_padding())
        for span in stub_spans:
            code = assemble(nasm, scratch, span["source"], **span["bindings"])
            verify_stub_code(code, span)
            stub_total += len(code)
        print(f"Shared DOS stub: verified {stub_total:,} source bytes (including generated MZ header and LE alignment) without reading the raw stub")


if __name__ == "__main__":
    main()
