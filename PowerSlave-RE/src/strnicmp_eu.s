# Reconstructed strnicmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_strnicmp_:
    push ecx
    push esi
    mov ecx, eax
    mov esi, ebx
strnicmp_at_0006:
    test esi, esi
    jne strnicmp_at_000f
strnicmp_at_000a:
    xor eax, eax
    pop esi
    pop ecx
    ret
strnicmp_at_000f:
    mov al, byte ptr [ecx]
    xor ebx, ebx
    mov ah, byte ptr [edx]
    mov bl, al
    cmp ebx, 0x41
    jl strnicmp_at_0023
    cmp ebx, 0x5a
    jg strnicmp_at_0023
    add al, 0x20
strnicmp_at_0023:
    xor ebx, ebx
    mov bl, ah
    cmp ebx, 0x41
    jl strnicmp_at_0034
    cmp ebx, 0x5a
    jg strnicmp_at_0034
    add ah, 0x20
strnicmp_at_0034:
    cmp al, ah
    je strnicmp_at_004a
    xor edx, edx
    mov dl, al
    mov al, ah
    {noimm8s} and eax, 0xff
    sub edx, eax
    mov eax, edx
    pop esi
    pop ecx
    ret
strnicmp_at_004a:
    test ah, ah
    je strnicmp_at_000a
    inc ecx
    inc edx
    dec esi
    jmp strnicmp_at_0006
ps_module_end:
