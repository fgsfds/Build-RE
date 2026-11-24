# Reconstructed tell module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
tell_:
    push ebx
    push edx
    {noimm8s} mov ebx, 1
    xor edx, edx
    call _lseek_
    pop edx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
