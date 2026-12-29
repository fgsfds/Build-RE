# Reconstructed stricmp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_stricmp_:
    push ebx
stricmp_at_0001:
    mov bl, byte ptr [eax]
    mov bh, byte ptr [edx]
    cmp bl, 0x41
    jb stricmp_at_0012
    cmp bl, 0x5a
    ja stricmp_at_0012
    add bl, 0x20
stricmp_at_0012:
    cmp bh, 0x41
    jb stricmp_at_001f
    cmp bh, 0x5a
    ja stricmp_at_001f
    add bh, 0x20
stricmp_at_001f:
    cmp bl, bh
    jne stricmp_at_002b
    test bh, bh
    je stricmp_at_002b
    inc eax
    inc edx
    jmp stricmp_at_0001
stricmp_at_002b:
    xor edx, edx
    xor eax, eax
    mov dl, bl
    mov al, bh
    sub edx, eax
    mov eax, edx
    pop ebx
    ret
ps_module_end:
