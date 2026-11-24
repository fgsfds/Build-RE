# Reconstructed setenvp module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__setenvp_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push es
    push fs
    cmp dword ptr [_environ], 0
    {disp32} jne setenvp_at_00cb
    mov fs, word ptr [__Envseg]
    xor ecx, ecx
    xor dl, dl
    mov eax, fs
    mov edi, dword ptr [__Envptr]
    mov es, eax
    mov eax, edi
setenvp_at_002b:
    cmp dl, byte ptr es:[eax]
    je setenvp_at_0043
setenvp_at_0030:
    mov dh, byte ptr es:[eax]
    lea ebx, [eax + 1]
    cmp dl, dh
    je setenvp_at_003e
    mov eax, ebx
    jmp setenvp_at_0030
setenvp_at_003e:
    inc ecx
    mov eax, ebx
    jmp setenvp_at_002b
setenvp_at_0043:
    sub eax, edi
    jne setenvp_at_004c
    {noimm8s} mov eax, 1
setenvp_at_004c:
    call _nmalloc_
    mov edx, eax
    mov ebx, eax
    test eax, eax
    {disp32} je setenvp_at_00cb
    mov eax, ecx
    shl eax, 2
    add eax, 4
    add eax, ecx
    call _nmalloc_
    test eax, eax
    je setenvp_at_00c4
    mov dword ptr [_environ], eax
    xor esi, esi
    mov eax, fs
    xor ecx, ecx
    mov es, eax
    mov eax, edi
setenvp_at_007f:
    cmp byte ptr es:[eax], 0
    je setenvp_at_009f
    mov edx, dword ptr [_environ]
    mov dword ptr [ecx + edx], ebx
setenvp_at_008e:
    mov dl, byte ptr es:[eax]
    inc eax
    mov byte ptr [ebx], dl
    inc ebx
    test dl, dl
    jne setenvp_at_008e
    add ecx, 4
    inc esi
    jmp setenvp_at_007f
setenvp_at_009f:
    mov edx, dword ptr [_environ]
    {noimm8s} mov dword ptr [ecx + edx], 0
    add ecx, 4
    add edx, ecx
    mov ebx, esi
    mov dword ptr [___env_mask], edx
    mov eax, edx
    xor edx, edx
    call memset_
    jmp setenvp_at_00cb
setenvp_at_00c4:
    mov eax, edx
    call _nfree_
setenvp_at_00cb:
    pop fs
    pop es
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
