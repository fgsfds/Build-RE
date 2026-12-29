# Reconstructed strupr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_strupr_:
    push ebx
    push edx
    mov ebx, eax
strupr_at_0004:
    mov dl, byte ptr [eax]
    test dl, dl
    je strupr_at_001a
    sub dl, 0x61
    cmp dl, 0x19
    ja strupr_at_0017
    add dl, 0x41
    mov byte ptr [eax], dl
strupr_at_0017:
    inc eax
    jmp strupr_at_0004
strupr_at_001a:
    mov eax, ebx
    pop edx
    pop ebx
    ret
ps_module_end:
