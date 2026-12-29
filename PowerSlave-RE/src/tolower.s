# Reconstructed tolower module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_tolower_:
    cmp eax, 0x41
    jl tolower_at_000d
    cmp eax, 0x5a
    jg tolower_at_000d
    add eax, 0x20
tolower_at_000d:
    ret
ps_module_end:
