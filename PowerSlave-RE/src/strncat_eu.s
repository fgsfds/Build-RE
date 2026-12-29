# Reconstructed strncat module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
strncat_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov esi, edx
    {noimm8s} mov ecx, 0xffffffff
    mov edi, ebp
    xor al, al
    push es
    jecxz strncat_scan_failed
    mov edx, ds
    mov es, edx
    repne scasb al, byte ptr es:[edi]
    jne strncat_scan_failed
    dec edi
    {noimm8s} test ax, 0xcf89
    # Failure branches enter MOV EDI,ECX inside the TEST immediate.
    .set strncat_scan_failed, . - 2
    pop es
    mov eax, edi
strncat_at_0024:
    test ebx, ebx
    je strncat_at_0035
    mov dl, byte ptr [esi]
    mov byte ptr [eax], dl
    test dl, dl
    je strncat_at_0035
    inc eax
    inc esi
    dec ebx
    jmp strncat_at_0024
strncat_at_0035:
    mov byte ptr [eax], 0
    mov eax, ebp
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
