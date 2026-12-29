# Reconstructed strncmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strncmp_:
    push ecx
strncmp_at_0001:
    test ebx, ebx
    jne strncmp_at_0009
strncmp_at_0005:
    xor eax, eax
    pop ecx
    ret
strncmp_at_0009:
    mov cl, byte ptr [eax]
    mov ch, byte ptr [edx]
    cmp cl, ch
    je strncmp_at_001f
    xor ebx, ebx
    xor eax, eax
    mov bl, cl
    mov al, ch
    sub ebx, eax
    mov eax, ebx
    pop ecx
    ret
strncmp_at_001f:
    cmp byte ptr [eax], 0
    je strncmp_at_0005
    inc eax
    inc edx
    dec ebx
    jmp strncmp_at_0001
ps_module_end:
