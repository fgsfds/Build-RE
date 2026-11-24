# Reconstructed nrealloc module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_nrealloc_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebx, eax
    mov ecx, edx
    test eax, eax
    jne nrealloc_at_001c
    mov eax, edx
    call _nmalloc_
    {disp32} jmp nrealloc_at_009d
nrealloc_at_001c:
    test edx, edx
    jne nrealloc_at_002c
    call _nfree_
    xor eax, eax
    {disp32} jmp nrealloc_at_009d
nrealloc_at_002c:
    call _msize_
    mov ebp, eax
    mov eax, ebx
    call _expand_
    mov dword ptr [esp], eax
    test eax, eax
    jne nrealloc_at_009a
    cmp byte ptr [__Extender], 1
    jne nrealloc_at_005e
    lea eax, [ebx - 4]
    lea edx, [ecx + 4]
    call __ReAllocDPMIBlock_
    test eax, eax
    je nrealloc_at_005e
    add eax, 4
    jmp nrealloc_at_009d
nrealloc_at_005e:
    mov eax, ecx
    call _nmalloc_
    mov edi, eax
    mov dword ptr [esp], eax
    test eax, eax
    je nrealloc_at_0091
    mov esi, ebx
    mov ecx, ebp
    push es
    mov eax, ds
    mov es, eax
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    pop es
    mov eax, ebx
    call _nfree_
    jmp nrealloc_at_009a
nrealloc_at_0091:
    mov eax, ebx
    mov edx, ebp
    call _expand_
nrealloc_at_009a:
    mov eax, dword ptr [esp]
nrealloc_at_009d:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
