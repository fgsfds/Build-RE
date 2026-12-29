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
    {noimm8s} cmp eax, 0x1f4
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
    {noimm8s} cmp edx, 0x1f4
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
    sub esp, 0x14
    push eax
    push edx
    push ebx
    push ecx
    movsx eax, word ptr [esp + 0x34]
    xor edx, edx
    sar eax, 8
    mov dword ptr [esp + 0x10], edx
    mov dx, word ptr [_nFlashDepth]
    mov dword ptr [esp + 0x18], eax
    cmp ax, dx
    {disp32} jge lighting_at_042f
    mov eax, dword ptr [esp + 0x34]
    xor ah, ah
    and al, 0xc0
    mov word ptr [esp + 0x14], ax
    mov eax, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 0x34]
    inc eax
    xor dh, dh
    shl eax, 8
    or edx, eax
    mov dword ptr [esp + 0x34], edx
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
    mov dword ptr [esp + 0x20], ebx
    {disp8} mov di, word ptr [ebp]
    mov ax, word ptr [ebp + 2]
    mov esi, edi
    add eax, edi
    shl esi, 5
    mov dword ptr [esp + 0x1c], eax
    {noimm8s} add esi, OFFSET FLAT:_wall
    {disp32} jmp lighting_at_0287
lighting_at_016e:
    movsx ebx, word ptr [esi + 8]
    shl ebx, 5
    mov edx, dword ptr [esi]
    mov ecx, dword ptr [ebx + _wall]
    add edx, ecx
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ecx, eax
    mov edx, dword ptr [esi + 4]
    mov eax, dword ptr [ebx + _wall + 4]
    add edx, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx edx, word ptr [esi + 0xa]
    mov ebx, eax
    cmp edx, -1
    jle lighting_at_01b4
    imul edx, edx, 0x25
    {noimm8s} add edx, OFFSET FLAT:_sector
    jmp lighting_at_01b6
lighting_at_01b4:
    xor edx, edx
lighting_at_01b6:
    mov eax, dword ptr [esp + 8]
    sub eax, ecx
    test eax, eax
    jns lighting_at_01c2
    neg eax
lighting_at_01c2:
    mov ecx, eax
    mov eax, dword ptr [esp + 4]
    sub eax, ebx
    test eax, eax
    jns lighting_at_01d0
    neg eax
lighting_at_01d0:
    add eax, ecx
    sar eax, 4
    {noimm8s} sub eax, 0xff
    mov ebx, eax
    test ax, ax
    {disp32} jge lighting_at_0283
    mov ecx, dword ptr [esp + 0x20]
    inc ecx
    cwde
    mov dword ptr [esp + 0x20], ecx
    add dword ptr [esp + 0x10], eax
    test edx, edx
    je lighting_at_0203
    mov eax, dword ptr [edx + 0x10]
    cmp eax, dword ptr [ebp + 0x10]
    {disp32} jge lighting_at_0283
lighting_at_0203:
    movsx eax, byte ptr [esi + 0x13]
    cmp eax, 5
    {disp32} jge lighting_at_0283
    call GrabFlash_
    test ax, ax
    jl lighting_at_0283
    cwde
    shl eax, 2
    mov cl, byte ptr [esp + 0x14]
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
    jge lighting_at_0253
    {noimm8s} mov eax, 0xffffff81
lighting_at_0253:
    mov byte ptr [esi + 0x12], al
    cmp word ptr [esp + 0x18], 0
    jne lighting_at_0283
    cmp word ptr [esi + 0x10], 0
    jne lighting_at_0283
    test edx, edx
    je lighting_at_0283
    movsx eax, word ptr [esp + 0x34]
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    push eax
    movsx eax, word ptr [esi + 0xa]
    call AddFlash_
lighting_at_0283:
    inc edi
    add esi, 0x20
lighting_at_0287:
    movsx eax, word ptr [esp + 0x1c]
    cmp edi, eax
    {disp32} jl lighting_at_016e
    cmp word ptr [esp + 0x20], 0
    {disp32} je lighting_at_042f
    mov eax, dword ptr [esp + 0x10]
    xor ebx, ebx
    mov edx, eax
    mov bx, word ptr [ebp + 2]
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 0x10], eax
    movsx eax, byte ptr [ebp + 0x1d]
    cmp eax, 4
    {disp32} jge lighting_at_042f
    call GrabFlash_
    test ax, ax
    {disp32} jl lighting_at_042f
    cwde
    shl eax, 2
    mov dl, byte ptr [esp + 0x14]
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
    jge lighting_at_030c
    {noimm8s} mov eax, 0xffffff81
lighting_at_030c:
    mov byte ptr [ebp + 0x15], al
    mov al, byte ptr [ebp + 0x1a]
    and al, 1
    movsx eax, al
    test eax, eax
    jne lighting_at_0382
    movsx eax, byte ptr [ebp + 0x1c]
    cmp eax, 4
    jge lighting_at_0382
    call GrabFlash_
    test ax, ax
    jl lighting_at_0382
    movsx edx, ax
    shl edx, 2
    mov al, byte ptr [esp + 0x14]
    {noimm8s} add edx, OFFSET FLAT:_sFlash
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
    jge lighting_at_037f
    {noimm8s} mov eax, 0xffffff81
lighting_at_037f:
    mov byte ptr [ebp + 0x14], al
lighting_at_0382:
    movsx edi, word ptr [esp + 0xc]
    movsx edi, word ptr [edi*2 + _headspritesect]
    {disp32} jmp lighting_at_0426
lighting_at_0394:
    imul esi, edi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    movsx eax, byte ptr [esi + 0xf]
    cmp eax, 4
    {disp32} jge lighting_at_041e
    call GrabFlash_
    test ax, ax
    jl lighting_at_041e
    cwde
    shl eax, 2
    mov dl, byte ptr [esp + 0x14]
    {noimm8s} add eax, OFFSET FLAT:_sFlash
    or dl, 4
    mov byte ptr [eax], dl
    mov dl, byte ptr [esi + 0xe]
    mov byte ptr [eax + 3], dl
    mov word ptr [eax + 1], di
    mov eax, dword ptr [esp + 8]
    mov ch, byte ptr [esi + 0xf]
    mov ebp, dword ptr [esi]
    add ch, 7
    sub eax, ebp
    mov byte ptr [esi + 0xf], ch
    test eax, eax
    jns lighting_at_03e7
    neg eax
lighting_at_03e7:
    mov edx, eax
    mov ebx, dword ptr [esi + 4]
    mov eax, dword ptr [esp + 4]
    sub eax, ebx
    test eax, eax
    jns lighting_at_03f8
    neg eax
lighting_at_03f8:
    add eax, edx
    sar eax, 4
    {noimm8s} sub eax, 0xff
    test ax, ax
    jge lighting_at_041e
    movsx dx, byte ptr [esi + 0xe]
    add eax, edx
    movsx edx, ax
    cmp edx, -0x7f
    jge lighting_at_041b
    {noimm8s} mov eax, 0xffffff81
lighting_at_041b:
    mov byte ptr [esi + 0xe], al
lighting_at_041e:
    movsx edi, word ptr [edi*2 + _nextspritesect]
lighting_at_0426:
    cmp edi, -1
    {disp32} jne lighting_at_0394
lighting_at_042f:
    add esp, 0x24
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
lighting_dispatch_0438:
    .long lighting_at_04d3
lighting_dispatch_043c:
    .long lighting_at_04f5
lighting_dispatch_0440:
    .long lighting_at_04e4
lighting_dispatch_0444:
    .long lighting_at_0506
lighting_dispatch_0448:
    .long lighting_at_0572
lighting_dispatch_044c:
    .long lighting_at_05a2
lighting_dispatch_0450:
    .long lighting_at_058a
lighting_dispatch_0454:
    .long lighting_at_05ba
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
    {disp32} je lighting_at_064e
    mov dx, word ptr [_nFirstFlash]
    {disp32} jmp lighting_at_0645
lighting_at_0482:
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
    {disp32} je lighting_at_0550
    mov ecx, dword ptr [esp + 8]
    dec ecx
    mov dword ptr [esp + 0x10], ecx
    cmp cx, 3
    ja lighting_at_0525
    xor ecx, ecx
    mov cx, word ptr [esp + 0x10]
    jmp dword ptr cs:[ecx*4 + lighting_dispatch_0438]
lighting_at_04d3:
    movsx ecx, bx
    imul ecx, ecx, 0x25
    {noimm8s} add ecx, OFFSET FLAT:_sector
    lea esi, [ecx + 0x15]
    jmp lighting_at_0525
lighting_at_04e4:
    movsx ecx, bx
    imul ecx, ecx, 0x25
    {noimm8s} add ecx, OFFSET FLAT:_sector
    lea esi, [ecx + 0x14]
    jmp lighting_at_0525
lighting_at_04f5:
    movsx ecx, bx
    shl ecx, 5
    {noimm8s} add ecx, OFFSET FLAT:_wall
    lea esi, [ecx + 0x12]
    jmp lighting_at_0525
lighting_at_0506:
    movsx ecx, bx
    imul ecx, ecx, 0x2b
    movsx ebp, byte ptr [ecx + _sprite + 15]
    cmp ebp, 7
    {disp32} jl lighting_at_05dc
    {noimm8s} add ecx, OFFSET FLAT:_sprite
    lea esi, [ecx + 0xe]
lighting_at_0525:
    movsx cx, byte ptr [esi]
    add ecx, 6
    mov word ptr [esp + 4], cx
    movsx cx, byte ptr [eax + 3]
    mov dword ptr [esp], ecx
    mov ecx, dword ptr [esp + 4]
    cmp cx, word ptr [esp]
    jge lighting_at_0550
    mov al, byte ptr [esp + 4]
    mov edi, edx
    mov byte ptr [esi], al
    {disp32} jmp lighting_at_063a
lighting_at_0550:
    mov ecx, dword ptr [esp + 8]
    dec ecx
    mov dword ptr [esp + 0xc], ecx
    cmp cx, 3
    {disp32} ja lighting_at_05dc
    xor ecx, ecx
    mov cx, word ptr [esp + 0xc]
    jmp dword ptr cs:[ecx*4 + lighting_dispatch_0448]
lighting_at_0572:
    movsx ebx, bx
    imul ebx, ebx, 0x25
    sub byte ptr [ebx + _sector + 29], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sector + 21], al
    jmp lighting_at_05dc
lighting_at_058a:
    movsx ebx, bx
    imul ebx, ebx, 0x25
    sub byte ptr [ebx + _sector + 28], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sector + 20], al
    jmp lighting_at_05dc
lighting_at_05a2:
    movsx ebx, bx
    shl ebx, 5
    sub byte ptr [ebx + _wall + 19], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _wall + 18], al
    jmp lighting_at_05dc
lighting_at_05ba:
    movsx ebx, bx
    imul ebx, ebx, 0x2b
    movsx ecx, byte ptr [ebx + _sprite + 15]
    cmp ecx, 7
    jl lighting_at_05dc
    sub byte ptr [ebx + _sprite + 15], 7
    mov al, byte ptr [eax + 3]
    mov byte ptr [ebx + _sprite + 14], al
lighting_at_05dc:
    mov ax, word ptr [_nFlashes]
    dec eax
    mov word ptr [_nFlashes], ax
    cwde
    movsx ebx, di
    mov word ptr [eax*2 + _nFreeFlash], dx
    cmp ebx, -1
    je lighting_at_060d
    movsx eax, dx
    mov ax, word ptr [eax*2 + _nNextFlash]
    mov word ptr [ebx*2 + _nNextFlash], ax
lighting_at_060d:
    mov bx, word ptr [_nFirstFlash]
    cmp dx, bx
    jne lighting_at_062a
    movsx eax, bx
    mov ax, word ptr [eax*2 + _nNextFlash]
    mov word ptr [_nFirstFlash], ax
lighting_at_062a:
    cmp dx, word ptr [_nLastFlash]
    jne lighting_at_063a
    mov word ptr [_nLastFlash], di
lighting_at_063a:
    movsx edx, dx
    mov dx, word ptr [edx*2 + _nNextFlash]
lighting_at_0645:
    test dx, dx
    {disp32} jge lighting_at_0482
lighting_at_064e:
    add esp, 0x18
lighting_at_0651:
    pop ebp
lighting_at_0652:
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
    jge lighting_at_06a0
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [eax*8 + _sGlow + 6], dx
    mov di, word ptr [_nGlowCount]
    mov word ptr [eax*8 + _sGlow + 4], bx
    xor esi, esi
    mov word ptr [eax*8 + _sGlow], cx
    inc edi
    mov word ptr [eax*8 + _sGlow + 2], si
    mov word ptr [_nGlowCount], di
lighting_at_06a0:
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
    jge lighting_at_06f0
    mov word ptr [eax*8 + _sFlicker], dx
    mov word ptr [eax*8 + _sFlicker + 2], bx
    movsx eax, dx
    cmp eax, 0x19
    jl lighting_at_06d1
    {noimm8s} mov edx, 0x18
lighting_at_06d1:
    movsx eax, dx
    movsx edx, word ptr [_nFlickerCount]
    mov eax, dword ptr [eax*4 + _flickermask]
    mov dword ptr [edx*8 + _sFlicker + 4], eax
    inc word ptr [_nFlickerCount]
lighting_at_06f0:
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
    {disp32} jl lighting_at_0652
    xor ecx, ecx
    xor edi, edi
    xor ebx, ebx
    mov dword ptr [_bDoGlows], ecx
    {disp32} jmp lighting_at_07b9
lighting_at_071e:
    mov si, word ptr [ebx + _sGlow + 2]
    inc esi
    mov dx, word ptr [ebx + _sGlow + 4]
    mov word ptr [ebx + _sGlow + 2], si
    mov eax, esi
    mov si, word ptr [ebx + _sGlow + 6]
    mov cl, byte ptr [ebx + _sGlow]
    cmp ax, si
    jl lighting_at_0761
    xor eax, eax
    mov word ptr [ebx + _sGlow + 2], ax
    mov ax, word ptr [ebx + _sGlow]
    neg eax
    mov word ptr [ebx + _sGlow], ax
lighting_at_0761:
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
    jmp lighting_at_07b1
lighting_at_079f:
    mov ch, byte ptr [eax + _wall + 18]
    sub eax, 0x20
    add ch, cl
    dec edx
    mov byte ptr [eax + _wall + 50], ch
lighting_at_07b1:
    cmp eax, esi
    jge lighting_at_079f
    add ebx, 8
    inc edi
lighting_at_07b9:
    movsx eax, word ptr [_nGlowCount]
    cmp edi, eax
    {disp32} jl lighting_at_071e
    {disp32} jmp lighting_at_0652
DoFlickers_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    xor byte ptr [_bDoFlicks], 1
    cmp dword ptr [_bDoFlicks], 0
    {disp32} je lighting_at_0651
    xor edi, edi
    xor ebx, ebx
    {disp32} jmp lighting_at_0887
lighting_at_07f0:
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
    je lighting_at_0883
    test eax, eax
    jne lighting_at_082e
    mov cl, byte ptr [ebx + _sFlicker]
    neg cl
    jmp lighting_at_0834
lighting_at_082e:
    mov cl, byte ptr [ebx + _sFlicker]
lighting_at_0834:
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
    jmp lighting_at_087f
lighting_at_086d:
    mov ch, byte ptr [eax + _wall + 18]
    sub eax, 0x20
    add ch, cl
    dec edx
    mov byte ptr [eax + _wall + 50], ch
lighting_at_087f:
    cmp eax, esi
    jge lighting_at_086d
lighting_at_0883:
    add ebx, 8
    inc edi
lighting_at_0887:
    movsx eax, word ptr [_nFlickerCount]
    cmp edi, eax
    {disp32} jl lighting_at_07f0
    {disp32} jmp lighting_at_0651
AddFlow_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov ecx, eax
    mov edi, edx
    mov dword ptr [esp + 4], ebx
    movsx eax, word ptr [_nFlowCount]
    {noimm8s} cmp eax, 0x177
    {disp32} jge lighting_at_0a29
    mov bx, word ptr [_nFlowCount]
    movsx edx, bx
    mov eax, edx
    shl eax, 3
    inc ebx
    sub eax, edx
    mov word ptr [_nFlowCount], bx
    shl eax, 2
    movsx edx, word ptr [esp + 4]
    {noimm8s} add eax, OFFSET FLAT:_sFlowInfo
    cmp edx, 2
    {disp32} jge lighting_at_096d
    movsx ebx, cx
    imul ebx, ebx, 0x2b
    mov si, word ptr [ebx + _sprite + 33]
    movsx ecx, si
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
    movsx ecx, bx
    shl edx, 0xe
    {noimm8s} add ecx, 0x200
    dec edx
    {noimm8s} and ecx, 0x7ff
    mov dword ptr [eax + 0x18], edx
    movsx ecx, word ptr [ecx*2 + _sintable]
    movsx edx, di
    neg ecx
    imul ecx, edx
    and bh, 7
    movsx ebx, bx
    mov dword ptr [eax + 0xc], ecx
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, edx
    mov dword ptr [eax + 0x10], ebx
    {disp32} jmp lighting_at_0a11
lighting_at_096d:
    jne lighting_at_0979
    {noimm8s} mov dword ptr [esp + 8], 0x200
    jmp lighting_at_0981
lighting_at_0979:
    {noimm8s} mov dword ptr [esp + 8], 0x600
lighting_at_0981:
    movsx edx, si
    shl edx, 5
    mov bx, word ptr [edx + _wall + 14]
    movsx edx, cx
    mov esi, ecx
    shl edx, 5
    xor ecx, ecx
    mov cl, byte ptr [edx + _wall + 22]
    mov dword ptr [esp], ecx
    movsx ebx, bx
    mov ebp, dword ptr [esp]
    movsx ecx, word ptr [ebx*2 + _tilesizx]
    imul ecx, ebp
    shl ecx, 8
    mov dword ptr [eax + 0x14], ecx
    mov dl, byte ptr [edx + _wall + 23]
    {noimm8s} and edx, 0xff
    movsx ebx, word ptr [ebx*2 + _tilesizy]
    imul edx, ebx
    shl edx, 8
    mov dword ptr [eax + 0x18], edx
    movsx edx, word ptr [esp + 8]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    movsx ebx, di
    neg edx
    imul edx, ebx
    mov dword ptr [eax + 0xc], edx
    mov edx, dword ptr [esp + 8]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, ebx
    mov dword ptr [eax + 0x10], edx
lighting_at_0a11:
    {noimm8s} mov dword ptr [eax + 8], 0
    mov word ptr [eax], si
    mov edx, dword ptr [eax + 8]
    mov dword ptr [eax + 4], edx
    mov edx, dword ptr [esp + 4]
    mov word ptr [eax + 2], dx
lighting_at_0a29:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
    {disp8} lea eax, [eax]
lighting_dispatch_0a34:
    .long lighting_at_0ac9
lighting_dispatch_0a38:
    .long lighting_at_0a88
lighting_dispatch_0a3c:
    .long lighting_at_0b06
lighting_dispatch_0a40:
    .long lighting_at_0b4c
DoFlows_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov eax, OFFSET FLAT:_sFlowInfo
    xor edx, edx
    {disp32} jmp lighting_at_0b9a
lighting_at_0a56:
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
    {disp32} ja lighting_at_0b96
    {noimm8s} and ebx, 0xffff
    jmp dword ptr cs:[ebx*4 + lighting_dispatch_0a34]
lighting_at_0a88:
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
    {disp32} jmp lighting_at_0b96
lighting_at_0ac9:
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
    {disp32} jmp lighting_at_0b96
lighting_at_0b06:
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
    jge lighting_at_0b3e
    mov ebx, dword ptr [eax + 0x14]
    lea ebp, [edi + ebx]
    mov dword ptr [eax + 4], ebp
lighting_at_0b3e:
    cmp dword ptr [eax + 8], 0
    jge lighting_at_0b96
    mov ebx, dword ptr [eax + 0x18]
    add dword ptr [eax + 8], ebx
    jmp lighting_at_0b96
lighting_at_0b4c:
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
    jl lighting_at_0b85
    mov ebp, ebx
    sub ebp, edi
    mov dword ptr [eax + 4], ebp
lighting_at_0b85:
    mov ebx, dword ptr [eax + 8]
    mov ecx, dword ptr [eax + 0x18]
    cmp ebx, ecx
    jl lighting_at_0b96
    mov esi, ebx
    sub esi, ecx
    mov dword ptr [eax + 8], esi
lighting_at_0b96:
    inc edx
    add eax, 0x1c
lighting_at_0b9a:
    movsx ebx, word ptr [_nFlowCount]
    cmp edx, ebx
    {disp32} jl lighting_at_0a56
    {disp32} jmp lighting_at_0651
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
    {disp32} je lighting_at_0cc7
    mov ebx, dword ptr [_nLocalPlayer]
    cwde
    cmp eax, ebx
    {disp32} jne lighting_at_0cc7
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
    jne lighting_at_0c55
    cmp word ptr [_bTorch], 0
    sete al
    xor ah, ah
    mov word ptr [_bTorch], ax
    jmp lighting_at_0c5c
lighting_at_0c55:
    mov word ptr [_bTorch], dx
lighting_at_0c5c:
    cmp word ptr [_bTorch], 0
    je lighting_at_0c72
    {noimm8s} mov eax, 0xc
    xor edx, edx
    call PlayLocalSound_
lighting_at_0c72:
    mov edi, esp
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 936
    movsd dword ptr es:[edi], dword ptr [esi]
    movsd dword ptr es:[edi], dword ptr [esi]
    movsw word ptr es:[edi], word ptr [esi]
    cmp word ptr [_bTorch], 0
    je lighting_at_0c8e
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 946
    jmp lighting_at_0c93
lighting_at_0c8e:
    {noimm8s} mov esi, OFFSET FLAT:__nullarea + 950
lighting_at_0c93:
    mov edi, esp
    push edi
    {load} sub ecx, ecx
    dec ecx
    mov al, 0
    repne scasb al, byte ptr es:[edi]
    dec edi
lighting_at_0c9e:
    mov al, byte ptr [esi]
    mov byte ptr [edi], al
    cmp al, 0
    je lighting_at_0cb6
    mov al, byte ptr [esi + 1]
    add esi, 2
    mov byte ptr [edi + 1], al
    add edi, 2
    cmp al, 0
    jne lighting_at_0c9e
lighting_at_0cb6:
    pop edi
    mov eax, esp
    push eax
    {noimm8s} push 0x96
    call StatusMessage_
    add esp, 8
lighting_at_0cc7:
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
    jne lighting_at_0cec
    movsx eax, bx
    mov ebx, eax
    mov dword ptr [_flash], eax
    neg ebx
    mov dword ptr [_flash], ebx
lighting_at_0cec:
    ret
ps_module_end:
