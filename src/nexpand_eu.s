# Reconstructed nexpand module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_expand_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 8
    mov esi, eax
    mov edi, edx
    and byte ptr [esp + 4], 0xfe
nexpand_at_0010:
    {noimm8s} mov eax, OFFSET FLAT:___nheapbeg
    mov edx, ds
    mov ecx, esp
    xor eax, eax
    mov ebx, edi
    mov ax, dx
    mov edx, esi
    call __HeapManager_expand_
    mov ecx, eax
    test eax, eax
    {disp32} jne nexpand_at_01c7
    mov eax, esi
    {disp32} jmp nexpand_at_0228
__HeapManager_expand_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    mov edi, edx
    lea eax, [ebx + 7]
    and al, 0xfc
    cmp eax, ebx
    jae nexpand_at_004f
    {noimm8s} mov eax, 0xffffffff
nexpand_at_004f:
    cmp eax, 0xc
    jae nexpand_at_0059
    {noimm8s} mov eax, 0xc
nexpand_at_0059:
    lea edx, [edi - 4]
    mov dword ptr [esp + 4], edx
    mov edx, dword ptr [edx]
    and dl, 0xfe
    cmp eax, edx
    {disp32} jbe nexpand_at_0166
    mov ebx, dword ptr [esp + 4]
    sub eax, edx
    add ebx, edx
nexpand_at_0075:
    mov dword ptr [ecx], eax
    mov ebp, dword ptr [ebx]
    cmp ebp, -1
    jne nexpand_at_0088
    {noimm8s} mov ebp, 2
    {disp32} jmp nexpand_at_01be
nexpand_at_0088:
    {noimm8s} test ebp, 1
    {disp32} jne nexpand_at_015f
    mov eax, dword ptr [ebx + 8]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [ebx + 4]
    mov edx, ds
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, OFFSET FLAT:___nheapbeg
    cmp dx, word ptr [esp]
    jne nexpand_at_00c9
    mov esi, dword ptr [___nheapbeg]
    jmp nexpand_at_00c2
nexpand_at_00b7:
    cmp esi, edi
    ja nexpand_at_00bf
    cmp edi, edx
    jb nexpand_at_00c9
nexpand_at_00bf:
    mov esi, dword ptr [esi + 8]
nexpand_at_00c2:
    mov edx, dword ptr [esi + 8]
    test edx, edx
    jne nexpand_at_00b7
nexpand_at_00c9:
    mov edx, dword ptr [esi + 0xc]
    cmp ebx, edx
    jne nexpand_at_00d6
    mov eax, dword ptr [edx + 4]
    mov dword ptr [esi + 0xc], eax
nexpand_at_00d6:
    cmp ebp, dword ptr [ecx]
    jb nexpand_at_00e5
    mov eax, ebp
    mov edx, dword ptr [ecx]
    sub eax, edx
    cmp eax, 0xc
    jae nexpand_at_0119
nexpand_at_00e5:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + 8], edx
    mov eax, edx
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax + 4], edx
    mov eax, dword ptr [esp + 4]
    add dword ptr [eax], ebp
    mov eax, dword ptr [esi + 0x1c]
    dec eax
    xor dl, dl
    mov dword ptr [esi + 0x1c], eax
    mov byte ptr [___fheap_clean], dl
    mov edx, dword ptr [ecx]
    cmp ebp, edx
    jb nexpand_at_0154
    {disp32} jmp nexpand_at_01bc
nexpand_at_0119:
    add ebx, edx
    mov dword ptr [ebx], eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [ebx + 4], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [ebx + 8], eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [eax + 8], ebx
    mov eax, dword ptr [esp + 8]
    mov dword ptr [eax + 4], ebx
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ecx]
    mov edi, dword ptr [edx]
    xor ebp, ebp
    add edi, eax
    xor ah, ah
    mov dword ptr [edx], edi
    mov byte ptr [___fheap_clean], ah
    {disp32} jmp nexpand_at_01be
nexpand_at_0154:
    mov eax, edx
    sub eax, ebp
    add ebx, ebp
    {disp32} jmp nexpand_at_0075
nexpand_at_015f:
    {noimm8s} mov ebp, 1
    jmp nexpand_at_01be
nexpand_at_0166:
    sub edx, eax
    cmp edx, 0xc
    jb nexpand_at_01bc
    mov ebx, eax
    mov ecx, dword ptr [esp + 4]
    or bl, 1
    or dl, 1
    mov dword ptr [ecx], ebx
    lea ebx, [ecx + eax]
    {noimm8s} mov eax, OFFSET FLAT:___nheapbeg
    mov dword ptr [esp + 4], ebx
    mov dword ptr [ebx], edx
    mov edx, ds
    mov ebx, dword ptr [esp]
    cmp dx, bx
    jne nexpand_at_01ad
    mov esi, dword ptr [___nheapbeg]
    jmp nexpand_at_01a6
nexpand_at_019b:
    cmp esi, edi
    ja nexpand_at_01a3
    cmp edi, ecx
    jb nexpand_at_01ad
nexpand_at_01a3:
    mov esi, dword ptr [esi + 8]
nexpand_at_01a6:
    mov ecx, dword ptr [esi + 8]
    test ecx, ecx
    jne nexpand_at_019b
nexpand_at_01ad:
    inc dword ptr [esi + 0x18]
    mov eax, dword ptr [esp + 4]
    add eax, 4
    call _nfree_
nexpand_at_01bc:
    xor ebp, ebp
nexpand_at_01be:
    mov eax, ebp
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
nexpand_at_01c7:
    cmp eax, 1
    je nexpand_at_0226
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne nexpand_at_01e1
    cmp byte ptr [__ExtenderSubtype], 0
    je nexpand_at_01ed
nexpand_at_01e1:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 9
    jne nexpand_at_01f1
nexpand_at_01ed:
    xor eax, eax
    jmp nexpand_at_01f6
nexpand_at_01f1:
    {noimm8s} mov eax, 1
nexpand_at_01f6:
    test eax, eax
    je nexpand_at_0226
    cmp ecx, 2
    {disp32} jne nexpand_at_0010
    mov dh, byte ptr [esp + 4]
    test dh, 1
    jne nexpand_at_0226
    mov eax, dword ptr [esp]
    call __ExpandDGROUP_
    test eax, eax
    je nexpand_at_0226
    mov bl, dh
    or bl, 1
    mov byte ptr [esp + 4], bl
    {disp32} jmp nexpand_at_0010
nexpand_at_0226:
    xor eax, eax
nexpand_at_0228:
    add esp, 8
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ps_module_end:
