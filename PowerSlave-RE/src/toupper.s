# Reconstructed toupper module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_toupper_:
    cmp eax, 0x61
    jl toupper_at_000d
    cmp eax, 0x7a
    jg toupper_at_000d
    sub eax, 0x20
toupper_at_000d:
    ret
ps_module_end:
