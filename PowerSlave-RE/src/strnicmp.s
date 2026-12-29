# Reconstructed strnicmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strnicmp_:
    push ecx
    sub esp, 4
strnicmp_at_0004:
    test ebx, ebx
    jne strnicmp_at_000f
strnicmp_at_0008:
    xor eax, eax
    add esp, 4
    pop ecx
    ret
strnicmp_at_000f:
    mov ch, byte ptr [edx]
    mov cl, byte ptr [eax]
    mov byte ptr [esp], ch
    cmp cl, 0x41
    jb strnicmp_at_0023
    cmp cl, 0x5a
    ja strnicmp_at_0023
    add cl, 0x20
strnicmp_at_0023:
    mov ch, byte ptr [esp]
    cmp ch, 0x41
    jb strnicmp_at_0036
    cmp ch, 0x5a
    ja strnicmp_at_0036
    add ch, 0x20
    mov byte ptr [esp], ch
strnicmp_at_0036:
    mov ch, byte ptr [esp]
    cmp cl, ch
    je strnicmp_at_004e
    xor edx, edx
    xor eax, eax
    mov dl, cl
    mov al, ch
    sub edx, eax
    mov eax, edx
    add esp, 4
    pop ecx
    ret
strnicmp_at_004e:
    test ch, ch
    je strnicmp_at_0008
    inc eax
    inc edx
    dec ebx
    jmp strnicmp_at_0004
ps_module_end:
