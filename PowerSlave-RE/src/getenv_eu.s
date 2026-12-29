# Reconstructed getenv module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
getenv_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ebp, eax
    mov esi, dword ptr [_environ]
    test esi, esi
    je getenv_at_0058
    test eax, eax
    je getenv_at_0058
    mov edi, eax
    push es
    mov eax, ds
    mov es, eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    pop es
    mov edi, ecx
    jmp getenv_at_0052
getenv_at_002c:
    mov ebx, edi
    mov edx, ebp
    mov eax, ecx
    call _strnicmp_
    test eax, eax
    jne getenv_at_004f
    mov al, byte ptr [ecx + edi]
    {noimm8s} and eax, 0xff
    cmp eax, 0x3d
    jne getenv_at_004f
    lea eax, [edi + 1]
    add eax, ecx
    jmp getenv_at_005a
getenv_at_004f:
    add esi, 4
getenv_at_0052:
    mov ecx, dword ptr [esi]
    test ecx, ecx
    jne getenv_at_002c
getenv_at_0058:
    xor eax, eax
getenv_at_005a:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
