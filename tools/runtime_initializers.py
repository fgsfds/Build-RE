"""Typed Watcom near-procedure XI/YI records in physical registration order."""
from struct import pack

INITIALIZERS = (
    (32, "__Init_Argv_"), (32, "__clock_init_"), (32, "__setEFGfmt_"),
    (1, "__init_387_emulator"), (2, "__chk8087_"), (32, "__InitFiles_"),
    (32, "initialize_stack_selector"), (32, "__setenvp_"),
)
FINALIZERS = ((1, "__fini_387_emulator"), (32, "__full_io_exit_"))


def records(bindings):
    for flag in ("HAS_FDIV", "TERMINAL_HIGH_ZERO"):
        if type(bindings.get(flag)) is not int or bindings[flag] not in (0, 1):
            raise ValueError("Invalid runtime record variant")
    rows = INITIALIZERS + (((3, "verify_pentium_fdiv_bug_"),) if bindings["HAS_FDIV"] else ()) + FINALIZERS
    body, pointers = bytearray(), []
    for index, (priority, symbol) in enumerate(rows):
        target = bindings.get(symbol)
        width = 3 if bindings["TERMINAL_HIGH_ZERO"] and index == len(rows) - 1 else 4
        if type(target) is not int or not 0 <= target < (1 << (8 * width)):
            raise ValueError("Invalid runtime initializer target")
        pointers.append((len(body) + 2, target))
        body.extend(pack("<BB", 0, priority))  # Initial near-procedure state, priority.
        body.extend(target.to_bytes(width, "little"))
    if bindings["TERMINAL_HIGH_ZERO"] == 0:
        if type(bindings.get("CODE_ORG")) is not int:
            raise ValueError("Invalid runtime initializer CODE_ORG")
        body.extend(bytes((-(bindings["CODE_ORG"] + len(body))) & 3))
    return bytes(body), tuple(pointers)
