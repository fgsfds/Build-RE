"""DOS setup buffer and historical inclusive errno bound with named pointers.

Source-family distinctions and licenses: docs/SETUP-ERRNO-DATA.md.
"""
from dataclasses import dataclass
from functools import lru_cache
from hashlib import sha256
import json
from pathlib import Path
from struct import pack

from pointer_bank_data import RELEASES, keys, require

CATALOG = Path(__file__).resolve().parent / "inputs" / "setup-errno.json"
ERROR_NAMES = tuple("errno_" + name + "_message" for name in
                    ("ok", "enoent", "e2big", "enoexec", "ebadf", "enomem", "eacces", "eexist",
                     "exdev", "einval", "enfile", "emfile", "enospc", "edom", "erange", "edeadlk"))


@dataclass(frozen=True)
class RuntimeData:
    source: str
    offset: int
    body: bytes
    bindings: dict
    relocations: list


@lru_cache(maxsize=6)
def default_data(kind, release):
    return runtime_data(kind, release, json.loads(CATALOG.read_text(encoding="ascii")))


def runtime_data(kind, release, catalog=None):
    require(kind in ("setup_filename_buffer", "watcom_errno_data") and release in RELEASES, "Unknown setup/errno variant")
    if catalog is None:
        return default_data(kind, release)
    keys(catalog, ("format_version", "upstream", "dos_dgroup_sha256", "setup_buffer", "errno_table", "releases"))
    require(catalog["format_version"] == 1, "Invalid setup/errno catalog version")
    keys(catalog["upstream"], ("setup", "errno"))
    setup_source, errno_source = catalog["upstream"]["setup"], catalog["upstream"]["errno"]
    keys(setup_source, ("repository", "path", "blob", "excerpt_sha256", "license"))
    keys(errno_source, ("repository", "path", "commit", "blob", "excerpt_sha256", "license"))
    require((setup_source["blob"], setup_source["license"], errno_source["blob"], errno_source["license"]) ==
            ("ef680f64f34ed6a87d0e8593ab48173131e7b08e", "GPL-2.0-or-later",
             "16cc895b4950e7808f30e63c970455b5029865f0", "Sybase Open Watcom Public License 1.0"),
            "Setup/errno provenance differs")
    require(catalog["setup_buffer"] == dict(symbol="_setupfilename", type="char[128]", capacity=128, initial_text="SETUP.CFG"),
            "DOS setup buffer declaration differs")
    keys(catalog["releases"], RELEASES)
    placements = catalog["releases"][release]
    keys(placements, ("setup", "errno"))
    if kind == "setup_filename_buffer":
        placement = placements["setup"]
        keys(placement, ("offset", "size", "sha256"))
        body = b"SETUP.CFG\0" + bytes(128 - 10)
        bindings, relocations, source = {"CODE_ORG": placement["offset"]}, [], "setup_filename_data.s"
    else:
        declaration = catalog["errno_table"]
        keys(declaration, ("bound_symbol", "bound_type", "inclusive_maximum", "pointer_symbol", "pointer_type", "messages"))
        require((declaration["bound_symbol"], declaration["bound_type"], declaration["inclusive_maximum"],
                 declaration["pointer_symbol"], declaration["pointer_type"]) ==
                ("_sys_nerr", "int32", 15, "_sys_errlist", "Object3 ASCIIZ pointer32") and
                len(declaration["messages"]) == 16, "DOS errno declaration differs")
        for name, message in zip(ERROR_NAMES, declaration["messages"]):
            keys(message, ("symbol", "text"))
            require(message["symbol"] == name and isinstance(message["text"], str) and message["text"] and
                    all(32 <= ord(c) < 127 for c in message["text"]), "Invalid named errno message")
        placement = placements["errno"]
        keys(placement, ("offset", "size", "sha256", "relocations", "bound", "pointers", "targets"))
        keys(placement["targets"], ERROR_NAMES)
        targets = [placement["targets"][name] for name in ERROR_NAMES]
        require(all(type(target) is int and 0 < target < 65536 for target in targets) and len(set(targets)) == 16,
                "Errno message address inventory differs")
        body = pack("<i16I", 15, *targets)
        origin = placement["offset"]
        require(placement["bound"] == dict(offset=origin, size=4, value=15, sha256=sha256(body[:4]).hexdigest()) and
                placement["pointers"] == dict(offset=origin + 4, size=64, sha256=sha256(body[4:]).hexdigest()),
                "Errno field boundaries differ")
        relocations = [[4 + index * 4, 7, 0, 3, target, (origin + 4 + index * 4) // 4096]
                       for index, target in enumerate(targets)]
        require(placement["relocations"] == relocations and all(row[-1] == 12 for row in relocations),
                "Errno original relocation layout differs")
        bindings = dict(CODE_ORG=origin, **dict(zip(ERROR_NAMES, targets)))
        source = "watcom_errno_data.s"
    origin = placement["offset"]
    require(type(origin) is int and 0 < origin < 65536 and
            (len(body), sha256(body).hexdigest()) == (placement["size"], placement["sha256"]), "Setup/errno fields failed independent span pin")
    return RuntimeData(source, origin, body, bindings, relocations)


def verify_runtime_data(span, row, code=None):
    model = runtime_data(row["kind"], row.get("release"))
    origin = span.get("object_relative_offset", span["offset"])
    require(span.get("object") == 3 and span["source"] == model.source and origin == model.offset and
            span["size"] == len(model.body) and span.get("bindings") == model.bindings and
            row == dict(offset=0, size=len(model.body), kind=row["kind"], release=row["release"]) and
            span.get("data_ranges") == [row] and (code is None or code == model.body), "Setup/errno data or placement differs")
    require([reloc[:5] for reloc in span["relocations"]] == [reloc[:5] for reloc in model.relocations],
            "Setup/errno needs its exact relocation descriptors")
