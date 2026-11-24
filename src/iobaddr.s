# Reconstructed iobaddr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__get_std_stream_:
    push edx
    cmp eax, 5
    jbe iobaddr_at_000a
    xor eax, eax
    pop edx
    ret
iobaddr_at_000a:
    mov edx, eax
    shl eax, 2
    sub eax, edx
    shl eax, 2
    add eax, edx
    add eax, eax
    {noimm8s} add eax, OFFSET FLAT:___iob
    pop edx
    ret
ps_module_end:
