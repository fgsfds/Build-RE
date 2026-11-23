# Reconstructed spider.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitSpider_:
    push ebx
    push edx
    xor edx, edx
    {noimm8s} mov ebx, 1
    mov word ptr [_SpiderCount], dx
    mov word ptr [_SpiderSprite], bx
    pop edx
    pop ebx
    ret
BuildSpider_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov dword ptr [esp], edx
    mov ebp, ebx
    mov edi, ecx
    mov ax, word ptr [_SpiderCount]
    mov dword ptr [esp + 4], eax
    movsx ebx, ax
    inc eax
    mov word ptr [_SpiderCount], ax
    cmp ebx, 0x64
    {disp32} jge spider_at_01fa
    movsx eax, si
    cmp eax, -1
    je spider_at_007d
    imul ebx, eax, 0x2b
    {noimm8s} mov edx, 0x63
    mov ecx, dword ptr [ebx + _sprite]
    mov ebp, dword ptr [ebx + _sprite + 4]
    mov edi, dword ptr [ebx + _sprite + 8]
    mov dword ptr [esp], ecx
    mov bx, word ptr [ebx + _sprite + 23]
    call changespritestat_
    mov dword ptr [esp + 0x1c], ebx
    jmp spider_at_008e
spider_at_007d:
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 0x63
    call insertsprite_
    mov esi, eax
spider_at_008e:
    test si, si
    jl spider_at_009d
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl spider_at_00b3
spider_at_009d:
    {noimm8s} mov ecx, 0x63
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 3284
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 3293
    xor eax, eax
    call __assert_
spider_at_00b3:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    mov eax, dword ptr [esp]
    mov dword ptr [ebx + _sprite], eax
    mov dword ptr [ebx + _sprite + 4], ebp
    {noimm8s} mov edx, 0x101
    mov dword ptr [ebx + _sprite + 8], edi
    mov word ptr [ebx + _sprite + 12], dx
    mov ah, 0xf4
    mov dl, 0xf
    mov byte ptr [ebx + _sprite + 14], ah
    xor edi, edi
    mov byte ptr [ebx + _sprite + 16], dl
    mov word ptr [ebx + _sprite + 25], di
    mov word ptr [ebx + _sprite + 27], di
    movsx eax, word ptr [ebx + _sprite + 33]
    mov word ptr [ebx + _sprite + 29], di
    mov ecx, eax
    mov dh, 0x28
    shl ecx, 3
    mov byte ptr [ebx + _sprite + 17], dh
    add ecx, eax
    mov byte ptr [ebx + _sprite + 18], dh
    mov al, byte ptr [eax + ecx*4 + _sector + 28]
    xor ch, ch
    mov byte ptr [ebx + _sprite + 15], al
    mov byte ptr [ebx + _sprite + 19], ch
    mov eax, dword ptr [esp + 0x1c]
    mov byte ptr [ebx + _sprite + 20], ch
    {noimm8s} mov ecx, 1
    mov word ptr [ebx + _sprite + 23], ax
    mov word ptr [ebx + _sprite + 21], cx
    call HeadRun_
    add eax, ecx
    mov word ptr [ebx + _sprite + 39], di
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 41], di
    call GrabTimeSlot_
    movsx eax, word ptr [esp + 4]
    mov ecx, eax
    shl ecx, 4
    xor edx, edx
    mov word ptr [ecx + _SpiderList + 4], dx
    mov word ptr [ecx + _SpiderList + 2], dx
    mov word ptr [ecx + _SpiderList + 6], si
    {noimm8s} mov esi, 0xffffffff
    {noimm8s} mov edi, 0xa0
    mov word ptr [ecx + _SpiderList + 8], si
    mov esi, eax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0xc0000
    dec eax
    mov edx, esi
    cwde
    mov word ptr [ecx + _SpiderList], di
    call AddRunRec_
    mov edx, esi
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov di, word ptr [_nCreaturesLeft]
    mov word ptr [ecx + _SpiderList + 14], ax
    inc edi
    mov eax, esi
    mov word ptr [_nCreaturesLeft], di
    jmp spider_at_01ff
spider_at_01fa:
    {noimm8s} mov eax, 0xffffffff
spider_at_01ff:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
spider_dispatch_0208:
    .long spider_at_03f4
spider_dispatch_020c:
    .long spider_at_0489
spider_dispatch_0210:
    .long spider_at_07dd
spider_dispatch_0214:
    .long spider_at_0495
spider_dispatch_0218:
    .long spider_at_08b0
spider_dispatch_021c:
    .long spider_at_086d
FuncSpider_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    push edx
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl spider_at_0241
    movsx eax, di
    cmp eax, 0x64
    jl spider_at_0257
spider_at_0241:
    {noimm8s} mov ecx, 0xb5
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 3284
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 3318
    xor eax, eax
    call __assert_
spider_at_0257:
    movsx eax, di
    shl eax, 4
    mov dx, word ptr [eax + _SpiderList + 6]
    movsx ecx, dx
    imul esi, ecx, 0x2b
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [esp + 4]
    {noimm8s} and edx, 0x7f0000
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} cmp edx, 0x80000
    jb spider_at_02af
    {disp32} jbe spider_at_08f0
    {noimm8s} cmp edx, 0x90000
    {disp32} jb spider_at_09e9
    {disp32} jbe spider_at_09b3
    {noimm8s} cmp edx, 0xa0000
    {disp32} je spider_at_08d8
    {disp32} jmp spider_at_09e9
spider_at_02af:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne spider_at_09e9
    {noimm8s} mov edx, 6
    mov bx, word ptr [eax + _SpiderList]
    mov dword ptr [esp + 0x18], edx
    test bx, bx
    je spider_at_030a
    mov ax, word ptr [esi + 0xc]
    xor ah, ah
    and al, 8
    cwde
    test eax, eax
    jne spider_at_02e6
    mov eax, ecx
    call Gravity_
    jmp spider_at_030a
spider_at_02e6:
    movsx edx, word ptr [esi + 0x21]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, ecx
    add ebx, edx
    call GetSpriteHeight_
    mov edx, eax
    mov eax, dword ptr [ebx + _sector + 12]
    add eax, edx
    mov dword ptr [esi + 8], eax
spider_at_030a:
    movsx ecx, di
    shl ecx, 4
    movsx edx, word ptr [ecx + _SpiderList + 4]
    mov ax, word ptr [_SeqOffsets + 32]
    add ax, word ptr [edx*4 + _ActionSeq]
    movsx ebp, ax
    movsx edx, word ptr [ecx + _SpiderList + 2]
    mov eax, ebp
    call GetSeqPicnum2_
    mov word ptr [esi + 0x15], ax
    lea eax, [ebp + ebp]
    mov dword ptr [esp + 8], eax
    movsx eax, word ptr [eax + _SeqBase]
    movsx ebx, word ptr [ecx + _SpiderList + 2]
    add eax, ebx
    mov ax, word ptr [eax*2 + _FrameFlag]
    mov edx, ebp
    mov dword ptr [esp + 0xc], eax
    movsx eax, word ptr [esp + 0x14]
    call MoveSequence_
    mov ax, word ptr [ecx + _SpiderList + 2]
    mov edx, dword ptr [esp + 8]
    inc eax
    mov bx, word ptr [edx + _SeqSize]
    mov word ptr [ecx + _SpiderList + 2], ax
    cmp ax, bx
    jl spider_at_0392
    xor eax, eax
    mov word ptr [ecx + _SpiderList + 2], ax
spider_at_0392:
    movsx eax, di
    shl eax, 4
    mov dx, word ptr [eax + _SpiderList + 8]
    mov dword ptr [esp + 0x10], edx
    movsx edx, dx
    cmp edx, -1
    jle spider_at_03d0
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    jne spider_at_03d0
    {noimm8s} mov word ptr [eax + _SpiderList + 8], 0xffff
    {disp32} jmp spider_at_0842
spider_at_03d0:
    movsx edx, di
    shl edx, 4
    mov ax, word ptr [edx + _SpiderList + 4]
    {noimm8s} cmp ax, 5
    {disp32} ja spider_at_0a00
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + spider_dispatch_0208]
spider_at_03f4:
    mov eax, edi
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne spider_at_0624
    cmp word ptr [esp + 0x10], 0
    jge spider_at_0428
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov edx, 0x64
    call FindPlayer_
    mov dword ptr [esp + 0x10], eax
spider_at_0428:
    cmp word ptr [esp + 0x10], 0
    {disp32} jl spider_at_0624
    movsx eax, di
    {noimm8s} mov edx, 1
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _SpiderList + 4], dx
    mov word ptr [eax + _SpiderList + 2], bx
    mov edx, dword ptr [esp + 0x10]
    mov word ptr [eax + _SpiderList + 8], dx
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [esi + 0x19], ax
    movsx eax, word ptr [esi + 0x17]
spider_at_0478:
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [esi + 0x1b], ax
    {disp32} jmp spider_at_0a00
spider_at_0489:
    cmp word ptr [esp + 0x10], 0
    jl spider_at_0495
    inc dword ptr [esp + 0x18]
spider_at_0495:
    mov ax, word ptr [esi + 0xc]
    xor ah, ah
    and al, 8
    cwde
    mov dx, word ptr [esi + 0x21]
    test eax, eax
    je spider_at_050e
    {noimm8s} mov word ptr [esi + 0x1d], 0
    movsx eax, word ptr [esi + 0x15]
    movsx edx, dx
    movsx ebx, word ptr [eax*2 + _tilesizy]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    shl ebx, 5
    mov edx, dword ptr [eax + _sector + 12]
    add edx, ebx
    mov dword ptr [esi + 8], edx
    mov al, byte ptr [eax + _sector + 26]
    and al, 1
    movsx eax, al
    test eax, eax
    je spider_at_050e
    mov ah, byte ptr [esi + 0xc]
    xor ah, 8
    {noimm8s} mov ebx, 3
    mov byte ptr [esi + 0xc], ah
    movsx eax, di
    {noimm8s} mov word ptr [esi + 0x1d], 1
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SpiderList + 4], bx
    mov word ptr [eax + _SpiderList + 2], cx
spider_at_050e:
    mov eax, edi
    xor ah, ah
    and al, 0x1f
    movsx edx, ax
    mov eax, dword ptr [_totalmoves]
    and eax, 0x1f
    cmp eax, edx
    {disp32} jne spider_at_0624
    movsx edx, word ptr [esp + 0x10]
    movsx eax, word ptr [esp + 0x14]
    call PlotCourseToSprite_
    {noimm8s} mov eax, 3
    call RandomSize_
    test eax, eax
    jne spider_at_0554
    {noimm8s} mov word ptr [esi + 0x1b], 0
    mov ax, word ptr [esi + 0x1b]
    mov word ptr [esi + 0x19], ax
    jmp spider_at_0582
spider_at_0554:
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [esi + 0x19], ax
    mov ax, word ptr [esi + 0x17]
    and ah, 7
    cwde
    mov ax, word ptr [eax*2 + _sintable]
    mov word ptr [esi + 0x1b], ax
spider_at_0582:
    movsx eax, di
    shl eax, 4
    movsx eax, word ptr [eax + _SpiderList + 4]
    cmp eax, 1
    {disp32} jne spider_at_0624
    call RandomBit_
    test eax, eax
    {disp32} je spider_at_0624
    mov ax, word ptr [esi + 0xc]
    xor ah, ah
    and al, 8
    cwde
    test eax, eax
    je spider_at_05e5
    xor byte ptr [esi + 0xc], 8
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov word ptr [esi + 0x1d], 1
    call GetSpriteHeight_
    mov ebx, eax
    mov eax, dword ptr [edx + _sector + 12]
    add eax, ebx
    mov dword ptr [esi + 8], eax
    jmp spider_at_05eb
spider_at_05e5:
    {noimm8s} mov word ptr [esi + 0x1d], 0xec00
spider_at_05eb:
    movsx eax, di
    {noimm8s} mov edx, 3
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _SpiderList + 4], dx
    mov word ptr [eax + _SpiderList + 2], bx
    {noimm8s} mov eax, 3
    call RandomSize_
    test eax, eax
    jne spider_at_0624
    movsx edx, word ptr [esp + 0x14]
    mov ax, word ptr [_StaticSound + 58]
    call D3PlayFX_
spider_at_0624:
    push 0
    movsx ebp, word ptr [esp + 0x18]
    movsx eax, word ptr [esi + 0x1d]
    movsx ebx, word ptr [esi + 0x1b]
    movsx edx, word ptr [esi + 0x19]
    {noimm8s} push 0xfffffb00
    mov dword ptr [esp + 0x10], eax
    movsx eax, word ptr [esp + 0x20]
    {noimm8s} push 0x500
    mov cl, al
    mov eax, ebp
    shl ebx, cl
    shl edx, cl
    mov ecx, dword ptr [esp + 0x14]
    call movesprite_
    mov ebx, eax
    test eax, eax
    {disp32} je spider_at_0a00
    {noimm8s} test eax, 0x10000
    {disp32} je spider_at_06f5
    cmp word ptr [esi + 0x1d], 0
    {disp32} jge spider_at_06f5
    mov eax, dword ptr [_hihit]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0xc000
    je spider_at_06f5
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov al, byte ptr [edx + eax*4 + _sector + 26]
    and al, 1
    movsx eax, al
    test eax, eax
    jne spider_at_06f5
    or byte ptr [esi + 0xc], 8
    movsx edx, word ptr [esi + 0x21]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, ebp
    add ebx, edx
    call GetSpriteHeight_
    mov edx, eax
    mov eax, dword ptr [ebx + _sector + 12]
    add eax, edx
    {noimm8s} mov ecx, 1
    mov dword ptr [esi + 8], eax
    movsx eax, di
    {noimm8s} mov word ptr [esi + 0x1d], 0
    shl eax, 4
    xor esi, esi
    mov word ptr [eax + _SpiderList + 4], cx
    mov word ptr [eax + _SpiderList + 2], si
    {disp32} jmp spider_at_0a00
spider_at_06f5:
    mov eax, ebx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb spider_at_07ad
    jbe spider_at_077a
    {noimm8s} cmp eax, 0xc000
    {disp32} jne spider_at_07ad
    movsx eax, word ptr [esp + 0x10]
    {noimm8s} and ebx, 0x3fff
    cmp ebx, eax
    {disp32} jne spider_at_0a00
    imul eax, eax, 0x2b
    mov ebx, dword ptr [esi + 4]
    mov ecx, dword ptr [esi]
    mov edx, dword ptr [eax + _sprite + 4]
    mov eax, dword ptr [eax + _sprite]
    sub edx, ebx
    sub eax, ecx
    call getangle_
    movsx ebx, word ptr [esi + 0x17]
    mov edx, eax
    mov eax, ebx
    call AngleDiff_
    cmp eax, 0x40
    {disp32} jge spider_at_0a00
    movsx eax, di
    {noimm8s} mov esi, 2
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _SpiderList + 4], si
    mov word ptr [eax + _SpiderList + 2], di
    {disp32} jmp spider_at_0a00
spider_at_077a:
    mov ax, word ptr [esi + 0x17]
    inc ah
    {noimm8s} and eax, 0x7ef
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov word ptr [esi + 0x17], ax
    and ah, 7
    mov dx, word ptr [edx*2 + _sintable]
    cwde
    mov word ptr [esi + 0x19], dx
    {disp32} jmp spider_at_0478
spider_at_07ad:
    movsx eax, di
    shl eax, 4
    movsx edx, word ptr [eax + _SpiderList + 4]
    cmp edx, 3
    {disp32} jne spider_at_0a00
    {noimm8s} mov edx, 1
    xor ebx, ebx
    mov word ptr [eax + _SpiderList + 4], dx
    mov word ptr [eax + _SpiderList + 2], bx
    {disp32} jmp spider_at_0a00
spider_at_07dd:
    movsx eax, word ptr [esp + 0x10]
    cmp eax, -1
    je spider_at_0842
    mov edx, dword ptr [esp + 0xc]
    xor dh, dh
    and dl, 0x80
    movsx edx, dx
    test edx, edx
    je spider_at_0817
    movsx ecx, word ptr [esp + 0x14]
    {noimm8s} mov ebx, 3
    mov edx, ecx
    call DamageEnemy_
    xor eax, eax
    mov edx, ecx
    mov ax, word ptr [_StaticSound + 76]
    call D3PlayFX_
spider_at_0817:
    movsx edx, word ptr [esp + 0x10]
    movsx eax, word ptr [esp + 0x14]
    call PlotCourseToSprite_
    {noimm8s} cmp eax, 0x400
    {disp32} jl spider_at_0a00
    movsx eax, di
    shl eax, 4
    {noimm8s} mov word ptr [eax + _SpiderList + 4], 1
    jmp spider_at_0859
spider_at_0842:
    movsx eax, di
    shl eax, 4
    xor edx, edx
    mov word ptr [eax + _SpiderList + 4], dx
    mov word ptr [esi + 0x1b], dx
    mov word ptr [esi + 0x19], dx
spider_at_0859:
    movsx eax, di
    shl eax, 4
    xor ebx, ebx
    mov word ptr [eax + _SpiderList + 2], bx
    {disp32} jmp spider_at_0624
spider_at_086d:
    cmp word ptr [edx + _SpiderList + 2], 0
    {disp32} jne spider_at_0a00
    movsx eax, word ptr [esi + 0x1f]
    call DoSubRunRec_
    mov ax, word ptr [esi + 0x25]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [edx + _SpiderList + 14]
    call SubRunRec_
    movsx eax, word ptr [esp + 0x14]
    {noimm8s} mov word ptr [esi + 0xc], 0x8000
    call mydeletesprite_
    {disp32} jmp spider_at_0a00
spider_at_08b0:
    mov cx, word ptr [edx + _SpiderList + 2]
    test cx, cx
    {disp32} jne spider_at_0495
    {noimm8s} mov eax, 1
    mov word ptr [edx + _SpiderList + 2], cx
    mov word ptr [edx + _SpiderList + 4], ax
    {disp32} jmp spider_at_0495
spider_at_08d8:
    cmp word ptr [eax + _SpiderList], 0
    {disp32} jle spider_at_0a00
    mov eax, ecx
    call CheckRadialDamage_
    mov dword ptr [esp], eax
spider_at_08f0:
    cmp dword ptr [esp], 0
    {disp32} je spider_at_0a00
    movsx eax, di
    shl eax, 4
    mov edx, dword ptr [esp]
    mov cx, word ptr [eax + _SpiderList]
    sub ecx, edx
    mov word ptr [eax + _SpiderList], cx
    test cx, cx
    jg spider_at_0979
    xor edi, edi
    mov word ptr [eax + _SpiderList], di
    {noimm8s} and word ptr [esi + 0xc], 0xfefe
    {noimm8s} mov ebx, 5
    mov si, word ptr [_nCreaturesLeft]
    xor ecx, ecx
    dec esi
    mov word ptr [eax + _SpiderList + 4], bx
    mov word ptr [_nCreaturesLeft], si
    mov esi, ecx
    mov word ptr [eax + _SpiderList + 2], di
    add esi, 0x29
spider_at_0950:
    {noimm8s} mov eax, 0x10
    movsx edx, si
    xor ebx, ebx
    call GetSeqPicnum_
    inc ecx
    movsx edx, ax
    movsx eax, word ptr [esp + 0x14]
    inc esi
    call BuildCreatureChunk_
    cmp ecx, 7
    {disp32} jge spider_at_0a00
    jmp spider_at_0950
spider_at_0979:
    mov edx, dword ptr [esp + 4]
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    movsx ebx, word ptr [ebx + _sprite + 35]
    cmp ebx, 0x64
    jne spider_at_0996
    mov word ptr [eax + _SpiderList + 8], dx
spider_at_0996:
    movsx eax, di
    {noimm8s} mov ebx, 4
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _SpiderList + 4], bx
    mov word ptr [eax + _SpiderList + 2], cx
    jmp spider_at_0a00
spider_at_09b3:
    movsx edx, word ptr [eax + _SpiderList + 4]
    mov si, word ptr [_SeqOffsets + 32]
    mov bx, word ptr [edx*4 + _ActionSeq]
    movsx ecx, word ptr [edx*4 + _ActionSeq + 2]
    add esi, ebx
    movsx ebx, word ptr [eax + _SpiderList + 2]
    mov eax, dword ptr [esp + 4]
    movsx edx, si
    cwde
    call PlotSequence_
    jmp spider_at_0a00
spider_at_09e9:
    mov eax, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 3350
    call DebugOut_
    add esp, 8
spider_at_0a00:
    add esp, 0x1c
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
