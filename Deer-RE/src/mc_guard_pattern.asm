; Four little-endian sentinel words in the code object. mc_write_guard
; and mc_test_guard use this 16-byte pattern as data.
bits 32
org 0x629b5

_mc_guard_pattern:
    times 4 dd 0xaeafdfea
