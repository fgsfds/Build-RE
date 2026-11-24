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
    {disp32} je grownear_at_032f
    mov eax, dword ptr [edx + 0x24]
    mov eax, dword ptr [eax]
    mov ebx, dword ptr [edx]
    add eax, 0x2c
    cmp eax, ebx
    jne grownear_at_0098
    lea ebx, [edx - 8]
    mov eax, edx
    mov ecx, dword ptr [edx + 8]
    call __unlink_
    mov edx, ecx
    mov ecx, dword ptr [ebx + 4]
    test ecx, ecx
    jne grownear_at_0088
    mov eax, dword ptr [ebx]
    shr eax, 0x10
    mov di, word ptr [ebx]
    mov esi, eax
    mov ah, 5
    mov al, 2
    int 0x31
    jmp grownear_at_004a
grownear_at_0088:
    mov eax, ecx
    push es
    mov es, eax
    mov ah, 0x49
    int 0x21
    rcl eax, 1
    ror eax, 1
    pop es
    jmp grownear_at_004a
grownear_at_0098:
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
    {disp32} jmp grownear_at_0190
grownear_at_00b6:
    cmp edx, ebx
    {disp32} ja grownear_at_0198
    lea eax, [edx + 0x2c]
    cmp eax, ebx
    {disp32} jne grownear_at_018d
    cmp dword ptr [edx + 0x18], 1
    {disp32} jne grownear_at_018d
    mov eax, edx
    call __unlink_
    lea eax, [edx - 8]
    cmp dword ptr [eax + 4], 0
    {disp32} jne grownear_at_0198
    mov ecx, ebp
    mov ebx, dword ptr [ebx]
    mov edx, dword ptr [edx]
    sub ebx, 4
    add edx, 0xc
    sub ecx, ebx
    add edx, ecx
    {noimm8s} add edx, 0xfff
    and dh, 0xf0
    xor dl, dl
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
    je grownear_at_012b
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
grownear_at_012b:
    test eax, eax
    je grownear_at_019a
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
    mov ecx, eax
    sub edx, ebp
    mov esi, eax
    cmp edx, 0xc
    jb grownear_at_0182
    mov eax, ebp
    or al, 1
    mov dword ptr [ecx], eax
    add ecx, ebp
    or dl, 1
    mov dword ptr [ecx], edx
    mov edi, dword ptr [ebx + 0x18]
    {noimm8s} mov dword ptr [ebx + 0x14], 0xffffffff
    inc edi
    lea eax, [ecx + 4]
    mov dword ptr [ebx + 0x18], edi
    call _nfree_
    jmp grownear_at_0189
grownear_at_0182:
    mov ah, byte ptr [eax]
    or ah, 1
    mov byte ptr [ecx], ah
grownear_at_0189:
    mov eax, esi
    jmp grownear_at_019a
grownear_at_018d:
    mov edx, dword ptr [edx + 8]
grownear_at_0190:
    test edx, edx
    {disp32} jne grownear_at_00b6
grownear_at_0198:
    xor eax, eax
grownear_at_019a:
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
    jmp grownear_at_01b6
grownear_at_01ad:
    cmp edx, eax
    jb grownear_at_01ba
    mov ebx, eax
    mov eax, dword ptr [eax + 8]
grownear_at_01b6:
    test eax, eax
    jne grownear_at_01ad
grownear_at_01ba:
    mov dword ptr [edx + 4], ebx
    mov dword ptr [edx + 8], eax
    test ebx, ebx
    je grownear_at_01c9
    mov dword ptr [ebx + 8], edx
    jmp grownear_at_01cf
grownear_at_01c9:
    mov dword ptr [___nheapbeg], edx
grownear_at_01cf:
    test eax, eax
    je grownear_at_01d6
    mov dword ptr [eax + 4], edx
grownear_at_01d6:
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
    je grownear_at_025d
    mov edx, dword ptr [edx + 0x24]
    mov ebx, dword ptr [edx]
    add ebx, edx
    mov ah, byte ptr [__Extender]
    add ebx, 4
    cmp ah, 2
    jb grownear_at_0250
    cmp ah, 8
    ja grownear_at_0250
    cmp byte ptr [__X32VM], 0
    jne grownear_at_0250
    xor eax, eax
    mov eax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
grownear_at_0250:
    cmp ebx, dword ptr [__curbrk]
    jne grownear_at_025d
    mov eax, dword ptr [edx]
    pop edx
    pop ebx
    ret
grownear_at_025d:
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
    call __FreeDPMIBlocks_
    mov eax, dword ptr [esp]
    shr eax, 0x10
    mov ecx, dword ptr [esp]
    mov ebx, eax
    mov ah, 5
    mov al, 1
    int 0x31
    sbb eax, eax
    inc eax
    je grownear_at_0293
    mov ax, bx
    shl eax, 0x10
    mov ax, cx
    mov word ptr [eax], di
    mov word ptr [eax + 2], si
grownear_at_0293:
    test eax, eax
    je grownear_at_02b0
    mov ebx, dword ptr [esp]
    lea edx, [eax + 8]
    sub ebx, 8
    mov dword ptr [edx], ebx
    {noimm8s} mov dword ptr [eax + 4], 0
    mov eax, edx
    {disp32} jmp grownear_at_032c
grownear_at_02b0:
    {noimm8s} test word ptr [___minreal + 2], 0xfff0
    je grownear_at_02c5
    {noimm8s} mov dword ptr [___minreal], 0xfffff
grownear_at_02c5:
    {noimm8s} cmp dword ptr [esp], 0x10000
    ja grownear_at_032a
    mov ebx, dword ptr [___minreal]
    shr ebx, 4
    or bl, 1
    mov ah, 0x48
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    test eax, eax
    jl grownear_at_032a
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
    jl grownear_at_032a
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
    jmp grownear_at_032c
grownear_at_032a:
    xor eax, eax
grownear_at_032c:
    add esp, 4
grownear_at_032f:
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
    jne grownear_at_0348
grownear_at_0344:
    xor eax, eax
    jmp grownear_at_032c
grownear_at_0348:
    cmp dword ptr [__curbrk], -2
    je grownear_at_0344
    mov eax, esp
    call __AdjustAmount_
    test eax, eax
    je grownear_at_032c
    cmp byte ptr [__Extender], 1
    jne grownear_at_037c
    mov eax, dword ptr [esp]
    call RationalAlloc_
    mov ebx, eax
    mov edx, eax
    test eax, eax
    je grownear_at_0397
    mov eax, dword ptr [eax]
    mov dword ptr [esp], eax
    jmp grownear_at_0397
grownear_at_037c:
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
grownear_at_0397:
    test edx, edx
    je grownear_at_0344
    mov eax, dword ptr [esp]
    mov esi, dword ptr [esp]
    sub eax, 4
    cmp eax, esi
    ja grownear_at_0344
    mov dword ptr [esp], eax
    cmp eax, 0x38
    jb grownear_at_0344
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
    {disp32} jmp grownear_at_032c
__ExpandDGROUP_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    push eax
    cmp byte ptr [__Extender], 1
    jne grownear_at_03fc
    cmp byte ptr [__ExtenderSubtype], 0
    je grownear_at_0405
grownear_at_03fc:
    cmp byte ptr [__Extender], 9
    jne grownear_at_0412
grownear_at_0405:
    mov eax, dword ptr [esp]
    call __CreateNewNHeap_
    {disp32} jmp grownear_at_051f
grownear_at_0412:
    cmp dword ptr [___heap_enabled], 0
    jne grownear_at_0422
grownear_at_041b:
    xor eax, eax
    {disp32} jmp grownear_at_051f
grownear_at_0422:
    cmp dword ptr [__curbrk], -2
    je grownear_at_041b
    mov eax, esp
    call __AdjustAmount_
    test eax, eax
    {disp32} je grownear_at_051f
    mov bl, byte ptr [__Extender]
    cmp bl, 2
    jb grownear_at_0460
    cmp bl, 8
    ja grownear_at_0460
    cmp byte ptr [__X32VM], 0
    jne grownear_at_0460
    xor eax, eax
    mov eax, ds
    lsl eax, eax
    inc eax
    mov dword ptr [__curbrk], eax
grownear_at_0460:
    mov edx, dword ptr [esp]
    mov ecx, dword ptr [__curbrk]
    add edx, ecx
    cmp edx, ecx
    jae grownear_at_0474
    {noimm8s} mov edx, 0xfffffffe
grownear_at_0474:
    mov eax, edx
    call __brk_
    cmp eax, -1
    je grownear_at_041b
    mov ebx, eax
    cmp eax, -8
    ja grownear_at_041b
    cmp edx, eax
    jbe grownear_at_041b
    sub edx, eax
    lea eax, [edx - 4]
    mov dword ptr [esp], edx
    cmp eax, edx
    ja grownear_at_041b
    mov edx, dword ptr [___nheapbeg]
    mov dword ptr [esp], eax
    jmp grownear_at_04b4
grownear_at_04a2:
    mov ebp, dword ptr [edx + 8]
    test ebp, ebp
    je grownear_at_04b8
    cmp edx, ebx
    ja grownear_at_04b1
    cmp ebx, ebp
    jb grownear_at_04b8
grownear_at_04b1:
    mov edx, dword ptr [edx + 8]
grownear_at_04b4:
    test edx, edx
    jne grownear_at_04a2
grownear_at_04b8:
    test edx, edx
    je grownear_at_04e2
    mov eax, dword ptr [edx]
    lea ecx, [ebx - 4]
    add eax, edx
    cmp ecx, eax
    jne grownear_at_04e2
    mov esi, dword ptr [esp]
    add esi, 4
    mov dword ptr [esp], esi
    add dword ptr [edx], esi
    mov ebp, dword ptr [esp]
    lea ecx, [eax + ebp]
    mov ebx, eax
    {noimm8s} mov dword ptr [ecx], 0xffffffff
    jmp grownear_at_0501
grownear_at_04e2:
    cmp dword ptr [esp], 0x38
    {disp32} jb grownear_at_041b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx], eax
    mov eax, ebx
    mov edx, ebx
    call __LinkUpNewMHeap_
    mov ebx, eax
    mov eax, dword ptr [eax]
    mov dword ptr [esp], eax
grownear_at_0501:
    mov eax, dword ptr [esp]
    or al, 1
    mov dword ptr [ebx], eax
    inc dword ptr [edx + 0x18]
    lea eax, [ebx + 4]
    {noimm8s} mov dword ptr [edx + 0x14], 0xffffffff
    call _nfree_
    {noimm8s} mov eax, 1
grownear_at_051f:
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
    jne grownear_at_053f
grownear_at_0539:
    xor eax, eax
    pop esi
    pop edx
    pop ebx
    ret
grownear_at_053f:
    cmp byte ptr [__Extender], 1
    jne grownear_at_0551
    cmp byte ptr [__ExtenderSubtype], 0
    je grownear_at_055a
grownear_at_0551:
    cmp byte ptr [__Extender], 9
    jne grownear_at_055f
grownear_at_055a:
    add edx, 8
    jmp grownear_at_0566
grownear_at_055f:
    call __LastFree_
    sub edx, eax
grownear_at_0566:
    mov dword ptr [ebx], edx
    add edx, 0x3c
    cmp edx, dword ptr [ebx]
    jb grownear_at_0539
    mov esi, dword ptr [__amblksiz]
    cmp edx, esi
    jae grownear_at_057e
    mov edx, esi
    and dl, 0xfe
grownear_at_057e:
    mov dword ptr [ebx], edx
    {noimm8s} add edx, 0xfff
    cmp edx, dword ptr [ebx]
    jb grownear_at_0539
    and dh, 0xf0
    xor dl, dl
    mov dword ptr [ebx], edx
    test edx, edx
    setne al
    {noimm8s} and eax, 0xff
    pop esi
    pop edx
    pop ebx
    ret
ps_module_end:
