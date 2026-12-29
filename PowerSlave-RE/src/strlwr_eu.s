# Reconstructed strlwr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_strlwr_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    mov edx, eax
strlwr_at_0007:
    mov al, byte ptr [edx]
    test al, al
    je strlwr_at_001f
    sub al, 0x41
    xor ebx, ebx
    mov bl, al
    cmp ebx, 0x19
    jg strlwr_at_001c
    add al, 0x61
    mov byte ptr [edx], al
strlwr_at_001c:
    inc edx
    jmp strlwr_at_0007
strlwr_at_001f:
    mov eax, ecx
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
