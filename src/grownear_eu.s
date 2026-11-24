# Reconstructed grownear module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__unlink_:
    push ebx
    push edx
    mov edx, dword ptr [___MiniHeapRover]
    cmp eax, edx
    jne grownear_at_0015
    mov edx, dword ptr [edx + 8]
    mov dword ptr [___MiniHeapRover], edx
grownear_at_0015:
    mov ebx, dword ptr [___nheapbeg]
    cmp eax, ebx
    jne grownear_at_0028
    mov edx, dword ptr [ebx + 8]
    mov dword ptr [___nheapbeg], edx
grownear_at_0028:
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax + 8]
    test edx, edx
    je grownear_at_0035
    mov dword ptr [edx + 8], eax
grownear_at_0035:
    test eax, eax
    je grownear_at_003c
    mov dword ptr [eax + 4], edx
grownear_at_003c:
    pop edx
    pop ebx
    ret
__FreeDPMIBlocks_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, dword ptr [___nheapbeg]
grownear_at_004a:
    test edx, edx
    {disp32} je grownear_at_0329
    mov eax, dword ptr [edx + 0x24]
    mov eax, dword ptr [eax]
    mov ebx, dword ptr [edx]
    add eax, 0x2c
    cmp eax, ebx
    jne grownear_at_0096
    lea ebx, [edx - 8]
    mov eax, edx
    mov ecx, dword ptr [edx + 8]
    call __unlink_
    mov edx, ecx
    mov ecx, dword ptr [ebx + 4]
    test ecx, ecx
    jne grownear_at_0086
    mov esi, dword ptr [ebx]
    mov di, word ptr [ebx]
    shr esi, 0x10
    mov ah, 5
    mov al, 2
    int 0x31
    jmp grownear_at_004a
grownear_at_0086:
    mov eax, ecx
    push es
    mov es, eax
    mov ah, 0x49
    int 0x21
    rcl eax, 1
    ror eax, 1
    pop es
    jmp grownear_at_004a
grownear_at_0096:
    mov edx, dword ptr [edx + 8]
    jmp grownear_at_004a
__ReAllocDPMIBlock_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ebx, eax
    mov ebp, edx
    call __FreeDPMIBlocks_
    mov edx, dword ptr [___nheapbeg]
    {disp32} jmp grownear_at_018a
grownear_at_00b4:
    cmp edx, ebx
    {disp32} ja grownear_at_0192
    lea eax, [edx + 0x2c]
    cmp eax, ebx
    {disp32} jne grownear_at_0187
    cmp dword ptr [edx + 0x18], 1
    {disp32} jne grownear_at_0187
    mov eax, edx
    call __unlink_
    lea eax, [edx - 8]
    cmp dword ptr [eax + 4], 0
    {disp32} jne grownear_at_0192
    mov ecx, ebp
    mov ebx, dword ptr [ebx]
    mov edx, dword ptr [edx]
    sub ebx, 4
    add edx, 0xc
    sub ecx, ebx
    add edx, ecx
    {noimm8s} add edx, 0xfff
    xor dl, dl
    and dh, 0xf0
    mov ebx, edx
    mov ecx, edx
    shr ebx, 0x10
    mov di, word ptr [eax]
    mov si, word ptr [eax + 2]
    mov ah, 5
    mov al, 3
    int 0x31
    sbb eax, eax
    inc eax
    je grownear_at_0129
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
grownear_at_0129:
    test eax, eax
    je grownear_at_0194
    lea ebx, [eax + 8]
    sub edx, 0xc
    inc ebp
    {noimm8s} mov dword ptr [eax + 4], 0
    mov eax, ebx
    mov dword ptr [ebx], edx
    call __LinkUpNewMHeap_
    {noimm8s} mov dword ptr [ebx + 0x18], 1
    and ebp, 0xfffffffe
    mov edx, dword ptr [eax]
    sub edx, ebp
    mov ecx, eax
    cmp edx, 0xc
    jb grownear_at_0180
    mov esi, ebp
    or si, 1
    mov dword ptr [eax], esi
    add eax, ebp
    or dl, 1
    mov dword ptr [eax], edx
    mov edi, dword ptr [ebx + 0x18]
    {noimm8s} mov dword ptr [ebx + 0x14], 0xffffffff
    inc edi
    add eax, 4
    mov dword ptr [ebx + 0x18], edi
    call _nfree_
    jmp grownear_at_0183
grownear_at_0180:
    or byte ptr [eax], 1
grownear_at_0183:
    mov eax, ecx
    jmp grownear_at_0194
grownear_at_0187:
    mov edx, dword ptr [edx + 8]
grownear_at_018a:
    test edx, edx
    {disp32} jne grownear_at_00b4
grownear_at_0192:
    xor eax, eax
grownear_at_0194:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
__LinkUpNewMHeap_:
    push ebx
    push edx
    mov edx, eax
    mov eax, dword ptr [___nheapbeg]
    xor ebx, ebx
    jmp grownear_at_01b0
grownear_at_01a7:
    cmp edx, eax
    jb grownear_at_01b4
    mov ebx, eax
    mov eax, dword ptr [eax + 8]
grownear_at_01b0:
    test eax, eax
    jne grownear_at_01a7
grownear_at_01b4:
    mov dword ptr [edx + 4], ebx
    mov dword ptr [edx + 8], eax
    test ebx, ebx
    je grownear_at_01c3
    mov dword ptr [ebx + 8], edx
    jmp grownear_at_01c9
grownear_at_01c3:
    mov dword ptr [___nheapbeg], edx
grownear_at_01c9:
    test eax, eax
    je grownear_at_01d0
    mov dword ptr [eax + 4], edx
grownear_at_01d0:
    lea ebx, [edx + 0x20]
    mov eax, dword ptr [edx]
    add edx, 0x2c
    {noimm8s} mov dword ptr [edx - 0xc], 0
    {noimm8s} mov dword ptr [edx - 0x1c], 0
    {noimm8s} mov dword ptr [edx - 0x14], 0
    {noimm8s} mov dword ptr [edx - 0x10], 0
    mov dword ptr [edx - 8], ebx
    mov dword ptr [edx - 4], ebx
    sub eax, 0x2c
    mov dword ptr [edx - 0x20], ebx
    mov dword ptr [edx], eax
    {noimm8s} mov dword ptr [edx + eax], 0xffffffff
    mov eax, edx
    pop edx
    pop ebx
    ret
__LastFree_:
    push ebx
    push edx
    mov edx, dword ptr [___nheapbeg]
    test edx, edx
    je grownear_at_0259
    mov edx, dword ptr [edx + 0x24]
    mov eax, dword ptr [edx]
    add eax, edx
    lea ebx, [eax + 4]
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 2
    jl grownear_at_024c
    cmp eax, 8
    jg grownear_at_024c
    cmp byte ptr [__X32VM], 0
    jne grownear_at_024c
    xor eax, eax
    mov ax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
grownear_at_024c:
    cmp ebx, dword ptr [__curbrk]
    jne grownear_at_0259
    mov eax, dword ptr [edx]
    pop edx
    pop ebx
    ret
grownear_at_0259:
    xor eax, eax
    pop edx
    pop ebx
    ret
RationalAlloc_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    mov ebx, dword ptr [esp]
    mov ecx, dword ptr [esp]
    shr ebx, 0x10
    call __FreeDPMIBlocks_
    mov ah, 5
    mov al, 1
    int 0x31
    sbb eax, eax
    inc eax
    je grownear_at_028d
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
grownear_at_028d:
    test eax, eax
    je grownear_at_02aa
    mov ebx, dword ptr [esp]
    lea edx, [eax + 8]
    sub ebx, 8
    mov dword ptr [edx], ebx
    {noimm8s} mov dword ptr [eax + 4], 0
    mov eax, edx
    {disp32} jmp grownear_at_0326
grownear_at_02aa:
    {noimm8s} test word ptr [___minreal + 2], 0xfff0
    je grownear_at_02bf
    {noimm8s} mov dword ptr [___minreal], 0xfffff
grownear_at_02bf:
    {noimm8s} cmp dword ptr [esp], 0x10000
    ja grownear_at_0324
    mov ebx, dword ptr [___minreal]
    shr ebx, 4
    or bl, 1
    mov ah, 0x48
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    test eax, eax
    jl grownear_at_0324
    mov ebx, dword ptr [esp]
    shr ebx, 4
    mov ah, 0x48
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov esi, eax
    mov ebx, eax
    mov eax, edx
    push es
    mov es, eax
    mov ah, 0x49
    int 0x21
    rcl eax, 1
    ror eax, 1
    pop es
    test esi, esi
    jl grownear_at_0324
    mov ah, 0
    mov al, 6
    int 0x31
    mov eax, ecx
    shl eax, 0x10
    mov ax, dx
    add eax, 8
    mov edx, dword ptr [esp]
    mov dword ptr [eax - 4], esi
    sub edx, 8
    mov dword ptr [eax], edx
    jmp grownear_at_0326
grownear_at_0324:
    xor eax, eax
grownear_at_0326:
    add esp, 4
grownear_at_0329:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__CreateNewNHeap_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    cmp dword ptr [___heap_enabled], 0
    jne grownear_at_0342
grownear_at_033e:
    xor eax, eax
    jmp grownear_at_0326
grownear_at_0342:
    cmp dword ptr [__curbrk], -2
    je grownear_at_033e
    mov eax, esp
    call __AdjustAmount_
    test eax, eax
    je grownear_at_0326
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne grownear_at_0377
    mov eax, dword ptr [esp]
    call RationalAlloc_
    mov edx, eax
    test eax, eax
    je grownear_at_0392
    mov eax, dword ptr [eax]
    mov dword ptr [esp], eax
    jmp grownear_at_0392
grownear_at_0377:
    mov ebx, dword ptr [esp]
    {noimm8s} mov eax, 0x80004800
    int 0x21
    sbb ebx, ebx
    not ebx
    and eax, ebx
    mov ecx, dword ptr [esp]
    sub ecx, 4
    mov edx, eax
    mov dword ptr [esp], ecx
grownear_at_0392:
    test edx, edx
    je grownear_at_033e
    mov eax, dword ptr [esp]
    mov esi, dword ptr [esp]
    sub eax, 4
    cmp eax, esi
    ja grownear_at_033e
    mov dword ptr [esp], eax
    cmp eax, 0x38
    jb grownear_at_033e
    mov dword ptr [edx], eax
    mov eax, edx
    call __LinkUpNewMHeap_
    mov ebx, eax
    mov eax, dword ptr [eax]
    mov dword ptr [esp], eax
    or al, 1
    mov dword ptr [ebx], eax
    mov edi, dword ptr [edx + 0x18]
    {noimm8s} mov dword ptr [edx + 0x14], 0xffffffff
    inc edi
    lea eax, [ebx + 4]
    mov dword ptr [edx + 0x18], edi
    call _nfree_
    {noimm8s} mov eax, 1
    {disp32} jmp grownear_at_0326
__ExpandDGROUP_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    push eax
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne grownear_at_03fa
    cmp byte ptr [__ExtenderSubtype], 0
    je grownear_at_0406
grownear_at_03fa:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 9
    jne grownear_at_0413
grownear_at_0406:
    mov eax, dword ptr [esp]
    call __CreateNewNHeap_
    {disp32} jmp grownear_at_0522
grownear_at_0413:
    cmp dword ptr [___heap_enabled], 0
    jne grownear_at_0423
grownear_at_041c:
    xor eax, eax
    {disp32} jmp grownear_at_0522
grownear_at_0423:
    cmp dword ptr [__curbrk], -2
    je grownear_at_041c
    mov eax, esp
    call __AdjustAmount_
    test eax, eax
    {disp32} je grownear_at_0522
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 2
    jl grownear_at_0463
    cmp eax, 8
    jg grownear_at_0463
    cmp byte ptr [__X32VM], 0
    jne grownear_at_0463
    xor eax, eax
    mov ax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
