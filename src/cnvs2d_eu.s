# Reconstructed cnvs2d module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__cnvs2d_:
    push ebx
    mov ebx, edx
    xor edx, edx
    call strtod_
    fstp qword ptr [ebx]
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 16-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 15
ps_module_end:
