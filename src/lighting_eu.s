# Reconstructed lighting.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
GrabFlash_:
    push ebx
    push ecx
    push edx
    movsx eax, word ptr [_nFlashes]
    {noimm8s} cmp eax, 0x7d0
    jl lighting_at_001a
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ecx
    pop ebx
    ret
lighting_at_001a:
    mov bx, word ptr [_nFlashes]
    movsx eax, bx
    mov ax, word ptr [eax*2 + _nFreeFlash]
    {noimm8s} mov ecx, 0xffffffff
    movsx edx, ax
    inc ebx
    mov word ptr [edx*2 + _nNextFlash], cx
    movsx edx, word ptr [_nLastFlash]
    mov word ptr [_nFlashes], bx
    cmp edx, -1
    jle lighting_at_005a
    mov word ptr [edx*2 + _nNextFlash], ax
    jmp lighting_at_0060
lighting_at_005a:
    mov word ptr [_nFirstFlash], ax
lighting_at_0060:
    mov word ptr [_nLastFlash], ax
    pop edx
    pop ecx
    pop ebx
    ret
InitLights_:
    push ebx
    push edx
    push edi
    xor edx, edx
    mov word ptr [_nFlickerCount], dx
    xor edx, edx
lighting_at_0078:
    {noimm8s} mov eax, 0x1f
    add edx, 4
    call RandomSize_
    add eax, eax
    mov dword ptr [edx + _sFlowInfo + 10496], eax
    cmp edx, 0x64
    jne lighting_at_0078
    xor ebx, ebx
    xor edx, edx
    xor eax, eax
    mov word ptr [_nGlowCount], bx
    mov word ptr [_nFlowCount], bx
    mov word ptr [_nFlashes], bx
    mov dword ptr [_bDoFlicks], edx
    mov dword ptr [_bDoGlows], edx
lighting_at_00b9:
    mov word ptr [eax + _nFreeFlash], dx
    inc edx
    add eax, 2
    {noimm8s} cmp edx, 0x7d0
    jl lighting_at_00b9
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [_nFirstFlash], di
    mov word ptr [_nLastFlash], di
    pop edi
    pop edx
    pop ebx
    ret
AddFlash_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    push ebx
    push ecx
    movsx eax, word ptr [esp + 0x3c]
    xor edx, edx
    sar eax, 8
    mov dword ptr [esp + 0x10], edx
    mov dx, word ptr [_nFlashDepth]
    mov dword ptr [esp + 0x1c], eax
    cmp ax, dx
    {disp32} jge lighting_at_0449
    mov eax, dword ptr [esp + 0x3c]
    xor ah, ah
    and al, 0x80
    mov word ptr [esp + 0x18], ax
    mov eax, dword ptr [esp + 0x3c]
    xor ah, ah
    and al, 0x40
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esp + 0x1c]
    mov edx, dword ptr [esp + 0x3c]
    inc eax
    xor dh, dh
    shl eax, 8
    or edx, eax
    mov dword ptr [esp + 0x3c], edx
    movsx edx, word ptr [esp + 0xc]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov ebp, OFFSET FLAT:_sector
    add eax, edx
    xor ebx, ebx
    add ebp, eax
    xor edi, edi
    mov dword ptr [esp + 0x24], ebx
    {disp8} mov di, word ptr [ebp]
    mov ax, word ptr [ebp + 2]
    mov esi, edi
    add eax, edi
    shl esi, 5
    mov dword ptr [esp + 0x28], eax
    {noimm8s} add esi, OFFSET FLAT:_wall
    {disp32} jmp lighting_at_02b0
lighting_at_017a:
    movsx ebx, word ptr [esi + 8]
    shl ebx, 5
    mov edx, dword ptr [esi]
    mov ecx, dword ptr [ebx + _wall]
    add edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [esp + 0x14], eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [ebx + _wall + 4]
    add edx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx edx, word ptr [esi + 0xa]
    mov ecx, eax
    cmp edx, -1
    jle lighting_at_01c2
    imul edx, edx, 0x25
    {noimm8s} add edx, OFFSET FLAT:_sector
    jmp lighting_at_01c4
lighting_at_01c2:
    xor edx, edx
lighting_at_01c4:
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov ebx, 0xffffff01
    test ax, ax
    jne lighting_at_01f9
    mov eax, dword ptr [esp + 8]
    sub eax, dword ptr [esp + 0x14]
    test eax, eax
    jns lighting_at_01e0
    neg eax
lighting_at_01e0:
    mov ebx, eax
    mov eax, dword ptr [esp + 4]
    sub eax, ecx
    test eax, eax
    jns lighting_at_01ee
    neg eax
lighting_at_01ee:
    add eax, ebx
    sar eax, 4
    lea ebx, [eax - 0xff]
lighting_at_01f9:
    test bx, bx
    {disp32} jge lighting_at_02ac
    mov ecx, dword ptr [esp + 0x24]
    inc ecx
    movsx eax, bx
    mov dword ptr [esp + 0x24], ecx
    mov ecx, dword ptr [esp + 0x10]
    add ecx, eax
    movsx eax, byte ptr [esi + 0x13]
    mov dword ptr [esp + 0x10], ecx
    cmp eax, 5
    {disp32} jge lighting_at_02ac
    test edx, edx
    je lighting_at_0235
    mov eax, dword ptr [edx + 0x10]
    cmp eax, dword ptr [ebp + 0x10]
    {disp32} jge lighting_at_02ac
lighting_at_0235:
    call GrabFlash_
    test ax, ax
    {disp32} jl lighting_at_0449
    cwde
    shl eax, 2
    mov cl, byte ptr [esp + 0x18]
    {noimm8s} add eax, OFFSET FLAT:_sFlash
    or cl, 2
    mov byte ptr [eax], cl
    mov cl, byte ptr [esi + 0x12]
    mov byte ptr [eax + 3], cl
    mov word ptr [eax + 1], di
    movsx ax, byte ptr [esi + 0x12]
    mov cl, byte ptr [esi + 0x13]
    add eax, ebx
    add cl, 7
    movsx ebx, ax
    mov byte ptr [esi + 0x13], cl
    cmp ebx, -0x7f
    jge lighting_at_027c
    {noimm8s} mov eax, 0xffffff81
lighting_at_027c:
    mov byte ptr [esi + 0x12], al
    cmp word ptr [esp + 0x1c], 0
    jne lighting_at_02ac
    cmp word ptr [esi + 0x10], 0
    jne lighting_at_02ac
    test edx, edx
    je lighting_at_02ac
    movsx eax, word ptr [esp + 0x3c]
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    push eax
    movsx eax, word ptr [esi + 0xa]
    call AddFlash_
lighting_at_02ac:
    inc edi
    add esi, 0x20
lighting_at_02b0:
    movsx eax, word ptr [esp + 0x28]
    cmp edi, eax
    {disp32} jl lighting_at_017a
    cmp word ptr [esp + 0x24], 0
    {disp32} je lighting_at_0449
    movsx eax, byte ptr [ebp + 0x1d]
    cmp eax, 4
    {disp32} jge lighting_at_0449
    call GrabFlash_
    test ax, ax
    {disp32} jl lighting_at_0449
    cwde
    shl eax, 2
    mov dl, byte ptr [esp + 0x18]
    {noimm8s} add eax, OFFSET FLAT:_sFlash
    or dl, 1
    mov byte ptr [eax], dl
    mov edx, dword ptr [esp + 0xc]
    mov word ptr [eax + 1], dx
    mov dl, byte ptr [ebp + 0x15]
    mov byte ptr [eax + 3], dl
    add byte ptr [ebp + 0x1d], 7
    mov esi, dword ptr [esp + 0x10]
    movsx ax, byte ptr [ebp + 0x15]
    add eax, esi
    movsx edx, ax
    cmp edx, -0x7f
    jge lighting_at_0320
    {noimm8s} mov eax, 0xffffff81
lighting_at_0320:
    mov byte ptr [ebp + 0x15], al
    mov al, byte ptr [ebp + 0x1a]
    and al, 1
    movsx eax, al
    test eax, eax
    jne lighting_at_0395
    movsx eax, byte ptr [ebp + 0x1c]
    cmp eax, 4
    jge lighting_at_0395
    call GrabFlash_
    test ax, ax
    jl lighting_at_0395
    cwde
    {noimm8s} mov edx, OFFSET FLAT:_sFlash
    shl eax, 2
    add edx, eax
    mov al, byte ptr [esp + 0x18]
    or al, 3
    mov byte ptr [edx], al
    mov eax, dword ptr [esp + 0xc]
    movsx ebx, ax
    mov word ptr [edx + 1], ax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov al, byte ptr [ebx + eax*4 + _sector + 20]
    mov byte ptr [edx + 3], al
    mov edi, dword ptr [esp + 0x10]
    mov dl, byte ptr [ebp + 0x1c]
    movsx ax, byte ptr [ebp + 0x14]
    add dl, 7
    add eax, edi
    mov byte ptr [ebp + 0x1c], dl
    movsx edx, ax
    cmp edx, -0x7f
    jge lighting_at_0392
    {noimm8s} mov eax, 0xffffff81
lighting_at_0392:
    mov byte ptr [ebp + 0x14], al
lighting_at_0395:
    movsx edi, word ptr [esp + 0xc]
    movsx edi, word ptr [edi*2 + _headspritesect]
    {disp32} jmp lighting_at_0440
lighting_at_03a7:
    imul esi, edi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    movsx eax, byte ptr [esi + 0xf]
    cmp eax, 4
    {disp32} jge lighting_at_0438
    call GrabFlash_
    test ax, ax
    jl lighting_at_0438
    cwde
    shl eax, 2
    mov dl, byte ptr [esp + 0x18]
    {noimm8s} add eax, OFFSET FLAT:_sFlash
    or dl, 4
    mov byte ptr [eax], dl
    mov dl, byte ptr [esi + 0xe]
    mov byte ptr [eax + 3], dl
    mov word ptr [eax + 1], di
    add byte ptr [esi + 0xf], 7
    mov ecx, dword ptr [esp + 0x20]
    {noimm8s} mov eax, 0xffffff01
    test cx, cx
    jne lighting_at_041c
    mov eax, dword ptr [esp + 8]
    sub eax, dword ptr [esi]
    test eax, eax
    jns lighting_at_0401
    neg eax
lighting_at_0401:
    mov edx, eax
    mov ebx, dword ptr [esi + 4]
    mov eax, dword ptr [esp + 4]
    sub eax, ebx
    test eax, eax
    jns lighting_at_0412
    neg eax
lighting_at_0412:
    add eax, edx
    sar eax, 4
    {noimm8s} sub eax, 0xff
lighting_at_041c:
    test ax, ax
    jge lighting_at_0438
    movsx dx, byte ptr [esi + 0xe]
    add eax, edx
    movsx edx, ax
    cmp edx, -0x7f
    jge lighting_at_0435
    {noimm8s} mov eax, 0xffffff81
lighting_at_0435:
    mov byte ptr [esi + 0xe], al
lighting_at_0438:
    movsx edi, word ptr [edi*2 + _nextspritesect]
lighting_at_0440:
    cmp edi, -1
    {disp32} jne lighting_at_03a7
lighting_at_0449:
    add esp, 0x2c
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
    {load} mov eax, eax
lighting_dispatch_0454:
    .long lighting_at_04ef
lighting_dispatch_0458:
    .long lighting_at_0511
lighting_dispatch_045c:
    .long lighting_at_0500
lighting_dispatch_0460:
    .long lighting_at_0522
lighting_dispatch_0464:
    .long lighting_at_058e
lighting_dispatch_0468:
    .long lighting_at_05be
lighting_dispatch_046c:
    .long lighting_at_05a6
lighting_dispatch_0470:
    .long lighting_at_05d6
UndoFlashes_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov dx, word ptr [_nFlashes]
    {noimm8s} mov edi, 0xffffffff
    test dx, dx
    {disp32} je lighting_at_066a
    mov dx, word ptr [_nFirstFlash]
    {disp32} jmp lighting_at_0661
lighting_at_049e:
    movsx eax, dx
    shl eax, 2
    {noimm8s} add eax, OFFSET FLAT:_sFlash
    mov cl, byte ptr [eax]
    and cl, 0x3f
    mov byte ptr [esp + 0x14], cl
    xor ecx, ecx
    mov cl, byte ptr [esp + 0x14]
    mov dword ptr [esp + 8], ecx
    mov cl, byte ptr [eax]
    mov bx, word ptr [eax + 1]
    and cl, 0x80
    {noimm8s} and ecx, 0xff
    {disp32} je lighting_at_056c
    mov ecx, dword ptr [esp + 8]
    dec ecx
    mov dword ptr [esp + 0x10], ecx
    cmp cx, 3
    ja lighting_at_0541
    xor ecx, ecx
    mov cx, word ptr [esp + 0x10]
    jmp dword ptr cs:[ecx*4 + lighting_dispatch_0454]
lighting_at_04ef:
    movsx ecx, bx
    imul ecx, ecx, 0x25
    {noimm8s} add ecx, OFFSET FLAT:_sector
    lea esi, [ecx + 0x15]
    jmp lighting_at_0541
lighting_at_0500:
    movsx ecx, bx
    imul ecx, ecx, 0x25
    {noimm8s} add ecx, OFFSET FLAT:_sector
    lea esi, [ecx + 0x14]
    jmp lighting_at_0541
lighting_at_0511:
    movsx ecx, bx
    shl ecx, 5
    {noimm8s} add ecx, OFFSET FLAT:_wall
    lea esi, [ecx + 0x12]
    jmp lighting_at_0541
lighting_at_0522:
    movsx ecx, bx
    imul ecx, ecx, 0x2b
    movsx ebp, byte ptr [ecx + _sprite + 15]
    cmp ebp, 7
    {disp32} jl lighting_at_05f8
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    lea esi, [ecx + 0xe]
lighting_at_0541:
    movsx cx, byte ptr [esi]
    add ecx, 6
    mov word ptr [esp + 4], cx
    movsx cx, byte ptr [eax + 3]
    mov dword ptr [esp], ecx
    mov ecx, dword ptr [esp + 4]
    cmp cx, word ptr [esp]
    jge lighting_at_056c
    mov al, byte ptr [esp + 4]
    mov edi, edx
    mov byte ptr [esi], al
    {disp32} jmp lighting_at_0656
lighting_at_056c:
    mov ecx, dword ptr [esp + 8]
    dec ecx
    mov dword ptr [esp + 0xc], ecx
    cmp cx, 3
    {disp32} ja lighting_at_05f8
    xor ecx, ecx
    mov cx, word ptr [esp + 0xc]
    jmp dword ptr cs:[ecx*4 + lighting_dispatch_0464]
lighting_at_058e:
    movsx ebx, bx
    imul ebx, ebx, 0x25
    sub byte ptr [ebx + _sector + 29], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sector + 21], al
    jmp lighting_at_05f8
lighting_at_05a6:
    movsx ebx, bx
    imul ebx, ebx, 0x25
    sub byte ptr [ebx + _sector + 28], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sector + 20], al
    jmp lighting_at_05f8
lighting_at_05be:
    movsx ebx, bx
    shl ebx, 5
    sub byte ptr [ebx + _wall + 19], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _wall + 18], al
    jmp lighting_at_05f8
lighting_at_05d6:
    movsx ebx, bx
    imul ebx, ebx, 0x2b
    movsx ecx, byte ptr [ebx + _sprite + 15]
    cmp ecx, 7
    jl lighting_at_05f8
    sub byte ptr [ebx + _sprite + 15], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sprite + 14], al
lighting_at_05f8:
    mov ax, word ptr [_nFlashes]
    dec eax
    mov word ptr [_nFlashes], ax
    cwde
    movsx ebx, di
    mov word ptr [eax*2 + _nFreeFlash], dx
    cmp ebx, -1
    je lighting_at_0629
    movsx eax, dx
    mov ax, word ptr [eax*2 + _nNextFlash]
    mov word ptr [ebx*2 + _nNextFlash], ax
lighting_at_0629:
    mov bx, word ptr [_nFirstFlash]
    cmp dx, bx
    jne lighting_at_0646
    movsx eax, bx
    mov ax, word ptr [eax*2 + _nNextFlash]
    mov word ptr [_nFirstFlash], ax
lighting_at_0646:
    cmp dx, word ptr [_nLastFlash]
    jne lighting_at_0656
    mov word ptr [_nLastFlash], di
lighting_at_0656:
    movsx edx, dx
    mov dx, word ptr [edx*2 + _nNextFlash]
lighting_at_0661:
    test dx, dx
    {disp32} jge lighting_at_049e
lighting_at_066a:
    add esp, 0x18
lighting_at_066d:
    pop ebp
lighting_at_066e:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
AddGlow_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    movsx eax, word ptr [_nGlowCount]
    cmp eax, 0x32
    jge lighting_at_06bc
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [eax*8 + _sGlow + 6], dx
    mov di, word ptr [_nGlowCount]
    mov word ptr [eax*8 + _sGlow + 4], bx
    xor esi, esi
    mov word ptr [eax*8 + _sGlow], cx
    inc edi
    mov word ptr [eax*8 + _sGlow + 2], si
    mov word ptr [_nGlowCount], di
lighting_at_06bc:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
AddFlicker_:
    push ebx
    mov ebx, eax
    movsx eax, word ptr [_nFlickerCount]
    cmp eax, 0x64
    jge lighting_at_070c
    mov word ptr [eax*8 + _sFlicker], dx
    mov word ptr [eax*8 + _sFlicker + 2], bx
    movsx eax, dx
    cmp eax, 0x19
    jl lighting_at_06ed
    {noimm8s} mov edx, 0x18
lighting_at_06ed:
    movsx eax, dx
    movsx edx, word ptr [_nFlickerCount]
    mov eax, dword ptr [eax*4 + _flickermask]
    mov dword ptr [edx*8 + _sFlicker + 4], eax
    inc word ptr [_nFlickerCount]
lighting_at_070c:
    pop ebx
    ret
DoGlows_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, dword ptr [_bDoGlows]
    inc edx
    mov dword ptr [_bDoGlows], edx
    cmp edx, 3
    {disp32} jl lighting_at_066e
    xor ecx, ecx
    xor edi, edi
    xor ebx, ebx
    mov dword ptr [_bDoGlows], ecx
    {disp32} jmp lighting_at_07d5
lighting_at_073a:
    mov si, word ptr [ebx + _sGlow + 2]
    inc esi
    mov dx, word ptr [ebx + _sGlow + 4]
    mov word ptr [ebx + _sGlow + 2], si
    mov eax, esi
    mov si, word ptr [ebx + _sGlow + 6]
    mov cl, byte ptr [ebx + _sGlow]
    cmp ax, si
    jl lighting_at_077d
    xor eax, eax
    mov word ptr [ebx + _sGlow + 2], ax
    mov ax, word ptr [ebx + _sGlow]
    neg eax
    mov word ptr [ebx + _sGlow], ax
lighting_at_077d:
    movsx eax, dx
    imul eax, eax, 0x25
    add byte ptr [eax + _sector + 20], cl
    mov dh, byte ptr [eax + _sector + 21]
    add dh, cl
    xor esi, esi
    mov byte ptr [eax + _sector + 21], dh
    mov si, word ptr [eax + _sector]
    mov ax, word ptr [eax + _sector + 2]
    {noimm8s} and eax, 0xffff
    add eax, esi
    lea edx, [eax - 1]
    mov eax, edx
    shl esi, 5
    shl eax, 5
    jmp lighting_at_07cd
lighting_at_07bb:
    mov ch, byte ptr [eax + _wall + 18]
    sub eax, 0x20
    add ch, cl
    dec edx
    mov byte ptr [eax + _wall + 50], ch
lighting_at_07cd:
    cmp eax, esi
    jge lighting_at_07bb
    add ebx, 8
    inc edi
lighting_at_07d5:
    movsx eax, word ptr [_nGlowCount]
    cmp edi, eax
    {disp32} jl lighting_at_073a
    {disp32} jmp lighting_at_066e
DoFlickers_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    xor byte ptr [_bDoFlicks], 1
    cmp dword ptr [_bDoFlicks], 0
    {disp32} je lighting_at_066d
    xor edi, edi
    xor ebx, ebx
    {disp32} jmp lighting_at_08a3
lighting_at_080c:
    mov eax, dword ptr [ebx + _sFlicker + 4]
    mov ecx, dword ptr [ebx + _sFlicker + 4]
    and eax, 1
    shr ecx, 1
    mov edx, eax
    mov ebp, ecx
    shl edx, 0x1f
    or ebp, edx
    mov si, word ptr [ebx + _sFlicker + 2]
    mov edx, ebp
    and edx, 1
    mov dword ptr [ebx + _sFlicker + 4], ebp
    xor edx, eax
    je lighting_at_089f
    test eax, eax
    jne lighting_at_084a
    mov cl, byte ptr [ebx + _sFlicker]
    neg cl
    jmp lighting_at_0850
lighting_at_084a:
    mov cl, byte ptr [ebx + _sFlicker]
lighting_at_0850:
    movsx eax, si
    imul eax, eax, 0x25
    add byte ptr [eax + _sector + 20], cl
    mov dh, byte ptr [eax + _sector + 21]
    add dh, cl
    xor esi, esi
    mov byte ptr [eax + _sector + 21], dh
    xor edx, edx
    mov si, word ptr [eax + _sector]
    mov dx, word ptr [eax + _sector + 2]
    add edx, esi
    dec edx
    mov eax, edx
    shl esi, 5
    shl eax, 5
    jmp lighting_at_089b
lighting_at_0889:
    mov ch, byte ptr [eax + _wall + 18]
    sub eax, 0x20
    add ch, cl
    dec edx
    mov byte ptr [eax + _wall + 50], ch
lighting_at_089b:
    cmp eax, esi
    jge lighting_at_0889
lighting_at_089f:
    add ebx, 8
    inc edi
lighting_at_08a3:
    movsx eax, word ptr [_nFlickerCount]
    cmp edi, eax
    {disp32} jl lighting_at_080c
    {disp32} jmp lighting_at_066d
AddFlow_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov ecx, eax
    mov esi, edx
    mov dword ptr [esp + 4], ebx
    movsx eax, word ptr [_nFlowCount]
    {noimm8s} cmp eax, 0x177
    {disp32} jge lighting_at_0a33
    mov dx, word ptr [_nFlowCount]
    movsx ebx, dx
    mov eax, ebx
    shl eax, 3
    inc edx
    sub eax, ebx
    mov word ptr [_nFlowCount], dx
    shl eax, 2
    movsx edx, word ptr [esp + 4]
    {noimm8s} add eax, OFFSET FLAT:_sFlowInfo
    cmp edx, 2
    {disp32} jge lighting_at_098c
    movsx ebx, cx
    imul ebx, ebx, 0x2b
    mov dx, word ptr [ebx + _sprite + 33]
    movsx ecx, dx
    mov dword ptr [esp], edx
    mov edx, ecx
    shl edx, 3
    add edx, ecx
    mov dx, word ptr [ecx + edx*4 + _sector + 6]
    movsx edx, dx
    movsx ecx, word ptr [edx*2 + _tilesizx]
    shl ecx, 0xe
    dec ecx
    mov bx, word ptr [ebx + _sprite + 23]
    mov dword ptr [eax + 0x14], ecx
    movsx edx, word ptr [edx*2 + _tilesizy]
    shl edx, 0xe
    dec edx
    mov dword ptr [eax + 0x18], edx
    movsx edx, bx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    movsx ecx, si
    neg edx
    imul edx, ecx
    and bh, 7
    mov dword ptr [eax + 0xc], edx
    movsx edx, bx
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, ecx
    mov dword ptr [eax + 0x10], edx
    {disp32} jmp lighting_at_0a18
lighting_at_098c:
    jne lighting_at_0995
    {noimm8s} mov edi, 0x200
    jmp lighting_at_099a
lighting_at_0995:
    {noimm8s} mov edi, 0x600
lighting_at_099a:
    movsx edx, cx
    shl edx, 5
    mov dword ptr [esp], ecx
    mov bx, word ptr [edx + _wall + 14]
    xor ecx, ecx
    movsx ebx, bx
    mov cl, byte ptr [edx + _wall + 22]
    movsx ebp, word ptr [ebx*2 + _tilesizx]
    imul ecx, ebp
    shl ecx, 8
    mov dword ptr [eax + 0x14], ecx
    xor ecx, ecx
    mov cl, byte ptr [edx + _wall + 23]
    movsx edx, word ptr [ebx*2 + _tilesizy]
    imul edx, ecx
    movsx ebx, di
    {noimm8s} add ebx, 0x200
    shl edx, 8
    {noimm8s} and ebx, 0x7ff
    mov dword ptr [eax + 0x18], edx
    movsx ebx, word ptr [ebx*2 + _sintable]
    movsx edx, si
    neg ebx
    imul ebx, edx
    {noimm8s} and edi, 0x7ff
    mov dword ptr [eax + 0xc], ebx
    movsx ebx, di
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, edx
    mov dword ptr [eax + 0x10], ebx
lighting_at_0a18:
    {noimm8s} mov dword ptr [eax + 8], 0
    mov edx, dword ptr [eax + 8]
    mov dword ptr [eax + 4], edx
    mov edx, dword ptr [esp]
    mov word ptr [eax], dx
    mov edx, dword ptr [esp + 4]
    mov word ptr [eax + 2], dx
lighting_at_0a33:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    nop
lighting_dispatch_0a3c:
    .long lighting_at_0ad1
lighting_dispatch_0a40:
    .long lighting_at_0a90
lighting_dispatch_0a44:
    .long lighting_at_0b0e
lighting_dispatch_0a48:
    .long lighting_at_0b54
DoFlows_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov eax, OFFSET FLAT:_sFlowInfo
    xor edx, edx
    {disp32} jmp lighting_at_0ba2
lighting_at_0a5e:
    mov ebx, dword ptr [eax + 0xc]
    mov ecx, dword ptr [eax + 4]
    mov esi, dword ptr [eax + 8]
    add ecx, ebx
    mov ebx, dword ptr [eax + 0x10]
    mov dword ptr [eax + 4], ecx
    add esi, ebx
    mov bx, word ptr [eax + 2]
    mov dword ptr [eax + 8], esi
    cmp bx, 3
    {disp32} ja lighting_at_0b9e
    {noimm8s} and ebx, 0xffff
    jmp dword ptr cs:[ebx*4 + lighting_dispatch_0a3c]
lighting_at_0a90:
    mov ebx, dword ptr [eax + 4]
    sar ebx, 0xe
    mov cl, bl
    movsx ebx, word ptr [eax]
    imul ebx, ebx, 0x25
    mov byte ptr [ebx + _sector + 22], cl
    movsx ebx, word ptr [eax]
    imul ebx, ebx, 0x25
    mov ecx, dword ptr [eax + 8]
    sar ecx, 0xe
    mov byte ptr [ebx + _sector + 24], cl
    mov ebx, dword ptr [eax + 0x14]
    mov esi, dword ptr [eax + 4]
    mov edi, dword ptr [eax + 8]
    and esi, ebx
    mov ebx, dword ptr [eax + 0x18]
    mov dword ptr [eax + 4], esi
    and edi, ebx
    mov dword ptr [eax + 8], edi
    {disp32} jmp lighting_at_0b9e
lighting_at_0ad1:
    mov ebx, dword ptr [eax + 0x14]
    mov ebp, dword ptr [eax + 4]
    mov ecx, dword ptr [eax + 8]
    and ebp, ebx
    and ecx, dword ptr [eax + 0x18]
    movsx ebx, word ptr [eax]
    imul ebx, ebx, 0x25
    mov dword ptr [eax + 4], ebp
    mov dword ptr [eax + 8], ecx
    mov ecx, dword ptr [eax + 4]
    sar ecx, 0xe
    mov byte ptr [ebx + _sector + 23], cl
    movsx ebx, word ptr [eax]
    imul ebx, ebx, 0x25
    mov ecx, dword ptr [eax + 8]
    sar ecx, 0xe
    mov byte ptr [ebx + _sector + 25], cl
    {disp32} jmp lighting_at_0b9e
lighting_at_0b0e:
    mov ebx, dword ptr [eax + 4]
    sar ebx, 0xe
    mov cl, bl
    movsx ebx, word ptr [eax]
    shl ebx, 5
    mov byte ptr [ebx + _wall + 24], cl
    mov ebx, dword ptr [eax + 8]
    sar ebx, 0xe
    mov cl, bl
    movsx ebx, word ptr [eax]
    shl ebx, 5
    mov byte ptr [ebx + _wall + 25], cl
    mov edi, dword ptr [eax + 4]
    test edi, edi
    jge lighting_at_0b46
    mov ebx, dword ptr [eax + 0x14]
    lea ebp, [edi + ebx]
    mov dword ptr [eax + 4], ebp
lighting_at_0b46:
    cmp dword ptr [eax + 8], 0
    jge lighting_at_0b9e
    mov ebx, dword ptr [eax + 0x18]
    add dword ptr [eax + 8], ebx
    jmp lighting_at_0b9e
lighting_at_0b54:
    mov ebx, dword ptr [eax + 4]
    sar ebx, 0xe
    mov cl, bl
    movsx ebx, word ptr [eax]
    shl ebx, 5
    mov byte ptr [ebx + _wall + 24], cl
    mov ebx, dword ptr [eax + 8]
    sar ebx, 0xe
    mov cl, bl
    movsx ebx, word ptr [eax]
    shl ebx, 5
    mov byte ptr [ebx + _wall + 25], cl
    mov ebx, dword ptr [eax + 4]
    mov edi, dword ptr [eax + 0x14]
    cmp ebx, edi
    jl lighting_at_0b8d
    mov ebp, ebx
    sub ebp, edi
    mov dword ptr [eax + 4], ebp
lighting_at_0b8d:
    mov ebx, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0x18]
    cmp ebx, ecx
    jl lighting_at_0b9e
    mov esi, ebx
    sub esi, ecx
    mov dword ptr [eax + 8], esi
lighting_at_0b9e:
    inc edx
    add eax, 0x1c
lighting_at_0ba2:
    movsx ebx, word ptr [_nFlowCount]
    cmp edx, ebx
    {disp32} jl lighting_at_0a5e
    {disp32} jmp lighting_at_066d
DoLights_:
    call DoFlickers_
    call DoGlows_
    {disp32} jmp DoFlows_
SetTorch_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 0x34
    cmp dx, word ptr [_bTorch]
    {disp32} je lighting_at_0ccf
    mov ebx, dword ptr [_nLocalPlayer]
    cwde
    cmp eax, ebx
    {disp32} jne lighting_at_0ccf
    mov esi, dword ptr [_palookup + 12]
    mov eax, dword ptr [_palookup + 8]
    mov dword ptr [_palookup + 8], esi
    mov dword ptr [_palookup + 12], eax
    mov esi, dword ptr [_origpalookup + 12]
    mov eax, dword ptr [_origpalookup + 8]
    mov dword ptr [_origpalookup + 8], esi
    mov dword ptr [_origpalookup + 12], eax
    mov esi, dword ptr [_origpalookup + 40]
    mov eax, dword ptr [_origpalookup + 36]
    mov dword ptr [_origpalookup + 36], esi
    mov dword ptr [_origpalookup + 40], eax
    mov eax, dword ptr [_palookup + 36]
    mov esi, dword ptr [_palookup + 40]
    mov dword ptr [_palookup + 40], eax
    movsx eax, dx
    mov dword ptr [_palookup + 36], esi
    cmp eax, 2
    jne lighting_at_0c5d
    cmp word ptr [_bTorch], 0
    sete al
    xor ah, ah
    mov word ptr [_bTorch], ax
    jmp lighting_at_0c64
lighting_at_0c5d:
    mov word ptr [_bTorch], dx
lighting_at_0c64:
    cmp word ptr [_bTorch], 0
    je lighting_at_0c7a
    {noimm8s} mov eax, 0xc
    xor edx, edx
    call PlayLocalSound_
lighting_at_0c7a:
    mov edi, esp
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 1004
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    cmp word ptr [_bTorch], 0
    je lighting_at_0c96
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 1014
    jmp lighting_at_0c9b
lighting_at_0c96:
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 1018
lighting_at_0c9b:
    mov edi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
lighting_at_0ca6:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je lighting_at_0cbe
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne lighting_at_0ca6
lighting_at_0cbe:
    pop edi
    mov eax, esp
    push eax
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 8
lighting_at_0ccf:
    add esp, 0x34
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
BuildFlash_:
    mov edx, dword ptr [_nLocalPlayer]
    cwde
    cmp eax, edx
    jne lighting_at_0cf4
    movsx eax, bx
    mov ebx, eax
    mov dword ptr [_flash], eax
    neg ebx
    mov dword ptr [_flash], ebx
lighting_at_0cf4:
    ret
ps_module_end:
