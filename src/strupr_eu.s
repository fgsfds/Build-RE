# Reconstructed strupr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_strupr_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov edx, eax
strupr_at_0007:
    mov al, byte ptr [edx]
    test al, al
    je strupr_at_001f
    sub al, 0x61
    xor ebx, ebx
    mov bl, al
    cmp ebx, 0x19
    jg strupr_at_001c
    add al, 0x41
    mov byte ptr [edx], al
strupr_at_001c:
    inc edx
    jmp strupr_at_0007
strupr_at_001f:
    mov eax, ecx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
