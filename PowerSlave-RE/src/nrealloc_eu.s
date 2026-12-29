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
    mov ebx, eax
    mov ecx, edx
    test eax, eax
    jne nrealloc_at_0019
    mov eax, edx
    call _nmalloc_
    {disp32} jmp nrealloc_at_0098
nrealloc_at_0019:
    test edx, edx
    jne nrealloc_at_0029
    call _nfree_
    xor eax, eax
    {disp32} jmp nrealloc_at_0098
nrealloc_at_0029:
    call _msize_
    mov esi, eax
    mov eax, ebx
    call _expand_
    mov ebp, eax
    test eax, eax
    jne nrealloc_at_0096
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne nrealloc_at_005b
    lea eax, [ebx - 4]
    lea edx, [ecx + 4]
    call __ReAllocDPMIBlock_
    test eax, eax
    je nrealloc_at_005b
    add eax, 4
    jmp nrealloc_at_0098
nrealloc_at_005b:
    mov eax, ecx
    call _nmalloc_
    mov ebp, eax
    test eax, eax
    je nrealloc_at_008d
    mov ecx, esi
    mov edi, eax
    mov esi, ebx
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
    jmp nrealloc_at_0096
nrealloc_at_008d:
    mov edx, esi
    mov eax, ebx
    call _expand_
nrealloc_at_0096:
    mov eax, ebp
nrealloc_at_0098:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
