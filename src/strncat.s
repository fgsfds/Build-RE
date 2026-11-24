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
    mov edi, eax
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
strncat_at_0022:
    test ebx, ebx
    je strncat_at_0033
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    test al, al
    je strncat_at_0033
    inc edi
    inc esi
    dec ebx
    jmp strncat_at_0022
strncat_at_0033:
    mov eax, ebp
    mov byte ptr [edi], 0
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