grownear_at_0463:
    mov edx, dword ptr [esp]
    mov ecx, dword ptr [__curbrk]
    add edx, ecx
    cmp edx, ecx
    jae grownear_at_0477
    {noimm8s} mov edx, 0xfffffffe
grownear_at_0477:
    mov eax, edx
    call __brk_
    cmp eax, -1
    je grownear_at_041c
    mov ebx, eax
    cmp eax, -8
    ja grownear_at_041c
    cmp edx, eax
    jbe grownear_at_041c
    sub edx, eax
    mov dword ptr [esp], edx
    lea eax, [edx - 4]
    cmp eax, edx
    ja grownear_at_041c
    mov edx, dword ptr [___nheapbeg]
    mov dword ptr [esp], eax
    jmp grownear_at_04b7
grownear_at_04a5:
    mov ebp, dword ptr [edx + 8]
    test ebp, ebp
    je grownear_at_04bb
    cmp edx, ebx
    ja grownear_at_04b4
    cmp ebx, ebp
    jb grownear_at_04bb
grownear_at_04b4:
    mov edx, dword ptr [edx + 8]
grownear_at_04b7:
    test edx, edx
    jne grownear_at_04a5
grownear_at_04bb:
    test edx, edx
    je grownear_at_04e5
    mov eax, dword ptr [edx]
    lea ecx, [ebx - 4]
    add eax, edx
    cmp ecx, eax
    jne grownear_at_04e5
    mov esi, dword ptr [esp]
    add esi, 4
    mov dword ptr [esp], esi
    add dword ptr [edx], esi
    mov ebp, dword ptr [esp]
    mov ebx, eax
    lea ecx, [eax + ebp]
    {noimm8s} mov dword ptr [ecx], 0xffffffff
    jmp grownear_at_0504
grownear_at_04e5:
    cmp dword ptr [esp], 0x38
    {disp32} jb grownear_at_041c
    mov eax, dword ptr [esp]
    mov dword ptr [ebx], eax
    mov eax, ebx
    mov edx, ebx
    call __LinkUpNewMHeap_
    mov ebx, eax
    mov eax, dword ptr [eax]
    mov dword ptr [esp], eax
grownear_at_0504:
    mov eax, dword ptr [esp]
    or al, 1
    mov dword ptr [ebx], eax
    inc dword ptr [edx + 0x18]
    lea eax, [ebx + 4]
    {noimm8s} mov dword ptr [edx + 0x14], 0xffffffff
    call _nfree_
    {noimm8s} mov eax, 1
grownear_at_0522:
    add esp, 4
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
__AdjustAmount_:
    push ebx
    push edx
    push esi
    mov ebx, eax
    mov edx, dword ptr [eax]
    add edx, 3
    and dl, 0xfc
    test edx, edx
    jne grownear_at_0542
grownear_at_053c:
    xor eax, eax
    pop esi
    pop edx
    pop ebx
    ret
grownear_at_0542:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 1
    jne grownear_at_0557
    cmp byte ptr [__ExtenderSubtype], 0
    je grownear_at_0563
grownear_at_0557:
    xor eax, eax
    mov al, byte ptr [__Extender]
    cmp eax, 9
    jne grownear_at_0568
grownear_at_0563:
    add edx, 8
    jmp grownear_at_056f
grownear_at_0568:
    call __LastFree_
    sub edx, eax
grownear_at_056f:
    mov dword ptr [ebx], edx
    add edx, 0x3c
    cmp edx, dword ptr [ebx]
    jb grownear_at_053c
    mov esi, dword ptr [__amblksiz]
    cmp edx, esi
    jae grownear_at_0587
    mov edx, esi
    and dl, 0xfe
grownear_at_0587:
    mov dword ptr [ebx], edx
    {noimm8s} add edx, 0xfff
    cmp edx, dword ptr [ebx]
    jb grownear_at_053c
    xor dl, dl
    and dh, 0xf0
    mov dword ptr [ebx], edx
    test edx, edx
    setne al
    {noimm8s} and eax, 0xff
    pop esi
    pop edx
    pop ebx
    ret
ps_module_end:
