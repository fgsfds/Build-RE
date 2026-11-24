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
    je getenv_at_0051
    test eax, eax
    je getenv_at_0051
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
    jmp getenv_at_004b
getenv_at_002c:
    mov eax, ecx
    mov edx, ebp
    mov ebx, edi
    call strnicmp_
    test eax, eax
    jne getenv_at_0048
    cmp byte ptr [ecx + edi], 0x3d
    jne getenv_at_0048
    lea eax, [edi + 1]
    add eax, ecx
    jmp getenv_at_0053
getenv_at_0048:
    add esi, 4
getenv_at_004b:
    mov ecx, dword ptr [esi]
    test ecx, ecx
    jne getenv_at_002c
getenv_at_0051:
    xor eax, eax
getenv_at_0053:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
