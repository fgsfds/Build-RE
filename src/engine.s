# Build Engine & Tools Copyright (c) 1993-1997 Ken Silverman. See BUILDLIC.TXT.
# Reconstructed engine.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
drawrooms_:
    push esi
    push edi
    push ebp
    mov dword ptr [_globalposx], eax
    mov dword ptr [_globalposy], edx
    mov dword ptr [_globalposz], ebx
    and ch, 7
    mov eax, dword ptr [esp + 0x10]
    mov ebx, dword ptr [_xdimenscale]
    sub eax, 0x64
    mov word ptr [_globalang], cx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ydimen]
    sar edx, 1
    add eax, edx
    mov ebx, dword ptr [_xdimscale]
    mov dword ptr [_globalhoriz], eax
    neg eax
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_globalhoriz]
    mov dword ptr [_globaluclip], eax
    mov eax, dword ptr [_ydimen]
    mov ebx, dword ptr [_xdimscale]
    sub eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [_xdimenscale]
    mov dword ptr [_globaldclip], eax
    mov eax, dword ptr [_visibility]
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [_xyaspect]
    mov dword ptr [_globalvisibility], eax
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [_globalhisibility], eax
    mov eax, dword ptr [esp + 0x14]
    mov word ptr [_globalcursectnum], ax
    mov eax, dword ptr [_totalclock]
    mov dword ptr [_totalclocklock], eax
    movsx eax, word ptr [_globalang]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [_cosglobalang], eax
    mov ax, word ptr [_globalang]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [_stereofps]
    mov dword ptr [_singlobalang], eax
    test ebx, ebx
    {disp32} je engine_at_0196
    cmp dword ptr [_stereopage], 0
    jne engine_at_0143
    mov ebx, dword ptr [_stereowidth]
    imul ebx
    shrd eax, edx, 0x18
    mov edx, dword ptr [_globalposx]
    mov ebx, dword ptr [_stereowidth]
    add edx, eax
    mov eax, dword ptr [_cosglobalang]
    mov dword ptr [_globalposx], edx
    imul ebx
    shrd eax, edx, 0x18
    mov ebx, dword ptr [_globalposy]
    sub ebx, eax
    mov ecx, dword ptr [_ooption0]
    mov dword ptr [_globalposy], ebx
    cmp ecx, 6
    jne engine_at_0196
    mov eax, dword ptr [_screen]
    jmp engine_at_0191
engine_at_0143:
    mov ebx, dword ptr [_stereowidth]
    imul ebx
    shrd eax, edx, 0x18
    mov esi, dword ptr [_globalposx]
    mov ebx, dword ptr [_stereowidth]
    sub esi, eax
    mov eax, dword ptr [_cosglobalang]
    mov dword ptr [_globalposx], esi
    imul ebx
    shrd eax, edx, 0x18
    mov edi, dword ptr [_globalposy]
    add edi, eax
    mov ebp, dword ptr [_ooption0]
    mov dword ptr [_globalposy], edi
    cmp ebp, 6
    jne engine_at_0196
    mov eax, dword ptr [_screen]
    {noimm8s} add eax, 0x10000
engine_at_0191:
    mov dword ptr [_frameplace], eax
engine_at_0196:
    cmp dword ptr [_chainnumpages], 0
    jle engine_at_01aa
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0x3c4
    out dx, al
engine_at_01aa:
    movsx ecx, word ptr [_numsectors]
    {noimm8s} mov edi, OFFSET FLAT:_gotsector
    add ecx, 0x1f
    xor eax, eax
    sar ecx, 5
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov edi, OFFSET FLAT:_umost
    mov esi, dword ptr [_windowx1]
    mov ecx, dword ptr [_xdimen]
    add esi, esi
    add ecx, ecx
    {noimm8s} add esi, OFFSET FLAT:_startumost
    test cl, 1
    je engine_at_01e1
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_01e1:
    shr ecx, 2
    jae engine_at_01e8
    movsw word ptr es:[edi], word ptr [esi]
engine_at_01e8:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov ecx, dword ptr [_xdimen]
    mov dx, word ptr [_windowy1]
    dec ecx
    jmp engine_at_020d
engine_at_01fa:
    mov bx, word ptr [ecx*2 + _umost]
    dec ecx
    sub ebx, edx
    mov word ptr [ecx*2 + _umost + 2], bx
engine_at_020d:
    test ecx, ecx
    jge engine_at_01fa
    {noimm8s} mov edi, OFFSET FLAT:_dmost
    mov esi, dword ptr [_windowx1]
    mov ecx, dword ptr [_xdimen]
    add esi, esi
    add ecx, ecx
    {noimm8s} add esi, OFFSET FLAT:_startdmost
    test cl, 1
    je engine_at_0232
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_0232:
    shr ecx, 2
    jae engine_at_0239
    movsw word ptr es:[edi], word ptr [esi]
engine_at_0239:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov ecx, dword ptr [_xdimen]
    mov dx, word ptr [_windowy1]
    dec ecx
    jmp engine_at_025e
engine_at_024b:
    mov bx, word ptr [ecx*2 + _dmost]
    dec ecx
    sub ebx, edx
    mov word ptr [ecx*2 + _dmost + 2], bx
engine_at_025e:
    test ecx, ecx
    jge engine_at_024b
    {noimm8s} mov ebx, OFFSET FLAT:_globalcursectnum
    mov ax, word ptr [_xdimen]
    mov edx, dword ptr [_globalposy]
    xor ecx, ecx
    xor edi, edi
    mov word ptr [_numhits], ax
    mov word ptr [_numscans], cx
    mov word ptr [_numbunches], cx
    mov word ptr [_maskwallcnt], cx
    mov word ptr [_smostwallcnt], cx
    mov word ptr [_smostcnt], cx
    mov eax, dword ptr [_globalposx]
    mov dword ptr [_spritesortcnt], edi
    call updatesector_
    movsx eax, word ptr [_globalcursectnum]
    call scansector_
engine_at_02bc:
    mov cx, word ptr [_numbunches]
    test cx, cx
    {disp32} jle engine_at_1225a
    cmp word ptr [_numhits], 0
    {disp32} jle engine_at_1225a
    movsx ecx, cx
    {noimm8s} mov edi, OFFSET FLAT:_tempbuf
    add ecx, 3
    xor eax, eax
    sar ecx, 2
    xor ebx, ebx
    rep stosd dword ptr es:[edi], eax
    mov ah, 1
    {noimm8s} mov ecx, 1
    mov byte ptr [_tempbuf], ah
    jmp engine_at_031d
engine_at_02fd:
    mov edx, ebx
    mov eax, ecx
    call bunchfront_
    test eax, eax
    jl engine_at_031c
    mov dl, 1
    mov byte ptr [ecx + _tempbuf], dl
    jne engine_at_031c
    mov byte ptr [ebx + _tempbuf], dl
    mov ebx, ecx
engine_at_031c:
    inc ecx
engine_at_031d:
    movsx eax, word ptr [_numbunches]
    cmp ecx, eax
    jl engine_at_02fd
    xor ecx, ecx
    jmp engine_at_0357
engine_at_032c:
    cmp byte ptr [ecx + _tempbuf], 0
    jne engine_at_0356
    mov edx, ebx
    mov eax, ecx
    call bunchfront_
    test eax, eax
    jl engine_at_0356
    mov dl, 1
    mov byte ptr [ecx + _tempbuf], dl
    jne engine_at_0356
    mov byte ptr [ebx + _tempbuf], dl
    mov ebx, ecx
    xor ecx, ecx
engine_at_0356:
    inc ecx
engine_at_0357:
    movsx eax, word ptr [_numbunches]
    cmp ecx, eax
    jl engine_at_032c
    movsx eax, bx
    call drawalls_
    cmp byte ptr [_automapping], 0
    je engine_at_03b2
    movsx eax, word ptr [ebx*2 + _bunchfirst]
    jmp engine_at_03ae
engine_at_037d:
    mov cl, byte ptr [eax*2 + _thewall]
    and cl, 7
    mov ch, 1
    movsx edx, word ptr [eax*2 + _thewall]
    shl ch, cl
    sar edx, 3
    mov cl, ch
    mov ch, byte ptr [edx + _show2dwall]
    or ch, cl
    movsx eax, word ptr [eax*2 + _p2]
    mov byte ptr [edx + _show2dwall], ch
engine_at_03ae:
    test eax, eax
    jge engine_at_037d
engine_at_03b2:
    mov di, word ptr [_numbunches]
    dec edi
    movsx eax, di
    mov word ptr [_numbunches], di
    mov dx, word ptr [eax*2 + _bunchfirst]
    mov ax, word ptr [eax*2 + _bunchlast]
    mov word ptr [ebx*2 + _bunchfirst], dx
    mov word ptr [ebx*2 + _bunchlast], ax
    {disp32} jmp engine_at_02bc
scansector_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x34
    push eax
    test ax, ax
    {disp32} jl engine_at_0afe
    cmp byte ptr [_automapping], 0
    je engine_at_041c
    movsx eax, word ptr [esp]
    mov cl, byte ptr [esp]
    mov dl, 1
    and cl, 7
    sar eax, 3
    shl dl, cl
    or byte ptr [eax + _show2dsector], dl
engine_at_041c:
    mov eax, dword ptr [esp]
    {noimm8s} mov ebx, 1
    mov word ptr [_sectorborder], ax
    mov word ptr [_sectorbordercnt], bx
engine_at_0431:
    mov cx, word ptr [_sectorbordercnt]
    dec ecx
    movsx eax, cx
    mov ax, word ptr [eax*2 + _sectorborder]
    mov word ptr [esp], ax
    cwde
    mov ax, word ptr [eax*2 + _headspritesect]
    mov word ptr [_sectorbordercnt], cx
    {disp32} jmp engine_at_0522
engine_at_045d:
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} mov esi, OFFSET FLAT:_sprite
    add esi, eax
    movsx eax, word ptr [esi + 0xc]
    test ah, 0x80
    je engine_at_0480
    cmp byte ptr [_showinvisibility], 0
    {disp32} je engine_at_0515
engine_at_0480:
    cmp byte ptr [esi + 0x11], 0
    {disp32} jbe engine_at_0515
    cmp byte ptr [esi + 0x12], 0
    {disp32} jbe engine_at_0515
    {noimm8s} cmp dword ptr [_spritesortcnt], 0x400
    jge engine_at_0515
    mov ebx, dword ptr [_globalposx]
    mov eax, dword ptr [esi]
    sub eax, ebx
    mov ebx, eax
    mov ax, word ptr [esi + 0xc]
    xor ah, ah
    mov ecx, dword ptr [_globalposy]
    and al, 0x30
    mov edx, dword ptr [esi + 4]
    cwde
    sub edx, ecx
    test eax, eax
    jne engine_at_04d9
    mov eax, dword ptr [_cosglobalang]
    imul eax, ebx
    imul edx, dword ptr [_singlobalang]
    add eax, edx
    test eax, eax
    jle engine_at_0515
engine_at_04d9:
    imul edi, dword ptr [_spritesortcnt], 0x2b
    {noimm8s} mov ecx, 0x2b
    {noimm8s} add edi, OFFSET FLAT:_tsprite
    test cl, 1
    je engine_at_04f1
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_04f1:
    shr ecx, 2
    jae engine_at_04f8
    movsw word ptr es:[edi], word ptr [esi]
engine_at_04f8:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov edx, dword ptr [_spritesortcnt]
    imul eax, edx, 0x2b
    mov ebx, dword ptr [esp + 0x34]
    inc edx
    mov word ptr [eax + _tsprite + 31], bx
    mov dword ptr [_spritesortcnt], edx
engine_at_0515:
    movsx eax, word ptr [esp + 0x34]
    mov ax, word ptr [eax*2 + _nextspritesect]
engine_at_0522:
    mov dword ptr [esp + 0x34], eax
    mov esi, dword ptr [esp + 0x34]
    test si, si
    {disp32} jge engine_at_045d
    movsx edx, word ptr [esp]
    mov cl, byte ptr [esp]
    mov bl, 1
    mov eax, edx
    and cl, 7
    sar eax, 3
    shl bl, cl
    or byte ptr [eax + _gotsector], bl
    mov ax, word ptr [_numbunches]
    mov dword ptr [esp + 0x30], eax
    mov ax, word ptr [_numscans]
    mov dword ptr [esp + 0x28], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov dx, word ptr [eax + _sector]
    mov di, word ptr [eax + _sector + 2]
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x2c], edx
    mov dword ptr [esp + 0x24], eax
    add edx, edi
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 0x20], edx
    mov dword ptr [esp + 0x34], eax
    cwde
    {noimm8s} mov edx, OFFSET FLAT:_wall
    shl eax, 5
    add edx, eax
    mov dword ptr [esp + 0x1c], edx
    {disp32} jmp engine_at_0a0e
engine_at_05a8:
    mov esi, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x1c]
    mov ebp, dword ptr [esp + 0x1c]
    mov edx, dword ptr [_globalposx]
    mov ebx, dword ptr [_globalposy]
    mov ecx, dword ptr [_globalposx]
    movsx eax, word ptr [eax + 8]
    {disp8} mov ebp, dword ptr [ebp]
    shl eax, 5
    sub ebp, edx
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x18], ebp
    mov ebp, dword ptr [esp + 0x1c]
    mov si, word ptr [esi + 0xa]
    mov edx, dword ptr [eax]
    mov ebp, dword ptr [ebp + 4]
    sub edx, ecx
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp + 4], edx
    sub eax, ebx
    sub ebp, ebx
    mov dword ptr [esp + 0x14], eax
    test si, si
    {disp32} jl engine_at_069a
    mov eax, dword ptr [esp + 0x1c]
    mov ax, word ptr [eax + 0x14]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    {disp32} jne engine_at_069a
    movsx eax, si
    sar eax, 3
    xor edx, edx
    mov dl, byte ptr [eax + _gotsector]
    mov eax, esi
    xor ah, ah
    and al, 7
    movsx ecx, ax
    {noimm8s} mov eax, 1
    shl eax, cl
    test edx, eax
    jne engine_at_069a
    mov eax, dword ptr [esp + 0x18]
    imul eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 4]
    imul edx, ebp
    sub eax, edx
    lea edx, [eax + 0x40000]
    {noimm8s} cmp edx, 0x80000
    jae engine_at_069a
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 0x18]
    sub edx, ebx
    mov ebx, edx
    imul ebx, edx
    mov edx, dword ptr [esp + 0x14]
    sub edx, ebp
    imul edx, edx
    lea ecx, [ebx + edx]
    mov ebx, eax
    imul ebx
    shrd eax, edx, 5
    cmp eax, ecx
    jg engine_at_069a
    mov dx, word ptr [_sectorbordercnt]
    movsx eax, dx
    inc edx
    mov word ptr [eax*2 + _sectorborder], si
    mov word ptr [_sectorbordercnt], dx
engine_at_069a:
    mov eax, dword ptr [esp + 0x34]
    cmp ax, word ptr [esp + 0x2c]
    je engine_at_06b6
    cwde
    shl eax, 5
    mov ecx, dword ptr [esp + 0x34]
    cmp cx, word ptr [eax + _sintable + 4072]
    je engine_at_0702
engine_at_06b6:
    mov esi, dword ptr [esp + 0x18]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov eax, ebp
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov dword ptr [esp + 8], eax
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov ebp, eax
    jmp engine_at_070e
engine_at_0702:
    mov eax, dword ptr [esp + 0x10]
    mov ebp, dword ptr [esp + 0xc]
    mov dword ptr [esp + 8], eax
engine_at_070e:
    mov esi, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 0x14]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 0x14]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 4]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0xc], eax
    test ebp, ebp
    jg engine_at_076a
    test eax, eax
    {disp32} jle engine_at_09c2
engine_at_076a:
    mov ebx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 2
    mov esi, eax
    mov ebx, ebp
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    shrd eax, edx, 2
    cmp esi, eax
    {disp32} jg engine_at_09c2
    mov eax, ebp
    mov ecx, dword ptr [esp + 8]
    neg eax
    cmp eax, ecx
    {disp32} jg engine_at_0816
    cmp ebp, ecx
    {disp32} jl engine_at_09c2
    test ebp, ebp
    {disp32} je engine_at_09c2
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [_halfxdimen]
    mov ecx, ebp
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add edx, eax
    movsx eax, word ptr [_numscans]
    shl eax, 2
    mov edi, dword ptr [esp + 8]
    mov dword ptr [eax + _xb1], edx
    test edi, edi
    jl engine_at_07e5
    inc edx
    mov dword ptr [eax + _xb1], edx
engine_at_07e5:
    movsx eax, word ptr [_numscans]
    shl eax, 2
    mov ebx, dword ptr [_xdimen]
    cmp ebx, dword ptr [eax + _xb1]
    jg engine_at_0806
    lea edx, [ebx - 1]
    mov dword ptr [eax + _xb1], edx
engine_at_0806:
    movsx eax, word ptr [_numscans]
    mov dword ptr [eax*4 + _yb1], ebp
    jmp engine_at_0868
engine_at_0816:
    mov eax, dword ptr [esp + 0xc]
    mov esi, dword ptr [esp + 0x10]
    neg eax
    cmp eax, esi
    {disp32} jg engine_at_09c2
    movsx eax, word ptr [_numscans]
    xor edi, edi
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax*4 + _xb1], edi
    mov eax, ebp
    sub eax, edx
    add eax, ecx
    sub eax, esi
    {disp32} je engine_at_09c2
    lea ebx, [ecx + ebp]
    sub edx, ebp
    mov ecx, eax
    mov eax, edx
    imul ebx
    idiv ecx
    lea edx, [eax + ebp]
    movsx eax, word ptr [_numscans]
    mov dword ptr [eax*4 + _yb1], edx
engine_at_0868:
    movsx eax, word ptr [_numscans]
    shl eax, 2
    cmp dword ptr [eax + _yb1], 1
    {disp32} jle engine_at_09c2
    mov edx, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0xc]
    cmp edx, esi
    {disp32} jg engine_at_0905
    mov eax, esi
    neg eax
    cmp eax, edx
    {disp32} jg engine_at_09c2
    test esi, esi
    {disp32} je engine_at_09c2
    mov ebx, dword ptr [_halfxdimen]
    mov ecx, esi
    mov eax, edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add edx, eax
    movsx eax, word ptr [_numscans]
    shl eax, 2
    dec edx
    mov dword ptr [eax + _xb2], edx
    cmp dword ptr [esp + 0x10], 0
    jl engine_at_08d7
    inc dword ptr [eax + _xb2]
engine_at_08d7:
    movsx eax, word ptr [_numscans]
    shl eax, 2
    mov ecx, dword ptr [_xdimen]
    cmp ecx, dword ptr [eax + _xb2]
    jg engine_at_08f8
    lea edx, [ecx - 1]
    mov dword ptr [eax + _xb2], edx
engine_at_08f8:
    movsx eax, word ptr [_numscans]
    mov edx, dword ptr [esp + 0xc]
    jmp engine_at_0948
engine_at_0905:
    mov edi, dword ptr [esp + 8]
    cmp ebp, edi
    {disp32} jl engine_at_09c2
    mov edx, dword ptr [_xdimen]
    dec edx
    mov dword ptr [eax + _xb2], edx
    mov eax, dword ptr [esp + 0x10]
    sub eax, edi
    add eax, ebp
    sub eax, esi
    {disp32} je engine_at_09c2
    mov ebx, ebp
    mov edx, esi
    mov ecx, eax
    sub edx, ebp
    sub ebx, edi
    mov eax, edx
    imul ebx
    idiv ecx
    lea edx, [eax + ebp]
    movsx eax, word ptr [_numscans]
engine_at_0948:
    mov dword ptr [eax*4 + _yb2], edx
    movsx esi, word ptr [_numscans]
    mov eax, esi
    shl eax, 2
    cmp dword ptr [eax + _yb2], 1
    jle engine_at_09c2
    mov edx, dword ptr [eax + _xb1]
    cmp edx, dword ptr [eax + _xb2]
    jg engine_at_09c2
    mov edx, dword ptr [esp]
    mov word ptr [esi*2 + _thesector], dx
    mov edx, dword ptr [esp + 0x34]
    mov word ptr [esi*2 + _thewall], dx
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax + _rx1], edx
    mov edx, dword ptr [esp + 0x10]
    mov dword ptr [eax + _rx2], edx
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [eax + _ry1], ebp
    mov dword ptr [eax + _ry2], edx
    mov ax, word ptr [_numscans]
    inc eax
    mov word ptr [_numscans], ax
    mov word ptr [esi*2 + _p2], ax
engine_at_09c2:
    movsx eax, word ptr [esp + 0x34]
    shl eax, 5
    mov esi, dword ptr [esp + 0x34]
    cmp si, word ptr [eax + _wall + 8]
    jle engine_at_09fa
    mov eax, dword ptr [esp + 0x24]
    mov di, word ptr [_numscans]
    cmp ax, di
    jge engine_at_09fa
    mov edx, dword ptr [esp + 0x24]
    movsx eax, di
    mov dword ptr [esp + 0x24], edi
    mov word ptr [eax*2 + _bunchfirst + 4094], dx
engine_at_09fa:
    mov eax, dword ptr [esp + 0x34]
    mov ecx, dword ptr [esp + 0x1c]
    inc eax
    add ecx, 0x20
    mov dword ptr [esp + 0x34], eax
    mov dword ptr [esp + 0x1c], ecx
engine_at_0a0e:
    mov eax, dword ptr [esp + 0x34]
    cmp ax, word ptr [esp + 0x20]
    {disp32} jl engine_at_05a8
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} mov edi, 0xffffffff
    mov dword ptr [esp + 0x34], eax
    jmp engine_at_0a96
engine_at_0a2c:
    movsx ecx, ax
    movsx edx, word ptr [ecx*2 + _thewall]
    movsx ebx, word ptr [ecx*2 + _p2]
    shl edx, 5
    mov si, word ptr [ebx*2 + _thewall]
    cmp si, word ptr [edx + _wall + 8]
    jne engine_at_0a63
    mov eax, dword ptr [ecx*4 + _xb2]
    cmp eax, dword ptr [ebx*4 + _xb1]
    jl engine_at_0a92
engine_at_0a63:
    mov bx, word ptr [_numbunches]
    movsx eax, word ptr [esp + 0x34]
    movsx edx, bx
    mov cx, word ptr [eax*2 + _p2]
    inc ebx
    mov word ptr [edx*2 + _bunchfirst], cx
    mov word ptr [eax*2 + _p2], di
    mov word ptr [_numbunches], bx
engine_at_0a92:
    inc dword ptr [esp + 0x34]
engine_at_0a96:
    mov eax, dword ptr [esp + 0x34]
    cmp ax, word ptr [_numscans]
    jl engine_at_0a2c
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [esp + 0x34], eax
    jmp engine_at_0ae3
engine_at_0aad:
    movsx edx, ax
    mov dx, word ptr [edx*2 + _bunchfirst]
engine_at_0ab8:
    movsx eax, dx
    add eax, eax
    mov cx, word ptr [eax + _p2]
    test cx, cx
    jl engine_at_0acd
    mov edx, ecx
    jmp engine_at_0ab8
engine_at_0acd:
    mov esi, dword ptr [esp + 0x34]
    movsx eax, word ptr [esp + 0x34]
    inc esi
    mov word ptr [eax*2 + _bunchlast], dx
    mov dword ptr [esp + 0x34], esi
engine_at_0ae3:
    mov eax, dword ptr [esp + 0x34]
    cmp ax, word ptr [_numbunches]
    jl engine_at_0aad
    cmp word ptr [_sectorbordercnt], 0
    {disp32} jg engine_at_0431
engine_at_0afe:
    add esp, 0x38
    {disp32} jmp engine_at_6309
wallfront_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    movsx eax, word ptr [eax*2 + _thewall]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [eax]
    mov dword ptr [esp + 0x14], ecx
    mov ecx, dword ptr [eax + 4]
    movsx eax, word ptr [eax + 8]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x24], ecx
    mov ecx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp + 0x10], eax
    movsx eax, word ptr [edx*2 + _thewall]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov edx, dword ptr [eax]
    mov dword ptr [esp + 0x18], edx
    mov edx, dword ptr [eax + 4]
    movsx eax, word ptr [eax + 8]
    shl eax, 5
    mov ebx, dword ptr [esp + 0x24]
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov dword ptr [esp + 0xc], ecx
    mov dword ptr [esp + 0x20], edx
    mov edx, dword ptr [eax]
    mov edi, dword ptr [esp + 0x20]
    mov dword ptr [esp + 4], edx
    mov eax, dword ptr [eax + 4]
    mov edx, dword ptr [esp + 0x14]
    mov dword ptr [esp + 8], eax
    mov eax, ecx
    sub edi, ebx
    sub eax, edx
    mov ecx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x1c], eax
    mov dword ptr [esp], eax
    mov ebp, eax
    sub ecx, ebx
    mov eax, dword ptr [esp + 0x18]
    neg ebp
    mov ebx, ecx
    mov esi, ebp
    sub eax, edx
    mov dword ptr [esp], ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    mov edi, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0x24]
    mov esi, dword ptr [esp + 0x14]
    mov ebp, eax
    mov eax, dword ptr [esp + 4]
    sub edi, ebx
    mov ebx, ecx
    sub eax, esi
    mov esi, dword ptr [esp]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    mov edi, ebp
    mov edx, eax
    test edi, edi
    jne engine_at_0bfb
    mov ebp, eax
    test eax, eax
    jne engine_at_0bfb
engine_at_0bf1:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_0d12
engine_at_0bfb:
    test eax, eax
    jne engine_at_0c01
    mov eax, ebp
engine_at_0c01:
    xor eax, ebp
    test eax, eax
    jl engine_at_0c46
    mov ebx, dword ptr [esp + 0x24]
    mov esi, dword ptr [esp + 0x1c]
    mov edx, dword ptr [esp + 0x14]
    mov edi, dword ptr [_globalposy]
    mov eax, dword ptr [_globalposx]
    neg esi
    sub edi, ebx
    sub eax, edx
    mov ebx, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    xor eax, ebp
    test eax, eax
    setge al
engine_at_0c3c:
    {noimm8s} and eax, 0xff
    {disp32} jmp engine_at_0d12
engine_at_0c46:
    mov eax, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0x18]
    sub eax, ebp
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0x20]
    mov edi, dword ptr [esp + 0x24]
    sub ecx, eax
    sub edi, eax
    mov eax, dword ptr [esp + 0x1c]
    mov ebx, eax
    mov dword ptr [esp], eax
    neg ebx
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp], ebx
    mov esi, ebx
    sub eax, ebp
    mov ebx, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    mov edi, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x18]
    mov ebp, eax
    mov eax, dword ptr [esp + 0x20]
    mov esi, dword ptr [esp]
    sub edi, eax
    mov eax, dword ptr [esp + 0xc]
    mov ebx, ecx
    sub eax, edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    mov ebx, ebp
    mov edx, eax
    test ebx, ebx
    jne engine_at_0cc7
    mov ebp, eax
    test eax, eax
    {disp32} je engine_at_0bf1
engine_at_0cc7:
    test eax, eax
    jne engine_at_0ccd
    mov eax, ebp
engine_at_0ccd:
    xor eax, ebp
    test eax, eax
    jl engine_at_0d0d
    mov esi, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x18]
    mov edi, dword ptr [_globalposy]
    mov eax, dword ptr [_globalposx]
    mov ebx, ecx
    sub edi, esi
    mov esi, dword ptr [esp + 0x1c]
    sub eax, edx
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 2
    xor eax, ebp
    test eax, eax
    setl al
    {disp32} jmp engine_at_0c3c
engine_at_0d0d:
    {noimm8s} mov eax, 0xfffffffe
engine_at_0d12:
    add esp, 0x28
engine_at_0d15:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
spritewallfront_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov eax, edx
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ecx, dword ptr [eax]
    mov edx, dword ptr [eax + 4]
    movsx eax, word ptr [eax + 8]
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov esi, dword ptr [ebx + 4]
    mov edi, dword ptr [eax]
    sub esi, edx
    sub edi, ecx
    imul esi, edi
    mov eax, dword ptr [eax + 4]
    sub eax, edx
    mov edx, eax
    mov eax, dword ptr [ebx]
    sub eax, ecx
    imul eax, edx
    cmp esi, eax
    setge al
    {noimm8s} and eax, 0xff
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
bunchfront_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov eax, edx
    add eax, eax
    mov edx, ebx
    movsx ebx, word ptr [eax + _bunchlast]
    add edx, edx
    mov ebx, dword ptr [ebx*4 + _xb2]
    movsx edi, word ptr [edx + _bunchfirst]
    inc ebx
    mov ecx, dword ptr [edi*4 + _xb1]
    cmp ecx, ebx
    jl engine_at_0d9e
engine_at_0d94:
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
engine_at_0d9e:
    movsx esi, word ptr [eax + _bunchfirst]
    movsx eax, word ptr [edx + _bunchlast]
    mov eax, dword ptr [eax*4 + _xb2]
    mov ebx, dword ptr [esi*4 + _xb1]
    inc eax
    cmp ebx, eax
    jge engine_at_0d94
    cmp ecx, ebx
    jl engine_at_0dde
    mov eax, esi
    jmp engine_at_0dcf
engine_at_0dc7:
    movsx eax, word ptr [eax*2 + _p2]
engine_at_0dcf:
    cmp ecx, dword ptr [eax*4 + _xb2]
    jg engine_at_0dc7
    mov edx, eax
    mov eax, edi
    jmp engine_at_0df5
engine_at_0dde:
    mov eax, edi
    jmp engine_at_0dea
engine_at_0de2:
    movsx eax, word ptr [eax*2 + _p2]
engine_at_0dea:
    cmp ebx, dword ptr [eax*4 + _xb2]
    jg engine_at_0de2
    mov edx, esi
engine_at_0df5:
    call wallfront_
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
drawalls_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x5c
    push eax
    cwde
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov dword ptr [esp + 0x48], eax
    movsx eax, word ptr [eax*2 + _thesector]
    mov dword ptr [esp + 0x20], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov eax, dword ptr [edx + 0xc]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [edx + 0x10]
    mov dword ptr [esp + 0x18], eax
    mov al, byte ptr [edx + 0x1a]
    mov byte ptr [esp + 0x5c], al
    mov al, byte ptr [edx + 0x1b]
    mov byte ptr [esp + 0x50], al
    mov ah, 0xff
    mov dword ptr [esp + 0x2c], edx
    mov byte ptr [esp + 0x58], ah
    mov byte ptr [esp + 0x4c], ah
    {disp32} jmp engine_at_11d3
engine_at_0e64:
    movsx eax, word ptr [edx*2 + _thewall]
    mov ebp, eax
    shl ebp, 5
    {noimm8s} add ebp, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ebp + 0xa]
    mov dword ptr [esp + 4], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 2
    mov ebx, dword ptr [esp + 0x20]
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    xor ecx, ecx
    add edx, eax
    {noimm8s} mov eax, OFFSET FLAT:_uplc
    mov dword ptr [esp + 0x34], edx
    mov edx, dword ptr [esp + 0x48]
    call wallmost_
    mov bh, byte ptr [esp + 0x58]
    {noimm8s} mov ecx, 1
    mov edx, dword ptr [esp + 0x48]
    and bh, al
    {noimm8s} mov eax, OFFSET FLAT:_dplc
    mov byte ptr [esp + 0x58], bh
    mov ebx, dword ptr [esp + 0x20]
    call wallmost_
    mov cl, byte ptr [esp + 0x4c]
    and cl, al
    mov edi, dword ptr [esp + 4]
    mov byte ptr [esp + 0x4c], cl
    test edi, edi
    jl engine_at_0f46
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x14]
    cmp edx, dword ptr [eax + 0xc]
    jl engine_at_0f46
    mov eax, dword ptr [esp + 0x34]
    mov ebx, dword ptr [esp + 0x18]
    cmp ebx, dword ptr [eax + 0x10]
    jg engine_at_0f46
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    jne engine_at_0f46
    mov al, byte ptr [esp + 0x5c]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_0f46
    mov al, byte ptr [esp + 0x50]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_0f46
    mov eax, dword ptr [esp + 0x34]
    mov al, byte ptr [eax + 0x1a]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_0f46
    mov eax, dword ptr [esp + 0x34]
    mov al, byte ptr [eax + 0x1b]
    and al, 2
    {noimm8s} and eax, 0xff
    {disp32} je engine_at_1113
engine_at_0f46:
    mov esi, dword ptr [esp + 0x48]
    mov ecx, dword ptr [_halfxdimen]
    mov eax, dword ptr [esi*4 + _xb1]
    sub eax, ecx
    xor edx, edx
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esi*4 + _ry1]
    mov dl, byte ptr [ebp + 0x16]
    neg eax
    imul eax, edx
    mov ebx, dword ptr [_xdimen]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esi*4 + _rx1]
    imul ebx
    shrd eax, edx, 2
    mov ecx, eax
    mov ebx, dword ptr [esi*4 + _ry1]
    mov eax, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 1
    sub ecx, eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x16]
    imul ecx, eax
    mov edi, dword ptr [esi*4 + _ry1]
    mov eax, dword ptr [esi*4 + _ry2]
    sub eax, edi
    sar eax, 1
    mov edx, dword ptr [esi*4 + _rx2]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esi*4 + _rx1]
    mov ebx, dword ptr [_xdimen]
    sub eax, edx
    mov dword ptr [esp + 0x3c], ecx
    imul ebx
    shrd eax, edx, 3
    mov ebx, dword ptr [esp + 0x28]
    mov ecx, eax
    mov eax, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 1
    mov edi, dword ptr [esi*4 + _xb2]
    add ecx, eax
    mov eax, dword ptr [esi*4 + _xb1]
    inc edi
    mov dword ptr [esp + 8], eax
    mov esi, eax
    jmp engine_at_1037
engine_at_1001:
    test ecx, ecx
    je engine_at_1020
    mov eax, dword ptr [esp + 0x3c]
    mov ebx, ecx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov dword ptr [esi*4 + _lwall], eax
engine_at_1020:
    mov eax, dword ptr [esp + 0x24]
    mov ebx, dword ptr [esp + 0x3c]
    add esi, 2
    add ebx, eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x3c], ebx
    add ecx, eax
engine_at_1037:
    cmp esi, edi
    jle engine_at_1001
    mov eax, dword ptr [esp + 8]
    mov esi, dword ptr [esp + 8]
    mov eax, dword ptr [eax*4 + _lwall]
    inc esi
    mov dword ptr [esp + 0xc], eax
    jmp engine_at_1076
engine_at_1051:
    mov edx, dword ptr [esi*4 + _lwall + 4]
    mov dword ptr [esp + 0x40], edx
    mov edx, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x40]
    add edx, ebx
    add esi, 2
    sar edx, 1
    mov dword ptr [esp + 0xc], ebx
    mov dword ptr [esi*4 + _ydimen], edx
engine_at_1076:
    cmp esi, edi
    jl engine_at_1051
    mov eax, dword ptr [esp + 0x48]
    mov eax, dword ptr [eax*4 + _xb1]
    shl eax, 2
    cmp dword ptr [eax + _lwall], 0
    jge engine_at_1099
    xor ebx, ebx
    mov dword ptr [eax + _lwall], ebx
engine_at_1099:
    mov ch, byte ptr [ebp + 0x16]
    test ch, ch
    jbe engine_at_10ce
    xor eax, eax
    mov al, ch
    shl eax, 9
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x48]
    mov eax, dword ptr [eax*4 + _xb2]
    shl eax, 2
    mov ecx, dword ptr [esp + 0xc]
    cmp ecx, dword ptr [eax + _lwall]
    jg engine_at_10ce
    lea edx, [ecx - 1]
    mov dword ptr [eax + _lwall], edx
engine_at_10ce:
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 8
    cwde
    test eax, eax
    jle engine_at_1113
    xor eax, eax
    mov al, byte ptr [ebp + 0x16]
    shl eax, 9
    mov esi, dword ptr [esp + 0x48]
    lea edi, [eax - 1]
    mov esi, dword ptr [esi*4 + _xb1]
    mov eax, dword ptr [esp + 0x48]
    jmp engine_at_110a
engine_at_10f7:
    mov edx, edi
    mov ebp, dword ptr [esi*4 + _lwall]
    inc esi
    sub edx, ebp
    mov dword ptr [esi*4 + _xdimenscale], edx
engine_at_110a:
    cmp esi, dword ptr [eax*4 + _xb2]
    jle engine_at_10f7
engine_at_1113:
    movsx eax, word ptr [esp]
    mov edx, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    cmp eax, edx
    jne engine_at_1145
    mov eax, dword ptr [_xdimenscale]
    mov ebx, dword ptr [edx*4 + _yb1]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov edi, eax
    jmp engine_at_1149
engine_at_1145:
    mov edi, dword ptr [esp + 0x1c]
engine_at_1149:
    mov ecx, dword ptr [esp + 0x48]
    mov eax, dword ptr [_xdimenscale]
    mov ebx, dword ptr [ecx*4 + _yb2]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov edx, eax
    mov ebp, dword ptr [ecx*4 + _xb2]
    mov ebx, dword ptr [ecx*4 + _xb1]
    mov dword ptr [esp + 0x1c], eax
    sub ebp, ebx
    sub edx, edi
    lea ebx, [ebp + 1]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ebx, dword ptr [ecx*4 + _xb1]
    mov esi, eax
    shl ebx, 2
    mov edx, edi
    {noimm8s} add ebx, OFFSET FLAT:_swall
    mov ecx, ebp
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_11c1
engine_at_11aa:
    mov dword ptr [eax], edx
    add edx, esi
    mov dword ptr [eax + 4], edx
    add edx, esi
    add eax, 8
    dec ecx
    jne engine_at_11aa
    {noimm8s} test ebx, 1
    je engine_at_11c3
engine_at_11c1:
    mov dword ptr [eax], edx
engine_at_11c3:
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _p2]
    mov dword ptr [esp + 0x48], eax
engine_at_11d3:
    mov edx, dword ptr [esp + 0x48]
    test edx, edx
    {disp32} jge engine_at_0e64
    mov al, byte ptr [esp + 0x58]
    and al, 3
    {noimm8s} and eax, 0xff
    cmp eax, 3
    {disp32} je engine_at_189a
    mov al, byte ptr [esp + 0x5c]
    and al, 3
    {noimm8s} and eax, 0xff
    cmp eax, 2
    jne engine_at_1236
    movsx ebx, word ptr [esp + 0x20]
    movsx eax, word ptr [esp]
    xor ecx, ecx
    movsx edx, word ptr [eax*2 + _bunchlast]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov edx, dword ptr [edx*4 + _xb2]
    mov eax, dword ptr [eax*4 + _xb1]
    call grouscan_
    {disp32} jmp engine_at_189a
engine_at_1236:
    mov al, byte ptr [esp + 0x5c]
    and al, 1
    {noimm8s} and eax, 0xff
    jne engine_at_1274
    movsx eax, word ptr [esp]
    movsx ebx, word ptr [esp + 0x20]
    movsx edx, word ptr [eax*2 + _bunchlast]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov edx, dword ptr [edx*4 + _xb2]
    mov eax, dword ptr [eax*4 + _xb1]
    call ceilscan_
    {disp32} jmp engine_at_189a
engine_at_1274:
    mov eax, dword ptr [_globalhoriz]
    mov ebx, dword ptr [_parallaxyscale]
    mov dword ptr [esp + 0x10], eax
    {noimm8s} cmp ebx, 0x10000
    je engine_at_12af
    mov eax, dword ptr [_ydimen]
    mov edx, dword ptr [esp + 0x10]
    sar eax, 1
    sub edx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ydimen]
    sar edx, 1
    add eax, edx
    mov dword ptr [_globalhoriz], eax
engine_at_12af:
    mov edx, dword ptr [esp + 0x2c]
    xor eax, eax
    mov al, byte ptr [edx + 0x1c]
    xor ecx, ecx
    mov dword ptr [_globalpal], eax
    mov dword ptr [_globalorientation], ecx
    mov ax, word ptr [edx + 4]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_12e0
    xor edx, edx
    mov word ptr [_globalpicnum], dx
engine_at_12e0:
    mov eax, dword ptr [esp + 0x2c]
    movsx eax, byte ptr [eax + 0x14]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov dh, byte ptr [eax + 0x1e]
    test dh, dh
    je engine_at_131a
    mov al, dh
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_131a:
    mov edx, dword ptr [esp + 0x2c]
    xor eax, eax
    mov al, byte ptr [edx + 0x16]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [edx + 0x18]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_1354
    movsx edx, word ptr [esp + 0x20]
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_1354:
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, dx
    {noimm8s} mov edx, 1
    movsx eax, word ptr [eax*2 + _tilesizy]
    shl edx, cl
    cmp edx, eax
    je engine_at_138a
    inc word ptr [_globalshiftval]
engine_at_138a:
    {noimm8s} mov eax, 0x20
    movsx edx, word ptr [_globalpicnum]
    mov si, word ptr [_globalshiftval]
    movsx ebx, word ptr [edx*2 + _tilesizy]
    sub eax, esi
    mov esi, dword ptr [_parallaxyoffs]
    mov word ptr [_globalshiftval], ax
    sar ebx, 1
    movsx ecx, ax
    mov eax, dword ptr [_globalypanning]
    add ebx, esi
    shl eax, 0x18
    shl ebx, cl
    movsx ecx, word ptr [_globalshiftval]
    add ebx, eax
    {noimm8s} mov eax, 8
    sub ecx, 0x13
    shl eax, cl
    mov dword ptr [_globalyscale], eax
    mov al, byte ptr [edx + _picsiz]
    and al, 0xf
    xor edx, edx
    mov dl, al
    {noimm8s} mov eax, 0xb
    sub eax, edx
    mov edx, eax
    movsx eax, word ptr [_pskybits]
    {noimm8s} mov esi, 0xffffffff
    sub edx, eax
    movsx eax, word ptr [esp]
    mov dword ptr [_globalzd], ebx
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov dword ptr [esp + 0xc], edx
    {disp32} jmp engine_at_1756
engine_at_141a:
    movsx eax, word ptr [ecx*2 + _thewall]
    mov ecx, eax
    shl ecx, 5
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ecx + _wall + 10]
    mov dword ptr [esp + 4], eax
    cmp eax, -1
    je engine_at_1466
    mov edi, eax
    shl eax, 3
    add eax, edi
    mov al, byte ptr [edi + eax*4 + _sector + 26]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_1466
    mov ax, word ptr [ecx + _wall + 20]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    {disp32} jle engine_at_1632
engine_at_1466:
    cmp esi, -1
    jne engine_at_1476
    mov esi, dword ptr [esp + 0x48]
    mov esi, dword ptr [esi*4 + _xb1]
engine_at_1476:
    mov edi, dword ptr [esp + 0x48]
    mov al, byte ptr [_parallaxtype]
    shl edi, 2
    cmp al, 1
    jb engine_at_1499
    {disp32} jbe engine_at_1520
    cmp al, 2
    {disp32} je engine_at_158f
    {disp32} jmp engine_at_174a
engine_at_1499:
    test al, al
    {disp32} jne engine_at_174a
    mov ebx, dword ptr [_halfxdimen]
    mov edi, dword ptr [edi + _xb1]
    jmp engine_at_150e
engine_at_14af:
    mov ecx, dword ptr [_xdimen]
    mov ax, word ptr [edi*2 + _umost]
    mov edx, edi
    mov word ptr [edi*2 + _uwall], ax
    mov ax, word ptr [edi*2 + _uplc]
    sub edx, ebx
    mov word ptr [edi*2 + _dwall], ax
    mov eax, dword ptr [_xdimenscale]
    shl edx, 9
    mov dword ptr [edi*4 + _swplc], eax
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    movsx edx, word ptr [_globalang]
    add eax, edx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and eax, 0x7ff
    sar eax, cl
    inc edi
    shl eax, 6
    mov dword ptr [edi*4 + _dplc + 3196], eax
engine_at_150e:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    jle engine_at_14af
    {disp32} jmp engine_at_174a
engine_at_1520:
    mov edi, dword ptr [edi + _xb1]
    jmp engine_at_157d
engine_at_1528:
    mov edx, dword ptr [_xdimenscale]
    movsx ecx, word ptr [_globalang]
    mov ax, word ptr [edi*2 + _umost]
    mov dword ptr [edi*4 + _swplc], edx
    movsx edx, word ptr [edi*2 + _radarang2]
    inc edi
    add edx, ecx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and edx, 0x7ff
    mov word ptr [edi*2 + _smost + 102398], ax
    sar edx, cl
    mov ax, word ptr [edi*2 + _bakumost + 3198]
    shl edx, 6
    mov word ptr [edi*2 + _swplc + 6398], ax
    mov dword ptr [edi*4 + _dplc + 3196], edx
engine_at_157d:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    jle engine_at_1528
    {disp32} jmp engine_at_174a
engine_at_158f:
    mov edi, dword ptr [edi + _xb1]
    {disp32} jmp engine_at_161c
engine_at_159a:
    mov ax, word ptr [edi*2 + _umost]
    mov word ptr [edi*2 + _uwall], ax
    mov ax, word ptr [edi*2 + _uplc]
    mov word ptr [edi*2 + _dwall], ax
    movsx eax, word ptr [edi*2 + _radarang2]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov dx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [_xdimenscale]
    movsx ebx, dx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xe
    shl eax, 0xe
    idiv ebx
    lea edx, [eax + 1]
    movsx ecx, word ptr [_globalang]
    mov dword ptr [edi*4 + _swplc], edx
    movsx edx, word ptr [edi*2 + _radarang2]
    add edx, ecx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and edx, 0x7ff
    sar edx, cl
    inc edi
    shl edx, 6
    mov dword ptr [edi*4 + _dplc + 3196], edx
engine_at_161c:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    {disp32} jle engine_at_159a
    {disp32} jmp engine_at_174a
engine_at_1632:
    test esi, esi
    {disp32} jl engine_at_174a
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x40], eax
    mov al, byte ptr [eax + _picsiz]
    and al, 0xf
    {noimm8s} and eax, 0xff
    add eax, 6
    mov dword ptr [esp + 0x38], eax
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [edx + _lplc]
    mov edi, dword ptr [esp + 0x48]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    mov ax, word ptr [eax*2 + _pskyoff]
    mov edi, dword ptr [edi*4 + _xb1]
    add ebx, eax
    mov eax, dword ptr [edx + _lplc]
    xor eax, dword ptr [edi*4 + _dplc + 3196]
    sar eax, cl
    mov word ptr [_globalpicnum], bx
    test eax, eax
    jne engine_at_16b6
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    lea edx, [edi - 1]
    mov eax, esi
    {disp32} jmp engine_at_1736
engine_at_16b6:
    mov edi, esi
engine_at_16b8:
    mov eax, dword ptr [esp + 0x48]
    lea edx, [esi - 1]
    cmp esi, dword ptr [eax*4 + _xb1]
    jge engine_at_171c
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [esi*4 + _lplc]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _pskyoff]
    add ebx, eax
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x44], ebx
    cmp eax, ebx
    je engine_at_1719
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} push OFFSET FLAT:_swplc
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    mov eax, edi
    call wallscan_
    mov eax, dword ptr [esp + 0x44]
    mov edi, esi
    mov word ptr [_globalpicnum], ax
engine_at_1719:
    inc esi
    jmp engine_at_16b8
engine_at_171c:
    cmp edi, esi
    jge engine_at_173b
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} push OFFSET FLAT:_swplc
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    mov eax, edi
engine_at_1736:
    call wallscan_
engine_at_173b:
    mov eax, dword ptr [esp + 0x40]
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [_globalpicnum], ax
engine_at_174a:
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _p2]
engine_at_1756:
    mov dword ptr [esp + 0x48], eax
    mov edx, esi
    mov ecx, dword ptr [esp + 0x48]
    shl edx, 2
    test ecx, ecx
    {disp32} jge engine_at_141a
    test esi, esi
    {disp32} jl engine_at_1891
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x40], eax
    mov al, byte ptr [eax + _picsiz]
    and al, 0xf
    {noimm8s} and eax, 0xff
    add eax, 6
    mov dword ptr [esp + 0x38], eax
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [edx + _lplc]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    mov ax, word ptr [eax*2 + _pskyoff]
    add ebx, eax
    movsx eax, word ptr [esp]
    movsx edi, word ptr [eax*2 + _bunchlast]
    shl edi, 2
    mov word ptr [_globalpicnum], bx
    mov ebx, dword ptr [edi + _xb2]
    mov eax, dword ptr [edx + _lplc]
    xor eax, dword ptr [ebx*4 + _lplc]
    sar eax, cl
    test eax, eax
    jne engine_at_17f8
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    mov edx, ebx
    {noimm8s} push OFFSET FLAT:_swplc
    mov eax, esi
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {disp32} jmp engine_at_1882
engine_at_17f8:
    mov edi, esi
engine_at_17fa:
    movsx eax, word ptr [esp]
    movsx eax, word ptr [eax*2 + _bunchlast]
    cmp esi, dword ptr [eax*4 + _xb2]
    jg engine_at_1866
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [esi*4 + _lplc]
    sar eax, cl
    mov edx, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _pskyoff]
    add edx, eax
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x44], edx
    cmp eax, edx
    je engine_at_1863
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    lea edx, [esi - 1]
    mov eax, edi
    call wallscan_
    mov eax, dword ptr [esp + 0x44]
    mov edi, esi
    mov word ptr [_globalpicnum], ax
engine_at_1863:
    inc esi
    jmp engine_at_17fa
engine_at_1866:
    cmp edi, esi
    jg engine_at_1887
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    mov edx, esi
    mov eax, edi
engine_at_1882:
    call wallscan_
engine_at_1887:
    mov eax, dword ptr [esp + 0x40]
    mov word ptr [_globalpicnum], ax
engine_at_1891:
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_globalhoriz], eax
engine_at_189a:
    mov al, byte ptr [esp + 0x4c]
    and al, 0xc
    {noimm8s} and eax, 0xff
    cmp eax, 0xc
    {disp32} je engine_at_1f60
    mov al, byte ptr [esp + 0x50]
    and al, 3
    {noimm8s} and eax, 0xff
    cmp eax, 2
    jne engine_at_18f4
    movsx ebx, word ptr [esp + 0x20]
    movsx eax, word ptr [esp]
    {noimm8s} mov ecx, 1
    movsx edx, word ptr [eax*2 + _bunchlast]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov edx, dword ptr [edx*4 + _xb2]
    mov eax, dword ptr [eax*4 + _xb1]
    call grouscan_
    {disp32} jmp engine_at_1f60
engine_at_18f4:
    mov al, byte ptr [esp + 0x50]
    and al, 1
    {noimm8s} and eax, 0xff
    jne engine_at_1932
    movsx eax, word ptr [esp]
    movsx ebx, word ptr [esp + 0x20]
    movsx edx, word ptr [eax*2 + _bunchlast]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov edx, dword ptr [edx*4 + _xb2]
    mov eax, dword ptr [eax*4 + _xb1]
    call florscan_
    {disp32} jmp engine_at_1f60
engine_at_1932:
    mov eax, dword ptr [_globalhoriz]
    mov esi, dword ptr [_parallaxyscale]
    mov dword ptr [esp + 0x10], eax
    {noimm8s} cmp esi, 0x10000
    je engine_at_196f
    mov eax, dword ptr [_ydimen]
    mov edx, dword ptr [esp + 0x10]
    sar eax, 1
    sub edx, eax
    mov ebx, esi
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ydimen]
    sar edx, 1
    add eax, edx
    mov dword ptr [_globalhoriz], eax
engine_at_196f:
    mov edx, dword ptr [esp + 0x2c]
    xor eax, eax
    mov al, byte ptr [edx + 0x1d]
    xor edi, edi
    mov dword ptr [_globalpal], eax
    mov dword ptr [_globalorientation], edi
    mov ax, word ptr [edx + 6]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_19a0
    xor edi, edi
    mov word ptr [_globalpicnum], di
engine_at_19a0:
    mov eax, dword ptr [esp + 0x2c]
    movsx eax, byte ptr [eax + 0x15]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov dl, byte ptr [eax + 0x1e]
    test dl, dl
    je engine_at_19da
    mov al, dl
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_19da:
    mov edx, dword ptr [esp + 0x2c]
    xor eax, eax
    mov al, byte ptr [edx + 0x17]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [edx + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_1a14
    movsx edx, word ptr [esp + 0x20]
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_1a14:
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, word ptr [_globalshiftval]
    movsx edx, word ptr [eax*2 + _tilesizy]
    {noimm8s} mov eax, 1
    shl eax, cl
    cmp eax, edx
    je engine_at_1a4e
    inc word ptr [_globalshiftval]
engine_at_1a4e:
    {noimm8s} mov eax, 0x20
    mov cx, word ptr [_globalshiftval]
    movsx edx, word ptr [_globalpicnum]
    sub eax, ecx
    mov ebp, dword ptr [_parallaxyoffs]
    mov word ptr [_globalshiftval], ax
    movsx eax, word ptr [edx*2 + _tilesizy]
    mov ebx, dword ptr [_globalypanning]
    sar eax, 1
    movsx ecx, word ptr [_globalshiftval]
    add eax, ebp
    shl ebx, 0x18
    shl eax, cl
    add eax, ebx
    movsx ecx, word ptr [_globalshiftval]
    mov dword ptr [_globalzd], eax
    sub ecx, 0x13
    {noimm8s} mov eax, 8
    shl eax, cl
    mov dword ptr [_globalyscale], eax
    mov al, byte ptr [edx + _picsiz]
    and al, 0xf
    xor edx, edx
    mov dl, al
    {noimm8s} mov eax, 0xb
    sub eax, edx
    mov edx, eax
    movsx eax, word ptr [_pskybits]
    sub edx, eax
    movsx eax, word ptr [esp]
    {noimm8s} mov esi, 0xffffffff
    movsx eax, word ptr [eax*2 + _bunchfirst]
    mov dword ptr [esp + 0xc], edx
    {disp32} jmp engine_at_1e1c
engine_at_1ae2:
    movsx eax, word ptr [eax*2 + _thewall]
    mov ecx, eax
    shl ecx, 5
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ecx + _wall + 10]
    mov dword ptr [esp + 4], eax
    cmp eax, -1
    je engine_at_1b2e
    mov edi, eax
    shl eax, 3
    add eax, edi
    mov al, byte ptr [edi + eax*4 + _sector + 27]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_1b2e
    mov ax, word ptr [ecx + _wall + 20]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    {disp32} jle engine_at_1cf8
engine_at_1b2e:
    cmp esi, -1
    jne engine_at_1b3e
    mov esi, dword ptr [esp + 0x48]
    mov esi, dword ptr [esi*4 + _xb1]
engine_at_1b3e:
    mov edi, dword ptr [esp + 0x48]
    mov al, byte ptr [_parallaxtype]
    shl edi, 2
    cmp al, 1
    jb engine_at_1b61
    {disp32} jbe engine_at_1be6
    cmp al, 2
    {disp32} je engine_at_1c55
    {disp32} jmp engine_at_1e10
engine_at_1b61:
    test al, al
    {disp32} jne engine_at_1e10
    mov ebx, dword ptr [_xdimen]
    mov edi, dword ptr [edi + _xb1]
    jmp engine_at_1bd4
engine_at_1b77:
    mov ax, word ptr [edi*2 + _dplc]
    mov word ptr [edi*2 + _uwall], ax
    mov ax, word ptr [edi*2 + _dmost]
    mov word ptr [edi*2 + _dwall], ax
    mov eax, dword ptr [_xdimenscale]
    mov edx, edi
    mov dword ptr [edi*4 + _swplc], eax
    sub edx, dword ptr [_halfxdimen]
    shl edx, 9
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    movsx edx, word ptr [_globalang]
    add eax, edx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and eax, 0x7ff
    sar eax, cl
    inc edi
    shl eax, 6
    mov dword ptr [edi*4 + _dplc + 3196], eax
engine_at_1bd4:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    jle engine_at_1b77
    {disp32} jmp engine_at_1e10
engine_at_1be6:
    mov edi, dword ptr [edi + _xb1]
    jmp engine_at_1c43
engine_at_1bee:
    mov edx, dword ptr [_xdimenscale]
    movsx ecx, word ptr [_globalang]
    mov ax, word ptr [edi*2 + _dplc]
    mov dword ptr [edi*4 + _swplc], edx
    movsx edx, word ptr [edi*2 + _radarang2]
    inc edi
    add edx, ecx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and edx, 0x7ff
    mov word ptr [edi*2 + _smost + 102398], ax
    sar edx, cl
    mov ax, word ptr [edi*2 + _smoststart + 4094]
    shl edx, 6
    mov word ptr [edi*2 + _swplc + 6398], ax
    mov dword ptr [edi*4 + _dplc + 3196], edx
engine_at_1c43:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    jle engine_at_1bee
    {disp32} jmp engine_at_1e10
engine_at_1c55:
    mov edi, dword ptr [edi + _xb1]
    {disp32} jmp engine_at_1ce2
engine_at_1c60:
    mov ax, word ptr [edi*2 + _dplc]
    mov word ptr [edi*2 + _uwall], ax
    mov ax, word ptr [edi*2 + _dmost]
    mov word ptr [edi*2 + _dwall], ax
    movsx eax, word ptr [edi*2 + _radarang2]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov dx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [_xdimenscale]
    movsx ebx, dx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xe
    shl eax, 0xe
    idiv ebx
    lea edx, [eax + 1]
    movsx ecx, word ptr [edi*2 + _radarang2]
    mov dword ptr [edi*4 + _swplc], edx
    movsx edx, word ptr [_globalang]
    add edx, ecx
    mov cl, byte ptr [esp + 0xc]
    {noimm8s} and edx, 0x7ff
    sar edx, cl
    inc edi
    shl edx, 6
    mov dword ptr [edi*4 + _dplc + 3196], edx
engine_at_1ce2:
    mov eax, dword ptr [esp + 0x48]
    cmp edi, dword ptr [eax*4 + _xb2]
    {disp32} jle engine_at_1c60
    {disp32} jmp engine_at_1e10
engine_at_1cf8:
    test esi, esi
    {disp32} jl engine_at_1e10
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x40], eax
    mov al, byte ptr [eax + _picsiz]
    and al, 0xf
    {noimm8s} and eax, 0xff
    add eax, 6
    mov dword ptr [esp + 0x38], eax
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [edx + _lplc]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    mov ax, word ptr [eax*2 + _pskyoff]
    add ebx, eax
    mov eax, dword ptr [esp + 0x48]
    mov edi, dword ptr [eax*4 + _xb1]
    mov eax, dword ptr [edx + _lplc]
    xor eax, dword ptr [edi*4 + _dplc + 3196]
    sar eax, cl
    mov word ptr [_globalpicnum], bx
    test eax, eax
    jne engine_at_1d7c
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    lea edx, [edi - 1]
    mov eax, esi
    {disp32} jmp engine_at_1dfc
engine_at_1d7c:
    mov edi, esi
engine_at_1d7e:
    mov eax, dword ptr [esp + 0x48]
    lea edx, [esi - 1]
    cmp esi, dword ptr [eax*4 + _xb1]
    jge engine_at_1de2
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [esi*4 + _lplc]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _pskyoff]
    add ebx, eax
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x44], ebx
    cmp eax, ebx
    je engine_at_1ddf
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} push OFFSET FLAT:_swplc
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    mov eax, edi
    call wallscan_
    mov eax, dword ptr [esp + 0x44]
    mov edi, esi
    mov word ptr [_globalpicnum], ax
engine_at_1ddf:
    inc esi
    jmp engine_at_1d7e
engine_at_1de2:
    cmp edi, esi
    jge engine_at_1e01
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} push OFFSET FLAT:_swplc
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    mov eax, edi
engine_at_1dfc:
    call wallscan_
engine_at_1e01:
    mov eax, dword ptr [esp + 0x40]
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [_globalpicnum], ax
engine_at_1e10:
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _p2]
engine_at_1e1c:
    mov dword ptr [esp + 0x48], eax
    mov edx, esi
    mov eax, dword ptr [esp + 0x48]
    shl edx, 2
    test eax, eax
    {disp32} jge engine_at_1ae2
    test esi, esi
    {disp32} jl engine_at_1f57
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x40], eax
    mov al, byte ptr [eax + _picsiz]
    and al, 0xf
    {noimm8s} and eax, 0xff
    add eax, 6
    mov dword ptr [esp + 0x38], eax
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [edx + _lplc]
    sar eax, cl
    mov ebx, dword ptr [esp + 0x40]
    mov ax, word ptr [eax*2 + _pskyoff]
    add ebx, eax
    movsx eax, word ptr [esp]
    movsx edi, word ptr [eax*2 + _bunchlast]
    shl edi, 2
    mov word ptr [_globalpicnum], bx
    mov ebx, dword ptr [edi + _xb2]
    mov eax, dword ptr [edx + _lplc]
    xor eax, dword ptr [ebx*4 + _lplc]
    sar eax, cl
    test eax, eax
    jne engine_at_1ebe
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    mov edx, ebx
    {noimm8s} push OFFSET FLAT:_swplc
    mov eax, esi
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {disp32} jmp engine_at_1f48
engine_at_1ebe:
    mov edi, esi
engine_at_1ec0:
    movsx eax, word ptr [esp]
    movsx eax, word ptr [eax*2 + _bunchlast]
    cmp esi, dword ptr [eax*4 + _xb2]
    jg engine_at_1f2c
    mov cl, byte ptr [esp + 0x38]
    mov eax, dword ptr [esi*4 + _lplc]
    sar eax, cl
    mov edx, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _pskyoff]
    add edx, eax
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [esp + 0x44], edx
    cmp eax, edx
    je engine_at_1f29
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    lea edx, [esi - 1]
    mov eax, edi
    call wallscan_
    mov eax, dword ptr [esp + 0x44]
    mov edi, esi
    mov word ptr [_globalpicnum], ax
engine_at_1f29:
    inc esi
    jmp engine_at_1ec0
engine_at_1f2c:
    cmp edi, esi
    jg engine_at_1f4d
    {noimm8s} push OFFSET FLAT:_lplc
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swplc
    mov edx, esi
    mov eax, edi
engine_at_1f48:
    call wallscan_
engine_at_1f4d:
    mov eax, dword ptr [esp + 0x40]
    mov word ptr [_globalpicnum], ax
engine_at_1f57:
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_globalhoriz], eax
engine_at_1f60:
    movsx eax, word ptr [esp]
    movsx eax, word ptr [eax*2 + _bunchfirst]
    {disp32} jmp engine_at_2ffc
engine_at_1f71:
    movsx eax, word ptr [ecx*2 + _thewall]
    mov ebp, eax
    shl ebp, 5
    {noimm8s} add ebp, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ebp + 0xa]
    mov dword ptr [esp + 4], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    movsx eax, word ptr [_searchit]
    mov dword ptr [esp + 0x34], edx
    cmp eax, 2
    {disp32} jne engine_at_2079
    mov eax, ecx
    shl eax, 2
    mov edx, dword ptr [_searchx]
    cmp edx, dword ptr [eax + _xb1]
    {disp32} jl engine_at_2079
    cmp edx, dword ptr [eax + _xb2]
    {disp32} jg engine_at_2079
    lea eax, [edx + edx]
    mov ebx, dword ptr [_searchy]
    movsx edx, word ptr [eax + _uplc]
    cmp edx, ebx
    jl engine_at_2011
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov ebx, 1
    mov word ptr [_searchsector], ax
    mov word ptr [_searchstat], bx
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_searchit], bx
    jmp engine_at_2073
engine_at_2011:
    movsx eax, word ptr [eax + _dplc]
    cmp eax, ebx
    jg engine_at_2049
    mov eax, dword ptr [esp + 0x20]
    mov word ptr [_searchsector], ax
    mov eax, dword ptr [esp + 0x30]
    {noimm8s} mov edx, 1
    mov word ptr [_searchwall], ax
    {noimm8s} mov eax, 2
    mov word ptr [_searchit], dx
    mov word ptr [_searchstat], ax
    jmp engine_at_2079
engine_at_2049:
    cmp dword ptr [esp + 4], 0
    jge engine_at_2079
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov edi, 1
    xor esi, esi
    mov word ptr [_searchsector], ax
    mov word ptr [_searchstat], si
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_searchit], di
engine_at_2073:
    mov word ptr [_searchwall], ax
engine_at_2079:
    cmp dword ptr [esp + 4], 0
    {disp32} jge engine_at_226d
    movsx eax, word ptr [ebp + 0x14]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 0xe]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_20a8
    xor esi, esi
    mov word ptr [_globalpicnum], si
engine_at_20a8:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_20e4
    movsx edx, word ptr [esp + 0x30]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_20e4:
    movsx eax, byte ptr [ebp + 0x12]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov bh, byte ptr [eax + 0x1e]
    test bh, bh
    je engine_at_211a
    mov al, bh
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_211a:
    xor eax, eax
    mov al, byte ptr [ebp + 0x13]
    mov dword ptr [_globalpal], eax
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, dx
    {noimm8s} mov edx, 1
    movsx eax, word ptr [eax*2 + _tilesizy]
    shl edx, cl
    cmp edx, eax
    je engine_at_215a
    inc word ptr [_globalshiftval]
engine_at_215a:
    {noimm8s} mov eax, 0x20
    mov dx, word ptr [_globalshiftval]
    sub eax, edx
    mov word ptr [_globalshiftval], ax
    movsx ecx, word ptr [_globalshiftval]
    xor eax, eax
    sub ecx, 0x13
    mov al, byte ptr [ebp + 0x17]
    shl eax, cl
    mov cl, byte ptr [_globalorientation]
    mov dword ptr [_globalyscale], eax
    test cl, 4
    jne engine_at_21a8
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    mov ebx, dword ptr [edx + 0xc]
    mov ecx, dword ptr [_globalyscale]
    sub eax, ebx
    imul eax, ecx
    jmp engine_at_21bf
engine_at_21a8:
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    mov edi, dword ptr [edx + 0x10]
    mov edx, dword ptr [_globalyscale]
    sub eax, edi
    imul eax, edx
engine_at_21bf:
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [_globalypanning]
    mov esi, dword ptr [_globalzd]
    shl eax, 0x18
    {noimm8s} push OFFSET FLAT:_lwall
    add esi, eax
    {noimm8s} mov ecx, OFFSET FLAT:_dplc
    mov dword ptr [_globalzd], esi
    mov esi, dword ptr [esp + 0x4c]
    {noimm8s} mov ebx, OFFSET FLAT:_uplc
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [esi*4 + _xb2]
    mov eax, dword ptr [esi*4 + _xb1]
    call wallscan_
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_2248
engine_at_2218:
    lea ecx, [esi + esi]
    mov dx, word ptr [ecx + _umost]
    cmp dx, word ptr [ecx + _dmost]
    jg engine_at_2247
    {noimm8s} mov edx, 1
    xor ebx, ebx
    mov word ptr [ecx + _umost], dx
    mov word ptr [ecx + _dmost], bx
    sub word ptr [_numhits], dx
engine_at_2247:
    inc esi
engine_at_2248:
    cmp esi, eax
    jle engine_at_2218
    mov ax, word ptr [_smostwallcnt]
    mov ebx, dword ptr [esp + 0x48]
    movsx edx, ax
    inc eax
    mov word ptr [edx*2 + _smostwall], bx
    mov word ptr [_smostwallcnt], ax
    {disp32} jmp engine_at_2f76
engine_at_226d:
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [eax + 0xc]
    mov ebx, dword ptr [edx + 0x10]
    cmp eax, ebx
    sete al
    mov byte ptr [esp + 0x54], al
    test al, al
    je engine_at_22a6
    mov dx, word ptr [_smostwallcnt]
    mov ebx, dword ptr [esp + 0x48]
    movsx eax, dx
    inc edx
    mov word ptr [eax*2 + _smostwall], bx
    mov word ptr [_smostwallcnt], dx
engine_at_22a6:
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x10
    cwde
    test eax, eax
    jle engine_at_22d1
    mov dx, word ptr [_maskwallcnt]
    mov ebx, dword ptr [esp + 0x48]
    movsx eax, dx
    inc edx
    mov word ptr [eax*2 + _maskwall], bx
    mov word ptr [_maskwallcnt], dx
engine_at_22d1:
    mov al, byte ptr [esp + 0x5c]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_22f2
    mov eax, dword ptr [esp + 0x34]
    mov al, byte ptr [eax + 0x1a]
    and al, 1
    {noimm8s} and eax, 0xff
    {disp32} jne engine_at_2772
engine_at_22f2:
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [eax + 0xc]
    cmp eax, dword ptr [edx + 0xc]
    {disp32} jg engine_at_241b
    mov eax, dword ptr [esp + 0x34]
    xor edx, edx
    mov dl, byte ptr [eax + 0x1a]
    xor eax, eax
    mov al, byte ptr [esp + 0x5c]
    or eax, edx
    test al, 2
    {disp32} jne engine_at_241b
    mov esi, dword ptr [esp + 0x48]
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_236d
engine_at_2333:
    lea edi, [esi + esi]
    mov dx, word ptr [edi + _umost]
    mov cx, word ptr [edi + _dmost]
    cmp dx, cx
    jg engine_at_236c
    mov dx, word ptr [edi + _uplc]
    cmp dx, word ptr [edi + _umost]
    jle engine_at_236c
    mov word ptr [edi + _umost], dx
    cmp dx, cx
    jle engine_at_236c
    dec word ptr [_numhits]
engine_at_236c:
    inc esi
engine_at_236d:
    cmp esi, eax
    jle engine_at_2333
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [eax + 0xc]
    cmp eax, dword ptr [edx + 0xc]
    {disp32} jge engine_at_2772
    cmp byte ptr [esp + 0x54], 0
    {disp32} jne engine_at_2772
    mov eax, dword ptr [esp + 0x48]
    shl eax, 2
    mov edx, dword ptr [eax + _xb2]
    sub edx, dword ptr [eax + _xb1]
    inc edx
    movsx ebx, word ptr [_smostcnt]
    mov dword ptr [esp + 8], edx
    add edx, ebx
    {noimm8s} cmp edx, 0xc800
    {disp32} jge engine_at_2772
    mov esi, dword ptr [esp + 0x48]
    {noimm8s} mov edi, OFFSET FLAT:_smost
    movsx edx, word ptr [_smostwallcnt]
    mov cx, word ptr [_smostcnt]
    add ebx, ebx
    {noimm8s} add esi, 0x4000
    mov word ptr [edx*2 + _smoststart], cx
    mov cx, word ptr [_smostwallcnt]
    add edi, ebx
    movsx edx, cx
    inc ecx
    mov word ptr [edx*2 + _smostwall], si
    mov edx, dword ptr [esp + 8]
    mov esi, dword ptr [eax + _xb1]
    mov word ptr [_smostwallcnt], cx
    add esi, esi
    add edx, edx
    {noimm8s} add esi, OFFSET FLAT:_umost
    mov ecx, edx
    {disp32} jmp engine_at_2758
engine_at_241b:
    mov eax, dword ptr [esp + 0x2c]
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [eax + 0x10]
    cmp eax, dword ptr [edx + 0xc]
    jge engine_at_243f
    {noimm8s} mov ecx, 1
    mov ebx, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x48]
    {noimm8s} mov eax, OFFSET FLAT:_dwall
    jmp engine_at_244e
engine_at_243f:
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0x48]
    {noimm8s} mov eax, OFFSET FLAT:_dwall
    xor ecx, ecx
engine_at_244e:
    call wallmost_
    movsx eax, word ptr [_searchit]
    cmp eax, 2
    jne engine_at_24b7
    mov eax, dword ptr [esp + 0x48]
    shl eax, 2
    mov edx, dword ptr [_searchx]
    cmp edx, dword ptr [eax + _xb1]
    jl engine_at_24b7
    cmp edx, dword ptr [eax + _xb2]
    jg engine_at_24b7
    mov ecx, dword ptr [_searchy]
    movsx eax, word ptr [edx*2 + _dwall]
    cmp eax, ecx
    jl engine_at_24b7
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov edi, 1
    xor esi, esi
    mov word ptr [_searchsector], ax
    mov word ptr [_searchstat], si
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_searchit], di
    mov word ptr [_searchwall], ax
engine_at_24b7:
    movsx eax, word ptr [ebp + 0x14]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 0xe]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_24da
    xor eax, eax
    mov word ptr [_globalpicnum], ax
engine_at_24da:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, word ptr [_globalshiftval]
    movsx edx, word ptr [eax*2 + _tilesizy]
    {noimm8s} mov eax, 1
    shl eax, cl
    cmp eax, edx
    je engine_at_2528
    inc word ptr [_globalshiftval]
engine_at_2528:
    {noimm8s} mov eax, 0x20
    mov bx, word ptr [_globalshiftval]
    sub eax, ebx
    mov word ptr [_globalshiftval], ax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_2564
    movsx edx, word ptr [esp + 0x30]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_2564:
    movsx eax, byte ptr [ebp + 0x12]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov cl, byte ptr [eax + 0x1e]
    test cl, cl
    je engine_at_259a
    mov al, cl
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_259a:
    xor eax, eax
    mov al, byte ptr [ebp + 0x13]
    movsx ecx, word ptr [_globalshiftval]
    mov dword ptr [_globalpal], eax
    xor eax, eax
    sub ecx, 0x13
    mov al, byte ptr [ebp + 0x17]
    shl eax, cl
    mov ch, byte ptr [_globalorientation]
    mov dword ptr [_globalyscale], eax
    test ch, 4
    jne engine_at_25de
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [_globalposz]
    mov ebx, dword ptr [edx + 0xc]
    mov ecx, dword ptr [_globalyscale]
    sub eax, ebx
    imul eax, ecx
    jmp engine_at_25f5
engine_at_25de:
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    mov esi, dword ptr [edx + 0xc]
    mov edi, dword ptr [_globalyscale]
    sub eax, esi
    imul eax, edi
engine_at_25f5:
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [_globalypanning]
    mov esi, dword ptr [_globalzd]
    shl eax, 0x18
    {noimm8s} push OFFSET FLAT:_lwall
    add esi, eax
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    mov dword ptr [_globalzd], esi
    mov esi, dword ptr [esp + 0x4c]
    {noimm8s} mov ebx, OFFSET FLAT:_uplc
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [esi*4 + _xb2]
    mov eax, dword ptr [esi*4 + _xb1]
    call wallscan_
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_26ae
engine_at_264e:
    lea edi, [esi + esi]
    mov dx, word ptr [edi + _umost]
    cmp dx, word ptr [edi + _dmost]
    jg engine_at_26ad
    mov dx, word ptr [edi + _uplc]
    mov bx, word ptr [edi + _dwall]
    cmp dx, bx
    jg engine_at_2676
    mov edx, ebx
engine_at_2676:
    movsx edx, dx
    mov dword ptr [esp + 8], edx
    lea ecx, [esi + esi]
    mov edi, dword ptr [esp + 8]
    movsx edx, word ptr [ecx + _umost]
    cmp edx, edi
    jge engine_at_26ad
    mov edx, dword ptr [esp + 8]
    mov di, word ptr [ecx + _dmost]
    mov word ptr [ecx + _umost], dx
    cmp dx, di
    jle engine_at_26ad
    dec word ptr [_numhits]
engine_at_26ad:
    inc esi
engine_at_26ae:
    cmp esi, eax
    jle engine_at_264e
    mov ebx, dword ptr [esp + 0x34]
    mov edx, dword ptr [_globalposz]
    cmp edx, dword ptr [ebx + 0xc]
    jge engine_at_26c8
    cmp byte ptr [esp + 0x54], 0
    je engine_at_26e2
engine_at_26c8:
    mov ebx, dword ptr [esp + 0x34]
    xor edx, edx
    mov dl, byte ptr [ebx + 0x1a]
    xor ebx, ebx
    mov bl, byte ptr [esp + 0x5c]
    or edx, ebx
    test dl, 2
    {disp32} je engine_at_2772
engine_at_26e2:
    mov edx, dword ptr [esp + 0x48]
    shl edx, 2
    sub eax, dword ptr [edx + _xb1]
    inc eax
    movsx esi, word ptr [_smostcnt]
    mov dword ptr [esp + 8], eax
    add eax, esi
    {noimm8s} cmp eax, 0xc800
    jge engine_at_2772
    mov ecx, dword ptr [esp + 0x48]
    {noimm8s} mov edi, OFFSET FLAT:_smost
    movsx eax, word ptr [_smostwallcnt]
    mov bx, word ptr [_smostcnt]
    add esi, esi
    add ch, 0x40
    add edi, esi
    mov word ptr [eax*2 + _smoststart], bx
    mov bx, word ptr [_smostwallcnt]
    mov esi, dword ptr [edx + _xb1]
    movsx eax, bx
    add esi, esi
    inc ebx
    mov word ptr [eax*2 + _smostwall], cx
    mov ecx, dword ptr [esp + 8]
    {noimm8s} add esi, OFFSET FLAT:_umost
    add ecx, ecx
    mov word ptr [_smostwallcnt], bx
engine_at_2758:
    test cl, 1
    je engine_at_275e
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_275e:
    shr ecx, 2
    jae engine_at_2765
    movsw word ptr es:[edi], word ptr [esi]
engine_at_2765:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [esp + 8]
    add word ptr [_smostcnt], ax
engine_at_2772:
    mov al, byte ptr [esp + 0x50]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_2793
    mov eax, dword ptr [esp + 0x34]
    mov al, byte ptr [eax + 0x1b]
    and al, 1
    {noimm8s} and eax, 0xff
    {disp32} jne engine_at_2d15
engine_at_2793:
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [eax + 0x10]
    cmp eax, dword ptr [edx + 0x10]
    {disp32} jl engine_at_28b8
    mov eax, dword ptr [esp + 0x34]
    xor edx, edx
    mov dl, byte ptr [eax + 0x1b]
    xor eax, eax
    mov al, byte ptr [esp + 0x50]
    or eax, edx
    test al, 2
    {disp32} jne engine_at_28b8
    mov esi, dword ptr [esp + 0x48]
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_2815
engine_at_27d4:
    lea edi, [esi + esi]
    mov dx, word ptr [edi + _umost]
    mov cx, word ptr [edi + _dmost]
    cmp dx, cx
    jg engine_at_2814
    mov dx, word ptr [edi + _dplc]
    cmp dx, cx
    jge engine_at_2814
    mov word ptr [edi + _dmost], dx
    mov dx, word ptr [edi + _umost]
    cmp dx, word ptr [edi + _dmost]
    jle engine_at_2814
    dec word ptr [_numhits]
engine_at_2814:
    inc esi
engine_at_2815:
    cmp esi, eax
    jle engine_at_27d4
    mov edx, dword ptr [esp + 0x34]
    mov ebx, dword ptr [esp + 0x2c]
    mov edx, dword ptr [edx + 0x10]
    cmp edx, dword ptr [ebx + 0x10]
    {disp32} jle engine_at_2d15
    cmp byte ptr [esp + 0x54], 0
    {disp32} jne engine_at_2d15
    mov edx, dword ptr [esp + 0x48]
    shl edx, 2
    sub eax, dword ptr [edx + _xb1]
    inc eax
    movsx ebx, word ptr [_smostcnt]
    mov dword ptr [esp + 8], eax
    add eax, ebx
    {noimm8s} cmp eax, 0xc800
    {disp32} jge engine_at_2d15
    mov esi, dword ptr [esp + 0x48]
    {noimm8s} mov edi, OFFSET FLAT:_smost
    movsx eax, word ptr [_smostwallcnt]
    mov cx, word ptr [_smostcnt]
    add ebx, ebx
    {noimm8s} add esi, 0x8000
    mov word ptr [eax*2 + _smoststart], cx
    mov ax, word ptr [_smostwallcnt]
    add edi, ebx
    movsx ecx, ax
    inc eax
    mov word ptr [ecx*2 + _smostwall], si
    mov esi, dword ptr [edx + _xb1]
    mov ecx, dword ptr [esp + 8]
    add esi, esi
    add ecx, ecx
    {noimm8s} add esi, OFFSET FLAT:_dmost
    mov word ptr [_smostwallcnt], ax
    {disp32} jmp engine_at_2cfb
engine_at_28b8:
    mov eax, dword ptr [esp + 0x2c]
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [eax + 0xc]
    cmp eax, dword ptr [edx + 0x10]
    jle engine_at_28d9
    mov ebx, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x48]
    {noimm8s} mov eax, OFFSET FLAT:_uwall
    xor ecx, ecx
    jmp engine_at_28eb
engine_at_28d9:
    {noimm8s} mov ecx, 1
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0x48]
    {noimm8s} mov eax, OFFSET FLAT:_uwall
engine_at_28eb:
    call wallmost_
    movsx eax, word ptr [_searchit]
    cmp eax, 2
    {disp32} jne engine_at_296e
    mov eax, dword ptr [esp + 0x48]
    shl eax, 2
    mov edx, dword ptr [_searchx]
    cmp edx, dword ptr [eax + _xb1]
    jl engine_at_296e
    cmp edx, dword ptr [eax + _xb2]
    jg engine_at_296e
    mov esi, dword ptr [_searchy]
    movsx eax, word ptr [edx*2 + _uwall]
    cmp eax, esi
    jg engine_at_296e
    mov eax, dword ptr [esp + 0x20]
    mov word ptr [_searchsector], ax
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_searchwall], ax
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jle engine_at_295a
    mov ax, word ptr [ebp + 0xc]
    mov word ptr [_searchwall], ax
engine_at_295a:
    xor eax, eax
    {noimm8s} mov edx, 1
    mov word ptr [_searchstat], ax
    mov word ptr [_searchit], dx
engine_at_296e:
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    {disp32} jle engine_at_2a52
    movsx eax, word ptr [ebp + 0xc]
    mov ebp, eax
    shl ebp, 5
    {noimm8s} add ebp, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ebp + 0x14]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 0xe]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_29b6
    xor esi, esi
    mov word ptr [_globalpicnum], si
engine_at_29b6:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_29f2
    movsx edx, word ptr [esp + 0x30]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_29f2:
    movsx eax, byte ptr [ebp + 0x12]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov ch, byte ptr [eax + 0x1e]
    test ch, ch
    je engine_at_2a28
    mov al, ch
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_2a28:
    xor eax, eax
    mov al, byte ptr [ebp + 0x13]
    mov dword ptr [_globalpal], eax
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _thewall]
    mov ebp, eax
    shl ebp, 5
    mov dword ptr [esp + 0x30], eax
    {noimm8s} add ebp, OFFSET FLAT:_wall
    {disp32} jmp engine_at_2af2
engine_at_2a52:
    movsx eax, word ptr [ebp + 0x14]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 0xe]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_2a76
    xor ebx, ebx
    mov word ptr [_globalpicnum], bx
engine_at_2a76:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_2ab2
    movsx edx, word ptr [esp + 0x30]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_2ab2:
    movsx eax, byte ptr [ebp + 0x12]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov bh, byte ptr [eax + 0x1e]
    test bh, bh
    je engine_at_2ae8
    mov al, bh
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_2ae8:
    xor eax, eax
    mov al, byte ptr [ebp + 0x13]
    mov dword ptr [_globalpal], eax
engine_at_2af2:
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, word ptr [_globalshiftval]
    movsx edx, word ptr [eax*2 + _tilesizy]
    {noimm8s} mov eax, 1
    shl eax, cl
    cmp eax, edx
    je engine_at_2b2c
    inc word ptr [_globalshiftval]
engine_at_2b2c:
    {noimm8s} mov eax, 0x20
    mov dx, word ptr [_globalshiftval]
    sub eax, edx
    mov word ptr [_globalshiftval], ax
    movsx ecx, word ptr [_globalshiftval]
    xor eax, eax
    sub ecx, 0x13
    mov al, byte ptr [ebp + 0x17]
    shl eax, cl
    mov dword ptr [_globalyscale], eax
    test byte ptr [_globalorientation], 4
    jne engine_at_2b78
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [_globalposz]
    mov ebx, dword ptr [edx + 0x10]
    mov ecx, dword ptr [_globalyscale]
    sub eax, ebx
    imul eax, ecx
    jmp engine_at_2b8f
engine_at_2b78:
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    mov edi, dword ptr [edx + 0xc]
    mov edx, dword ptr [_globalyscale]
    sub eax, edi
    imul eax, edx
engine_at_2b8f:
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [_globalypanning]
    mov esi, dword ptr [_globalzd]
    shl eax, 0x18
    {noimm8s} push OFFSET FLAT:_lwall
    add esi, eax
    {noimm8s} mov ecx, OFFSET FLAT:_dplc
    mov dword ptr [_globalzd], esi
    mov esi, dword ptr [esp + 0x4c]
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [esi*4 + _xb2]
    mov eax, dword ptr [esi*4 + _xb1]
    call wallscan_
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_2c4c
engine_at_2be8:
    lea ecx, [esi + esi]
    mov dx, word ptr [ecx + _umost]
    cmp dx, word ptr [ecx + _dmost]
    jg engine_at_2c4b
    mov dx, word ptr [ecx + _dplc]
    mov bx, word ptr [ecx + _uwall]
    cmp dx, bx
    jl engine_at_2c10
    mov edx, ebx
engine_at_2c10:
    movsx edx, dx
    mov dword ptr [esp + 8], edx
    lea ecx, [esi + esi]
    mov edi, dword ptr [esp + 8]
    movsx edx, word ptr [ecx + _dmost]
    cmp edx, edi
    jle engine_at_2c4b
    mov edx, dword ptr [esp + 8]
    mov word ptr [ecx + _dmost], dx
    mov dx, word ptr [ecx + _umost]
    cmp dx, word ptr [ecx + _dmost]
    jle engine_at_2c4b
    dec word ptr [_numhits]
engine_at_2c4b:
    inc esi
engine_at_2c4c:
    cmp esi, eax
    jle engine_at_2be8
    mov ebx, dword ptr [esp + 0x34]
    mov edx, dword ptr [_globalposz]
    cmp edx, dword ptr [ebx + 0x10]
    jle engine_at_2c66
    cmp byte ptr [esp + 0x54], 0
    je engine_at_2c80
engine_at_2c66:
    mov ebx, dword ptr [esp + 0x34]
    xor edx, edx
    mov dl, byte ptr [ebx + 0x1b]
    xor ebx, ebx
    mov bl, byte ptr [esp + 0x50]
    or edx, ebx
    test dl, 2
    {disp32} je engine_at_2d15
engine_at_2c80:
    mov edx, dword ptr [esp + 0x48]
    shl edx, 2
    sub eax, dword ptr [edx + _xb1]
    inc eax
    mov dword ptr [esp + 8], eax
    mov ebx, dword ptr [esp + 8]
    movsx eax, word ptr [_smostcnt]
    add ebx, eax
    {noimm8s} cmp ebx, 0xc800
    jge engine_at_2d15
    {noimm8s} mov edi, OFFSET FLAT:_smost
    movsx ebx, word ptr [_smostwallcnt]
    mov cx, word ptr [_smostcnt]
    add eax, eax
    mov si, word ptr [_smostwallcnt]
    add edi, eax
    mov word ptr [ebx*2 + _smoststart], cx
    mov ecx, dword ptr [esp + 0x48]
    movsx ebx, si
    inc esi
    sub ch, 0x80
    mov word ptr [_smostwallcnt], si
    mov word ptr [ebx*2 + _smostwall], cx
    mov esi, dword ptr [edx + _xb1]
    mov ecx, dword ptr [esp + 8]
    add esi, esi
    add ecx, ecx
    {noimm8s} add esi, OFFSET FLAT:_dmost
engine_at_2cfb:
    test cl, 1
    je engine_at_2d01
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_2d01:
    shr ecx, 2
    jae engine_at_2d08
    movsw word ptr es:[edi], word ptr [esi]
engine_at_2d08:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [esp + 8]
    add word ptr [_smostcnt], ax
engine_at_2d15:
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    {disp32} jle engine_at_2f76
    movsx eax, word ptr [ebp + 0x14]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 0x10]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_2d49
    xor eax, eax
    mov word ptr [_globalpicnum], ax
engine_at_2d49:
    xor eax, eax
    mov al, byte ptr [ebp + 0x18]
    mov dword ptr [_globalxpanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x19]
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_2d85
    movsx edx, word ptr [esp + 0x30]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_2d85:
    movsx eax, byte ptr [ebp + 0x12]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x2c]
    mov bh, byte ptr [eax + 0x1e]
    test bh, bh
    je engine_at_2dbb
    mov al, bh
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_2dbb:
    xor eax, eax
    mov al, byte ptr [ebp + 0x13]
    mov dword ptr [_globalpal], eax
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, dx
    {noimm8s} mov edx, 1
    movsx eax, word ptr [eax*2 + _tilesizy]
    shl edx, cl
    cmp edx, eax
    je engine_at_2dfb
    inc word ptr [_globalshiftval]
engine_at_2dfb:
    {noimm8s} mov eax, 0x20
    mov cx, word ptr [_globalshiftval]
    sub eax, ecx
    mov word ptr [_globalshiftval], ax
    movsx ecx, word ptr [_globalshiftval]
    xor eax, eax
    sub ecx, 0x13
    mov al, byte ptr [ebp + 0x17]
    shl eax, cl
    mov cl, byte ptr [_globalorientation]
    mov dword ptr [_globalyscale], eax
    test cl, 4
    jne engine_at_2e49
    mov edx, dword ptr [esp + 0x34]
    mov eax, dword ptr [_globalposz]
    mov ebx, dword ptr [edx + 0xc]
    mov ecx, dword ptr [_globalyscale]
    sub eax, ebx
    imul eax, ecx
    jmp engine_at_2e60
engine_at_2e49:
    mov edx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    mov edi, dword ptr [edx + 0xc]
    mov edx, dword ptr [_globalyscale]
    sub eax, edi
    imul eax, edx
engine_at_2e60:
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [_globalypanning]
    mov esi, dword ptr [_globalzd]
    shl eax, 0x18
    {noimm8s} push OFFSET FLAT:_lwall
    add esi, eax
    {noimm8s} mov ecx, OFFSET FLAT:_dplc
    mov dword ptr [_globalzd], esi
    mov esi, dword ptr [esp + 0x4c]
    {noimm8s} mov ebx, OFFSET FLAT:_uplc
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [esi*4 + _xb2]
    mov eax, dword ptr [esi*4 + _xb1]
    {noimm8s} mov edi, 1
    call wallscan_
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_2ef2
engine_at_2ebe:
    lea ecx, [esi + esi]
    mov dx, word ptr [ecx + _umost]
    cmp dx, word ptr [ecx + _dmost]
    jg engine_at_2ef1
    mov bx, word ptr [_numhits]
    xor edx, edx
    mov word ptr [ecx + _umost], di
    sub ebx, edi
    mov word ptr [ecx + _dmost], dx
    mov word ptr [_numhits], bx
engine_at_2ef1:
    inc esi
engine_at_2ef2:
    cmp esi, eax
    jle engine_at_2ebe
    mov dx, word ptr [_smostwallcnt]
    mov ebx, dword ptr [esp + 0x48]
    movsx eax, dx
    inc edx
    mov word ptr [eax*2 + _smostwall], bx
    movsx eax, word ptr [_searchit]
    mov word ptr [_smostwallcnt], dx
    cmp eax, 2
    jne engine_at_2f76
    mov eax, dword ptr [esp + 0x48]
    shl eax, 2
    mov edx, dword ptr [_searchx]
    cmp edx, dword ptr [eax + _xb1]
    jl engine_at_2f76
    cmp edx, dword ptr [eax + _xb2]
    jg engine_at_2f76
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    je engine_at_2f76
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov esi, 4
    {noimm8s} mov edi, 1
    mov word ptr [_searchsector], ax
    mov word ptr [_searchstat], si
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_searchit], di
    mov word ptr [_searchwall], ax
engine_at_2f76:
    cmp word ptr [_numhits], 0
    {disp32} jl engine_at_300c
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [esp + 4]
    xor edx, edx
    sar eax, 3
    and ecx, 7
    mov dl, byte ptr [eax + _gotsector]
    {noimm8s} mov eax, 1
    shl eax, cl
    test edx, eax
    jne engine_at_2ff0
    cmp dword ptr [esp + 4], 0
    jl engine_at_2ff0
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x20
    cwde
    test eax, eax
    jne engine_at_2ff0
    mov esi, dword ptr [esp + 0x48]
    mov eax, dword ptr [esi*4 + _xb2]
    mov esi, dword ptr [esi*4 + _xb1]
    jmp engine_at_2fec
engine_at_2fcd:
    mov dx, word ptr [esi*2 + _umost]
    cmp dx, word ptr [esi*2 + _dmost]
    jge engine_at_2feb
    movsx eax, word ptr [esp + 4]
    call scansector_
    jmp engine_at_2ff0
engine_at_2feb:
    inc esi
engine_at_2fec:
    cmp esi, eax
    jle engine_at_2fcd
engine_at_2ff0:
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax*2 + _p2]
engine_at_2ffc:
    mov dword ptr [esp + 0x48], eax
    mov ecx, dword ptr [esp + 0x48]
    test ecx, ecx
    {disp32} jge engine_at_1f71
engine_at_300c:
    add esp, 0x60
    {disp32} jmp engine_at_6309
ceilscan_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    push edx
    mov ecx, ebx
    movsx ebx, bx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov ebp, OFFSET FLAT:_sector
    add eax, ebx
    add ebp, eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x1c]
    shl eax, 2
    mov ebx, dword ptr [_globalpalwritten]
    mov edx, dword ptr [eax + _palookup]
    cmp edx, ebx
    je engine_at_305a
    mov eax, edx
    mov dword ptr [_globalpalwritten], edx
    call setpalookupaddress_
engine_at_305a:
    mov esi, dword ptr [_globalposz]
    mov eax, dword ptr [ebp + 0xc]
    sub eax, esi
    mov dword ptr [_globalzd], eax
    test eax, eax
    {disp32} jg engine_at_363e
    mov ax, word ptr [ebp + 4]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_308d
    xor edx, edx
    mov word ptr [_globalpicnum], dx
engine_at_308d:
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_30ad
    movsx edx, cx
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_30ad:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    lea ebx, [eax + eax]
    cmp word ptr [ebx + _tilesizx], 0
    {disp32} jle engine_at_363e
    cmp word ptr [ebx + _tilesizy], 0
    {disp32} jle engine_at_363e
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_30fb
    call loadtile_
engine_at_30fb:
    movsx eax, word ptr [_globalpicnum]
    mov eax, dword ptr [eax*4 + _waloff]
    mov dword ptr [_globalbufplc], eax
    movsx eax, byte ptr [ebp + 0x14]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov bh, byte ptr [ebp + 0x1e]
    test bh, bh
    je engine_at_3140
    mov al, bh
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_3140:
    xor eax, eax
    mov al, byte ptr [ebp + 0x1a]
    mov dword ptr [_globalorientation], eax
    test byte ptr [_globalorientation], 0x40
    jne engine_at_319a
    mov eax, dword ptr [_singlobalang]
    mov dword ptr [_globalx1], eax
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [_cosglobalang]
    mov dword ptr [_globaly1], eax
    mov dword ptr [_globaly2], eax
    mov eax, dword ptr [_globalposx]
    shl eax, 0x14
    mov dword ptr [_globalxpanning], eax
    mov eax, dword ptr [_globalposy]
    shl eax, 0x14
    mov edi, eax
    mov dword ptr [_globalypanning], eax
    neg edi
    mov dword ptr [_globalypanning], edi
    {disp32} jmp engine_at_3357
engine_at_319a:
    xor eax, eax
    {disp8} mov ax, word ptr [ebp]
    mov dword ptr [esp + 0xc], eax
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 8]
    shl ebx, 5
    mov esi, dword ptr [eax + _wall]
    mov ecx, dword ptr [ebx + _wall]
    sub ecx, esi
    mov edx, ecx
    imul edx, ecx
    mov edi, dword ptr [eax + _wall + 4]
    mov ebx, dword ptr [ebx + _wall + 4]
    sub ebx, edi
    mov eax, ebx
    imul eax, ebx
    mov dword ptr [esp + 0x10], ecx
    add eax, edx
    mov dword ptr [esp + 8], ebx
    test eax, eax
    jns engine_at_31e7
    neg eax
engine_at_31e7:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_31f9
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_320d
engine_at_31f9:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_320d:
    sar eax, 0xa
    mov ebx, eax
    test eax, eax
    jne engine_at_321d
    {noimm8s} mov ecx, 0x400
    jmp engine_at_322b
engine_at_321d:
    {noimm8s} mov eax, 0x100000
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov ecx, eax
engine_at_322b:
    mov esi, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 0x10]
    mov edi, dword ptr [_cosglobalang]
    mov ebx, dword ptr [_singlobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, ecx
    mov esi, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0xa
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 0xa
    mov edx, dword ptr [_globalx1]
    mov edi, dword ptr [_globalposx]
    mov dword ptr [_globaly1], eax
    mov dword ptr [_globaly2], eax
    mov esi, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [_globalx2], edx
    mov ecx, edx
    neg esi
    mov edx, dword ptr [_globalposy]
    neg ecx
    mov dword ptr [_globaly2], esi
    shl eax, 5
    mov dword ptr [_globalx2], ecx
    mov ebx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    sub ebx, edi
    mov edi, dword ptr [_singlobalang]
    shl ebx, 6
    sub eax, edx
    mov dword ptr [esp + 0x10], ebx
    shl eax, 6
    mov esi, ebx
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    mov dword ptr [esp + 8], eax
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 8]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov ecx, eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_globalx1]
    imul ebx, ecx
    mov edx, dword ptr [_globaly1]
    imul edx, eax
    imul eax, dword ptr [_globalx2]
    sub ebx, edx
    mov dword ptr [_globalxpanning], ebx
    imul ecx, dword ptr [_globaly2]
    add ecx, eax
    mov dword ptr [_globalypanning], ecx
engine_at_3357:
    movsx eax, word ptr [_globalpicnum]
    mov dl, byte ptr [eax + _picsiz]
    and dl, 0xf
    mov dh, 8
    sub dh, dl
    mov al, byte ptr [eax + _picsiz]
    mov byte ptr [_globalxshift], dh
    {noimm8s} and eax, 0xff
    {noimm8s} mov edx, 8
    sar eax, 4
    sub edx, eax
    mov ch, byte ptr [_globalorientation]
    mov byte ptr [_globalyshift], dl
    test ch, 8
    je engine_at_33a7
    inc byte ptr [_globalxshift]
    mov ah, dl
    inc ah
    mov byte ptr [_globalyshift], ah
engine_at_33a7:
    mov eax, dword ptr [_globalorientation]
    and eax, 4
    test eax, eax
    jle engine_at_3406
    mov eax, dword ptr [_globalypanning]
    mov ecx, dword ptr [_globalxpanning]
    mov dword ptr [_globalxpanning], eax
    mov dword ptr [_globalypanning], ecx
    mov eax, dword ptr [_globaly1]
    mov ecx, dword ptr [_globalx2]
    mov dword ptr [_globalx2], eax
    mov dword ptr [_globaly1], ecx
    mov edx, ecx
    mov ecx, dword ptr [_globalx1]
    neg eax
    neg edx
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [_globaly1], edx
    mov dword ptr [_globalx1], eax
    mov dword ptr [_globaly2], ecx
engine_at_3406:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x10
    test eax, eax
    jle engine_at_343c
    mov ebx, dword ptr [_globalx1]
    mov ecx, dword ptr [_globaly1]
    mov esi, dword ptr [_globalxpanning]
    neg ebx
    neg ecx
    neg esi
    mov dword ptr [_globalx1], ebx
    mov dword ptr [_globaly1], ecx
    mov dword ptr [_globalxpanning], esi
engine_at_343c:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x20
    test eax, eax
    jle engine_at_3470
    mov edi, dword ptr [_globalx2]
    mov eax, dword ptr [_globaly2]
    mov edx, dword ptr [_globalypanning]
    neg edi
    neg eax
    neg edx
    mov dword ptr [_globalx2], edi
    mov dword ptr [_globaly2], eax
    mov dword ptr [_globalypanning], edx
engine_at_3470:
    mov al, byte ptr [_globalxshift]
    mov ebx, dword ptr [_globalx1]
    mov esi, dword ptr [_globaly1]
    mov edi, dword ptr [_globalx2]
    mov cl, al
    mov edx, dword ptr [_globaly2]
    shl ebx, cl
    shl esi, cl
    mov dword ptr [_globalx1], ebx
    mov bl, byte ptr [_globalyshift]
    mov dword ptr [_globaly1], esi
    mov cl, bl
    mov esi, dword ptr [_globalxpanning]
    shl edi, cl
    shl edx, cl
    mov dword ptr [_globalx2], edi
    mov dword ptr [_globaly2], edx
    mov cl, al
    mov edi, dword ptr [_globalypanning]
    shl esi, cl
    mov cl, bl
    xor eax, eax
    shl edi, cl
    mov dword ptr [_globalxpanning], esi
    mov dword ptr [_globalypanning], edi
    mov al, byte ptr [ebp + 0x16]
    shl eax, 0x18
    lea edx, [esi + eax]
    mov dword ptr [_globalxpanning], edx
    xor eax, eax
    mov ecx, dword ptr [_globaly1]
    mov al, byte ptr [ebp + 0x18]
    mov edx, dword ptr [_globalx1]
    shl eax, 0x18
    neg edx
    lea ebx, [edi + eax]
    sub edx, ecx
    mov eax, dword ptr [_halfxdimen]
    imul edx, eax
    mov esi, dword ptr [_globaly2]
    mov dword ptr [_globaly1], edx
    mov edx, dword ptr [_globalx2]
    sub edx, esi
    imul edx, eax
    mov ecx, dword ptr [_globalbufplc]
    mov dword ptr [_globalypanning], ebx
    xor ebx, ebx
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [_globalx2], edx
    mov bl, byte ptr [eax + _picsiz]
    mov al, byte ptr [eax + _picsiz]
    sar ebx, 4
    and al, 0xf
    {noimm8s} and eax, 0xff
    call sethlinesizes_
    mov eax, dword ptr [esp + 4]
    movsx ebx, word ptr [eax*2 + _umost]
    dec ebx
    mov esi, eax
    mov ecx, ebx
    {disp32} jmp engine_at_361c
engine_at_356e:
    lea eax, [esi + esi]
    movsx edi, word ptr [eax + _umost]
    mov dx, word ptr [eax + _uplc]
    dec edi
    cmp dx, word ptr [eax + _dmost]
    jge engine_at_358d
    mov eax, edx
    jmp engine_at_3594
engine_at_358d:
    mov ax, word ptr [eax + _dmost]
engine_at_3594:
    movsx ebp, ax
    lea eax, [ebp - 1]
    cmp edi, eax
    {disp32} jge engine_at_35fc
    cmp edi, ecx
    jl engine_at_35be
engine_at_35a6:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_35ba
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_35a6
engine_at_35ba:
    mov ebx, edi
    jmp engine_at_35dd
engine_at_35be:
    cmp ebx, edi
    jge engine_at_35cf
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_35be
engine_at_35cf:
    cmp ebx, edi
    jle engine_at_35dd
    dec ebx
    mov dword ptr [ebx*4 + _lastx + 4], esi
    jmp engine_at_35cf
engine_at_35dd:
    cmp ecx, ebp
    jle engine_at_35ee
    dec ecx
    lea eax, [esi - 1]
    mov edx, ecx
    call hline_
    jmp engine_at_35dd
engine_at_35ee:
    cmp ecx, ebp
    jge engine_at_361b
    inc ecx
    mov dword ptr [ecx*4 + _sectorborder + 508], esi
    jmp engine_at_35ee
engine_at_35fc:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_3610
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_35fc
engine_at_3610:
    movsx ebx, word ptr [esi*2 + _umost + 2]
    dec ebx
    mov ecx, ebx
engine_at_361b:
    inc esi
engine_at_361c:
    cmp esi, dword ptr [esp]
    {disp32} jle engine_at_356e
engine_at_3625:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_3639
    inc ebx
    mov eax, dword ptr [esp]
    mov edx, ebx
    call hline_
    jmp engine_at_3625
engine_at_3639:
    call faketimerhandler_
engine_at_363e:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
florscan_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    push edx
    mov esi, ebx
    movsx ebx, bx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov ebp, OFFSET FLAT:_sector
    add eax, ebx
    add ebp, eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x1d]
    shl eax, 2
    mov ebx, dword ptr [_globalpalwritten]
    mov edx, dword ptr [eax + _palookup]
    cmp edx, ebx
    je engine_at_368c
    mov eax, edx
    mov dword ptr [_globalpalwritten], edx
    call setpalookupaddress_
engine_at_368c:
    mov eax, dword ptr [_globalposz]
    mov ecx, dword ptr [ebp + 0x10]
    sub eax, ecx
    mov dword ptr [_globalzd], eax
    test eax, eax
    jg engine_at_363e
    mov ax, word ptr [ebp + 6]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_36ba
    xor edx, edx
    mov word ptr [_globalpicnum], dx
engine_at_36ba:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx ebx, word ptr [_globalpicnum]
    lea eax, [ebx + ebx]
    cmp word ptr [eax + _tilesizx], 0
    {disp32} jle engine_at_363e
    cmp word ptr [eax + _tilesizy], 0
    {disp32} jle engine_at_363e
    test byte ptr [ebx*4 + _picanm], 0xc0
    je engine_at_3714
    movsx edx, si
    mov eax, ebx
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_3714:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_372a
    call loadtile_
engine_at_372a:
    movsx eax, word ptr [_globalpicnum]
    mov eax, dword ptr [eax*4 + _waloff]
    mov dword ptr [_globalbufplc], eax
    movsx eax, byte ptr [ebp + 0x15]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov dh, byte ptr [ebp + 0x1e]
    test dh, dh
    je engine_at_376f
    mov al, dh
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_376f:
    xor eax, eax
    mov al, byte ptr [ebp + 0x1b]
    mov dword ptr [_globalorientation], eax
    test byte ptr [_globalorientation], 0x40
    jne engine_at_37c9
    mov eax, dword ptr [_singlobalang]
    mov dword ptr [_globalx1], eax
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [_cosglobalang]
    mov dword ptr [_globaly1], eax
    mov dword ptr [_globaly2], eax
    mov eax, dword ptr [_globalposx]
    shl eax, 0x14
    mov dword ptr [_globalxpanning], eax
    mov eax, dword ptr [_globalposy]
    shl eax, 0x14
    mov edi, eax
    mov dword ptr [_globalypanning], eax
    neg edi
    mov dword ptr [_globalypanning], edi
    {disp32} jmp engine_at_3986
engine_at_37c9:
    xor eax, eax
    {disp8} mov ax, word ptr [ebp]
    mov dword ptr [esp + 8], eax
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 8]
    shl ebx, 5
    mov esi, dword ptr [eax + _wall]
    mov ecx, dword ptr [ebx + _wall]
    sub ecx, esi
    mov edx, ecx
    imul edx, ecx
    mov edi, dword ptr [eax + _wall + 4]
    mov ebx, dword ptr [ebx + _wall + 4]
    sub ebx, edi
    mov eax, ebx
    imul eax, ebx
    mov dword ptr [esp + 0x10], ecx
    add eax, edx
    mov dword ptr [esp + 0xc], ebx
    test eax, eax
    jns engine_at_3816
    neg eax
engine_at_3816:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_3828
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_383c
engine_at_3828:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_383c:
    sar eax, 0xa
    mov ebx, eax
    test eax, eax
    jne engine_at_384c
    {noimm8s} mov ecx, 0x400
    jmp engine_at_385a
engine_at_384c:
    {noimm8s} mov eax, 0x100000
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov ecx, eax
engine_at_385a:
    mov esi, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x10]
    mov edi, dword ptr [_cosglobalang]
    mov ebx, dword ptr [_singlobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, ecx
    mov esi, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, 0xa
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 0xa
    mov edx, dword ptr [_globalx1]
    mov edi, dword ptr [_globalposx]
    mov dword ptr [_globaly1], eax
    mov dword ptr [_globaly2], eax
    mov esi, eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [_globalx2], edx
    mov ecx, edx
    neg esi
    mov edx, dword ptr [_globalposy]
    neg ecx
    mov dword ptr [_globaly2], esi
    shl eax, 5
    mov dword ptr [_globalx2], ecx
    mov ebx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    sub ebx, edi
    mov edi, dword ptr [_singlobalang]
    shl ebx, 6
    sub eax, edx
    mov dword ptr [esp + 0x10], ebx
    shl eax, 6
    mov esi, ebx
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    mov dword ptr [esp + 0xc], eax
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 0xc]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov ecx, eax
    mov eax, dword ptr [esp + 0x10]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_globalx1]
    imul ebx, ecx
    mov edx, dword ptr [_globaly1]
    imul edx, eax
    imul eax, dword ptr [_globalx2]
    sub ebx, edx
    mov dword ptr [_globalxpanning], ebx
    imul ecx, dword ptr [_globaly2]
    add ecx, eax
    mov dword ptr [_globalypanning], ecx
engine_at_3986:
    movsx eax, word ptr [_globalpicnum]
    mov dl, byte ptr [eax + _picsiz]
    and dl, 0xf
    mov dh, 8
    sub dh, dl
    mov al, byte ptr [eax + _picsiz]
    mov byte ptr [_globalxshift], dh
    {noimm8s} and eax, 0xff
    {noimm8s} mov edx, 8
    sar eax, 4
    sub edx, eax
    mov bh, byte ptr [_globalorientation]
    mov byte ptr [_globalyshift], dl
    test bh, 8
    je engine_at_39d6
    inc byte ptr [_globalxshift]
    mov ch, dl
    inc ch
    mov byte ptr [_globalyshift], ch
engine_at_39d6:
    mov eax, dword ptr [_globalorientation]
    and eax, 4
    test eax, eax
    jle engine_at_3a35
    mov eax, dword ptr [_globalypanning]
    mov ecx, dword ptr [_globalxpanning]
    mov dword ptr [_globalxpanning], eax
    mov dword ptr [_globalypanning], ecx
    mov eax, dword ptr [_globaly1]
    mov ecx, dword ptr [_globalx2]
    mov dword ptr [_globalx2], eax
    mov dword ptr [_globaly1], ecx
    mov edx, ecx
    mov ecx, dword ptr [_globalx1]
    neg eax
    neg edx
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [_globaly1], edx
    mov dword ptr [_globalx1], eax
    mov dword ptr [_globaly2], ecx
engine_at_3a35:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x10
    test eax, eax
    jle engine_at_3a6b
    mov ebx, dword ptr [_globalx1]
    mov ecx, dword ptr [_globaly1]
    mov esi, dword ptr [_globalxpanning]
    neg ebx
    neg ecx
    neg esi
    mov dword ptr [_globalx1], ebx
    mov dword ptr [_globaly1], ecx
    mov dword ptr [_globalxpanning], esi
engine_at_3a6b:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x20
    test eax, eax
    jle engine_at_3a9f
    mov edi, dword ptr [_globalx2]
    mov eax, dword ptr [_globaly2]
    mov edx, dword ptr [_globalypanning]
    neg edi
    neg eax
    neg edx
    mov dword ptr [_globalx2], edi
    mov dword ptr [_globaly2], eax
    mov dword ptr [_globalypanning], edx
engine_at_3a9f:
    mov bl, byte ptr [_globalxshift]
    mov esi, dword ptr [_globalx1]
    mov edi, dword ptr [_globaly1]
    mov al, byte ptr [_globalyshift]
    mov cl, bl
    mov edx, dword ptr [_globalx2]
    shl esi, cl
    shl edi, cl
    mov dword ptr [_globalx1], esi
    mov dword ptr [_globaly1], edi
    mov cl, al
    mov esi, dword ptr [_globaly2]
    mov edi, dword ptr [_globalxpanning]
    shl edx, cl
    shl esi, cl
    mov cl, bl
    mov dword ptr [_globalx2], edx
    shl edi, cl
    mov cl, al
    mov eax, dword ptr [_globalypanning]
    mov dword ptr [_globaly2], esi
    shl eax, cl
    mov dword ptr [_globalxpanning], edi
    mov dword ptr [_globalypanning], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x17]
    shl eax, 0x18
    lea edx, [edi + eax]
    mov ecx, dword ptr [_globaly1]
    mov dword ptr [_globalxpanning], edx
    xor eax, eax
    mov ebx, dword ptr [_globalypanning]
    mov al, byte ptr [ebp + 0x19]
    mov edx, dword ptr [_globalx1]
    shl eax, 0x18
    neg edx
    add ebx, eax
    sub edx, ecx
    mov eax, dword ptr [_halfxdimen]
    imul edx, eax
    mov dword ptr [_globaly1], edx
    mov edx, dword ptr [_globalx2]
    sub edx, esi
    imul edx, eax
    mov ecx, dword ptr [_globalbufplc]
    mov dword ptr [_globalypanning], ebx
    xor ebx, ebx
    movsx eax, word ptr [_globalpicnum]
    mov dword ptr [_globalx2], edx
    mov bl, byte ptr [eax + _picsiz]
    mov al, byte ptr [eax + _picsiz]
    sar ebx, 4
    and al, 0xf
    {noimm8s} and eax, 0xff
    call sethlinesizes_
    mov eax, dword ptr [esp + 4]
    add eax, eax
    mov dx, word ptr [eax + _dplc]
    mov bx, word ptr [eax + _umost]
    cmp dx, bx
    jle engine_at_3ba1
    mov eax, edx
    jmp engine_at_3ba3
engine_at_3ba1:
    mov eax, ebx
engine_at_3ba3:
    movsx ebx, ax
    dec ebx
    mov esi, dword ptr [esp + 4]
    mov ecx, ebx
    {disp32} jmp engine_at_3c76
engine_at_3bb2:
    lea eax, [esi + esi]
    mov di, word ptr [eax + _dplc]
    mov dx, word ptr [eax + _umost]
    cmp di, dx
    jle engine_at_3bcc
    mov eax, edi
    jmp engine_at_3bce
engine_at_3bcc:
    mov eax, edx
engine_at_3bce:
    movsx edi, ax
    movsx ebp, word ptr [esi*2 + _dmost]
    dec edi
    lea eax, [ebp - 1]
    cmp edi, eax
    {disp32} jge engine_at_3c3f
    cmp edi, ecx
    jl engine_at_3c01
engine_at_3be9:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_3bfd
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_3be9
engine_at_3bfd:
    mov ebx, edi
    jmp engine_at_3c20
engine_at_3c01:
    cmp ebx, edi
    jge engine_at_3c12
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_3c01
engine_at_3c12:
    cmp ebx, edi
    jle engine_at_3c20
    dec ebx
    mov dword ptr [ebx*4 + _lastx + 4], esi
    jmp engine_at_3c12
engine_at_3c20:
    cmp ecx, ebp
    jle engine_at_3c31
    dec ecx
    lea eax, [esi - 1]
    mov edx, ecx
    call hline_
    jmp engine_at_3c20
engine_at_3c31:
    cmp ecx, ebp
    jge engine_at_3c75
    inc ecx
    mov dword ptr [ecx*4 + _sectorborder + 508], esi
    jmp engine_at_3c31
engine_at_3c3f:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_3c53
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call hline_
    jmp engine_at_3c3f
engine_at_3c53:
    lea eax, [esi + esi]
    mov bx, word ptr [eax + _dplc + 2]
    mov cx, word ptr [eax + _umost + 2]
    cmp bx, cx
    jle engine_at_3c6d
    mov eax, ebx
    jmp engine_at_3c6f
engine_at_3c6d:
    mov eax, ecx
engine_at_3c6f:
    movsx ebx, ax
    dec ebx
    mov ecx, ebx
engine_at_3c75:
    inc esi
engine_at_3c76:
    cmp esi, dword ptr [esp]
    {disp32} jle engine_at_3bb2
engine_at_3c7f:
    lea eax, [ecx - 1]
    cmp ebx, eax
    {disp32} jge engine_at_3639
    inc ebx
    mov eax, dword ptr [esp]
    mov edx, ebx
    call hline_
    jmp engine_at_3c7f
wallscan_:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xac
    push eax
    push edx
    push ebx
    push ecx
    movsx eax, word ptr [_globalpicnum]
    movsx edx, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0x84], eax
    mov ax, word ptr [_globalpicnum]
    cwde
    mov dword ptr [esp + 0x74], edx
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    test edx, edx
    {disp32} jle engine_at_4857
    cmp dword ptr [esp + 0x84], 0
    {disp32} jle engine_at_4857
    mov eax, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 4]
    add eax, eax
    add eax, ecx
    mov esi, dword ptr [_ydimen]
    movsx eax, word ptr [eax]
    cmp eax, esi
    jle engine_at_3d21
    mov eax, dword ptr [esp + 8]
    add eax, eax
    add eax, ecx
    movsx eax, word ptr [eax]
    cmp eax, esi
    {disp32} jg engine_at_4857
engine_at_3d21:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp]
    add eax, eax
    add eax, edx
    cmp word ptr [eax], 0
    jge engine_at_3d47
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esp]
    add eax, eax
    add eax, ebx
    cmp word ptr [eax], 0
    {disp32} jl engine_at_4857
engine_at_3d47:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_3d5d
    call loadtile_
engine_at_3d5d:
    mov eax, dword ptr [_globalorientation]
    {noimm8s} and eax, 0x100
    test eax, eax
    jle engine_at_3d87
    mov esi, dword ptr [_globalyscale]
    mov edi, dword ptr [_globalzd]
    neg esi
    neg edi
    mov dword ptr [_globalyscale], esi
    mov dword ptr [_globalzd], edi
engine_at_3d87:
    cmp dword ptr [esp + 0xc], 0
    jge engine_at_3d94
    xor eax, eax
    mov dword ptr [esp + 0xc], eax
engine_at_3d94:
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [_xdimen]
    cmp eax, edx
    jl engine_at_3da9
    lea eax, [edx - 1]
    mov dword ptr [esp + 8], eax
engine_at_3da9:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_3e23
    mov cl, byte ptr [esp + 0xc]
    mov ah, byte ptr [_viewoffset]
    {noimm8s} mov edi, 4
    add cl, ah
    mov al, 1
    and cl, 3
    {noimm8s} mov ebp, 0xc
    shl al, cl
    mov edx, dword ptr [esp + 0xc]
    mov byte ptr [esp + 0xb8], al
    mov byte ptr [esp + 0xb4], al
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x90], edi
    sub eax, edx
    mov dword ptr [esp + 0x7c], ebp
    cmp eax, edi
    jge engine_at_3e12
    mov cl, byte ptr [esp + 8]
    mov dl, byte ptr [_viewoffset]
    inc cl
    add cl, dl
    mov al, 1
    and cl, 3
    shl al, cl
    mov byte ptr [esp + 0xb4], al
engine_at_3e12:
    xor eax, eax
    {noimm8s} mov edx, 0x3c5
    mov al, byte ptr [esp + 0xb8]
    out dx, al
    jmp engine_at_3e38
engine_at_3e23:
    {noimm8s} mov ecx, 1
    {noimm8s} mov esi, 3
    mov dword ptr [esp + 0x90], ecx
    mov dword ptr [esp + 0x7c], esi
engine_at_3e38:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x78], eax
    movsx eax, word ptr [_globalpicnum]
    mov al, byte ptr [eax + _picsiz]
    mov cl, al
    {noimm8s} mov eax, 1
    and cl, 0xf
    mov ebx, dword ptr [esp + 0x74]
    shl eax, cl
    cmp eax, ebx
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esp + 0x88], eax
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    {noimm8s} mov eax, 1
    sar ecx, 4
    shl eax, cl
    cmp eax, dword ptr [esp + 0x84]
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esp + 0x8c], eax
    mov eax, dword ptr [_globalpal]
    mov eax, dword ptr [eax*4 + _palookup]
    mov dword ptr [esp + 0x80], eax
engine_at_3eb0:
    mov eax, dword ptr [esp + 0x78]
    mov esi, dword ptr [esp + 8]
    mov dword ptr [esp + 0x9c], eax
engine_at_3ebf:
    mov eax, dword ptr [esp + 0x9c]
    mov dx, word ptr [eax*2 + _umost]
    cmp dx, word ptr [eax*2 + _dmost]
    jle engine_at_3eec
    cmp eax, esi
    jg engine_at_3eec
    mov eax, dword ptr [esp + 0x90]
    add dword ptr [esp + 0x9c], eax
    jmp engine_at_3ebf
engine_at_3eec:
    mov eax, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0x7c]
    mov edx, dword ptr [esp + 0x9c]
    sub eax, ebp
    cmp eax, edx
    {disp32} jl engine_at_468e
    xor ebx, ebx
    mov edi, edx
    mov dword ptr [esp + 0x94], ebx
    mov dword ptr [esp + 0xb0], ebx
    {disp32} jmp engine_at_40d1
engine_at_3f1c:
    mov edx, dword ptr [esp + 4]
    mov eax, edi
    movsx edx, word ptr [edx + eax*2]
    movsx eax, word ptr [edi*2 + _umost]
    mov dword ptr [esp + 0xac], edx
    cmp eax, edx
    jle engine_at_3f40
    mov dword ptr [esp + 0xac], eax
engine_at_3f40:
    mov esi, dword ptr [esp]
    mov eax, edi
    movsx esi, word ptr [esi + eax*2]
    movsx eax, word ptr [edi*2 + _dmost]
    cmp eax, esi
    jge engine_at_3f57
    mov esi, eax
engine_at_3f57:
    cmp esi, dword ptr [esp + 0xac]
    jle engine_at_3f75
    mov ebp, edi
    mov eax, dword ptr [esp + 0xcc]
    shl ebp, 2
    add eax, ebp
    mov edx, dword ptr [eax]
    cmp edx, 4
    jg engine_at_3fa1
engine_at_3f75:
    mov cl, byte ptr [esp + 0xb0]
    {noimm8s} mov eax, 1
    shl eax, cl
    mov ecx, dword ptr [esp + 0x94]
    mov esi, dword ptr [esp + 0x90]
    add ecx, eax
    add edi, esi
    mov dword ptr [esp + 0x94], ecx
    {disp32} jmp engine_at_40ca
engine_at_3fa1:
    mov eax, edx
    mov edx, eax
    test eax, eax
    jns engine_at_3fab
    neg eax
engine_at_3fab:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_3fd3
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_3fde
engine_at_3fd3:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_3fde:
    test edx, edx
    jns engine_at_3fe4
    neg eax
engine_at_3fe4:
    shl eax, 2
    mov dword ptr [esp + 0xa8], eax
    mov eax, dword ptr [esp + 0xb0]
    mov edx, dword ptr [esp + 0xa8]
    mov dword ptr [esp + eax*4 + 0x50], edx
    mov eax, dword ptr [esp + 0xd0]
    dec esi
    mov edx, dword ptr [eax + ebp]
    mov ebx, dword ptr [_globalxpanning]
    sar edx, 6
    mov ecx, dword ptr [esp + 0x88]
    add edx, ebx
    test ecx, ecx
    jne engine_at_402e
    mov ebp, dword ptr [esp + 0x74]
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    jmp engine_at_4035
engine_at_402e:
    mov eax, dword ptr [esp + 0x74]
    dec eax
    and edx, eax
engine_at_4035:
    cmp dword ptr [esp + 0x8c], 0
    jne engine_at_4049
    imul edx, dword ptr [esp + 0x84]
    jmp engine_at_405d
engine_at_4049:
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    sar ecx, 4
    shl edx, cl
engine_at_405d:
    movsx eax, word ptr [_globalpicnum]
    mov ecx, dword ptr [eax*4 + _waloff]
    mov ebp, dword ptr [esp + 0xb0]
    add edx, ecx
    mov dword ptr [esp + ebp*4 + 0x30], edx
    mov eax, dword ptr [esp + 0xa8]
    imul eax, dword ptr [_globalyscale]
    mov ebx, dword ptr [esp + 0xac]
    sub ebx, dword ptr [_globalhoriz]
    inc ebx
    mov dword ptr [esp + 0xa8], eax
    imul ebx
    add eax, dword ptr [_globalzd]
    mov ebx, dword ptr [esp + 0x90]
    mov dword ptr [esp + ebp*4 + 0x40], eax
    mov eax, dword ptr [esp + 0xa8]
    add edi, ebx
    mov dword ptr [esp + ebp*4 + 0x20], eax
    mov eax, dword ptr [esp + 0xac]
    mov dword ptr [esp + ebp*4 + 0x10], esi
    mov dword ptr [esp + ebp*4 + 0x60], eax
engine_at_40ca:
    inc dword ptr [esp + 0xb0]
engine_at_40d1:
    cmp dword ptr [esp + 0xb0], 4
    {disp32} jl engine_at_3f1c
    cmp dword ptr [esp + 0x94], 0xf
    {disp32} je engine_at_4563
    mov eax, dword ptr [esp + 0x50]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4109
    xor eax, eax
engine_at_4109:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4117
    lea eax, [edx - 1]
engine_at_4117:
    mov edx, dword ptr [esp + 0x80]
    shl eax, 8
    mov ebx, dword ptr [_globvis]
    add edx, eax
    mov eax, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x50], edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4143
    xor eax, eax
engine_at_4143:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4151
    lea eax, [edx - 1]
engine_at_4151:
    mov edx, dword ptr [esp + 0x80]
    shl eax, 8
    add edx, eax
    mov eax, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x5c], edx
    cmp eax, edx
    jne engine_at_4184
    test byte ptr [esp + 0x94], 9
    jne engine_at_4184
    mov eax, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x54], eax
    mov dword ptr [esp + 0x58], eax
    {disp32} jmp engine_at_41f8
engine_at_4184:
    mov eax, dword ptr [esp + 0x54]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_41a0
    xor eax, eax
engine_at_41a0:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_41ae
    lea eax, [edx - 1]
engine_at_41ae:
    mov edx, dword ptr [esp + 0x80]
    shl eax, 8
    mov ebx, dword ptr [_globvis]
    add edx, eax
    mov eax, dword ptr [esp + 0x58]
    mov dword ptr [esp + 0x54], edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_41da
    xor eax, eax
engine_at_41da:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_41e8
    lea eax, [edx - 1]
engine_at_41e8:
    mov edx, dword ptr [esp + 0x80]
    shl eax, 8
    add edx, eax
    mov dword ptr [esp + 0x58], edx
engine_at_41f8:
    mov edx, dword ptr [_ydimen]
    xor ecx, ecx
    xor esi, esi
    mov dword ptr [esp + 0x98], ecx
    mov dword ptr [esp + 0xa0], edx
    mov dword ptr [esp + 0xb0], ecx
    jmp engine_at_4281
engine_at_4219:
    shl eax, 2
    mov ebx, dword ptr [esp + eax + 0x60]
    cmp edx, ebx
    jle engine_at_4226
    mov edx, ebx
engine_at_4226:
    mov eax, dword ptr [esp + 0xb0]
    shl eax, 2
    mov ecx, dword ptr [esp + 0x98]
    mov ebx, dword ptr [esp + eax + 0x60]
    cmp ebx, ecx
    jle engine_at_4246
    mov dword ptr [esp + 0x98], ebx
engine_at_4246:
    mov eax, dword ptr [esp + 0xb0]
    shl eax, 2
    mov edi, dword ptr [esp + 0xa0]
    mov ebx, dword ptr [esp + eax + 0x10]
    cmp ebx, edi
    jge engine_at_4266
    mov dword ptr [esp + 0xa0], ebx
engine_at_4266:
    mov eax, dword ptr [esp + 0xb0]
    shl eax, 2
    mov ebp, dword ptr [esp + eax + 0x10]
    cmp esi, ebp
    jge engine_at_427a
    mov esi, ebp
engine_at_427a:
    inc dword ptr [esp + 0xb0]
engine_at_4281:
    mov eax, dword ptr [esp + 0xb0]
    cmp eax, 4
    jl engine_at_4219
    cmp dword ptr [esp + 0x94], 0
    jg engine_at_42ab
    mov eax, dword ptr [esp + 0x98]
    cmp eax, dword ptr [esp + 0xa0]
    {disp32} jl engine_at_439e
engine_at_42ab:
    xor eax, eax
    mov dword ptr [esp + 0xb0], eax
    {disp32} jmp engine_at_4389
engine_at_42b9:
    mov cl, byte ptr [esp + 0xb0]
    {noimm8s} mov eax, 1
    mov ebp, dword ptr [esp + 0x94]
    shl eax, cl
    test eax, ebp
    {disp32} jne engine_at_4382
    mov eax, edi
    mov edx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp edx, 2
    jl engine_at_4316
    mov edx, dword ptr [esp + 0x9c]
    mov edi, dword ptr [_viewoffset]
    mov eax, dword ptr [esp + eax + 0x60]
    add edx, edi
    mov eax, dword ptr [eax*4 + _ylookup]
    sar edx, 2
    mov ebp, dword ptr [esp + 0xb0]
    add eax, edx
    mov edx, dword ptr [_chainplace]
    add eax, ebp
    jmp engine_at_433a
engine_at_4316:
    mov eax, dword ptr [esp + eax + 0x60]
    mov ebx, dword ptr [esp + 0x9c]
    mov eax, dword ptr [eax*4 + _ylookup]
    add eax, ebx
    mov esi, dword ptr [_frameplace]
    add eax, edi
    mov edx, dword ptr [_viewoffset]
    add eax, esi
engine_at_433a:
    add edx, eax
    mov dword ptr [esp + 0xa4], edx
    mov eax, dword ptr [esp + 0xb0]
    mov edi, dword ptr [esp + 0xa4]
    mov esi, dword ptr [esp + eax*4 + 0x30]
    mov edx, dword ptr [esp + eax*4 + 0x10]
    mov ecx, dword ptr [esp + eax*4 + 0x60]
    mov ebx, dword ptr [esp + eax*4 + 0x40]
    sub edx, ecx
    mov ebp, dword ptr [esp + eax*4 + 0x50]
    mov ecx, edx
    movsx edx, word ptr [_globalshiftval]
    shl ecx, 8
    mov eax, dword ptr [esp + eax*4 + 0x20]
    add ecx, edx
    mov edx, ebx
    mov ebx, ebp
    call prevlineasm1_
engine_at_4382:
    inc dword ptr [esp + 0xb0]
engine_at_4389:
    mov edi, dword ptr [esp + 0xb0]
    cmp edi, 4
    {disp32} jl engine_at_42b9
    {disp32} jmp engine_at_4563
engine_at_439e:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_43bf
    mov eax, dword ptr [esp + 0x9c]
    add eax, dword ptr [_viewoffset]
    mov edx, dword ptr [_chainplace]
    sar eax, 2
    jmp engine_at_43d4
engine_at_43bf:
    mov eax, dword ptr [esp + 0x9c]
    mov esi, dword ptr [_frameplace]
    mov edx, dword ptr [_viewoffset]
    add eax, esi
engine_at_43d4:
    add edx, eax
    mov dword ptr [esp + 0x70], edx
    {noimm8s} mov dword ptr [esp + 0xb0], 3
    jmp engine_at_4438
engine_at_43e7:
    mov ecx, dword ptr [esp + 0x70]
    mov eax, dword ptr [esp + edx*4 + 0x60]
    mov ebp, edx
    mov esi, dword ptr [esp + edx*4 + 0x30]
    mov edi, dword ptr [eax*4 + _ylookup]
    mov ebx, dword ptr [esp + ebp*4 + 0x60]
    mov eax, dword ptr [esp + 0x98]
    add edi, ecx
    movsx ecx, word ptr [_globalshiftval]
    sub eax, ebx
    add edi, edx
    shl eax, 8
    mov edx, dword ptr [esp + edx*4 + 0x40]
    mov ebx, dword ptr [esp + ebp*4 + 0x50]
    add ecx, eax
    mov eax, dword ptr [esp + ebp*4 + 0x20]
    call prevlineasm1_
    mov ecx, ebp
    dec ecx
    mov dword ptr [esp + ebp*4 + 0x40], eax
    mov dword ptr [esp + 0xb0], ecx
engine_at_4438:
    mov edx, dword ptr [esp + 0xb0]
    test edx, edx
    jge engine_at_43e7
    mov eax, dword ptr [esp + 0xa0]
    mov ebx, dword ptr [esp + 0x98]
    cmp eax, ebx
    {disp32} jle engine_at_44f3
    mov eax, ebx
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_4489
    mov edx, dword ptr [esp + 0x9c]
    add edx, dword ptr [_viewoffset]
    mov eax, dword ptr [eax + _ylookup + 4]
    sar edx, 2
    add eax, edx
    mov edx, dword ptr [_chainplace]
    jmp engine_at_44a6
engine_at_4489:
    mov esi, dword ptr [esp + 0x9c]
    mov eax, dword ptr [eax + _ylookup + 4]
    mov edi, dword ptr [_frameplace]
    add eax, esi
    mov edx, dword ptr [_viewoffset]
    add eax, edi
engine_at_44a6:
    add edx, eax
    mov dword ptr [esp + 0xa4], edx
    mov eax, dword ptr [esp + 0xa0]
    mov edx, dword ptr [esp + 0x98]
    mov edi, dword ptr [esp + 0xa4]
    lea esi, [esp + 0x50]
    sub eax, edx
    lea ebx, [esp + 0x20]
    shl eax, 8
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} sub eax, 0x100
    lea edx, [esp + 0x30]
    add ecx, eax
    lea eax, [esp + 0x40]
    call vlineasm4_
    mov dword ptr [esp + 0xa4], eax
engine_at_44f3:
    {noimm8s} mov dword ptr [esp + 0xb0], 3
    jmp engine_at_4558
engine_at_4500:
    mov eax, esi
    shl eax, 2
    mov edi, dword ptr [esp + 0xa0]
    cmp edi, dword ptr [esp + eax + 0x10]
    jge engine_at_4551
    mov ecx, dword ptr [esp + 0xa0]
    mov ebx, dword ptr [esp + eax + 0x10]
    mov edi, dword ptr [esp + 0xa4]
    sub ebx, ecx
    mov edx, dword ptr [esp + eax + 0x40]
    mov ecx, ebx
    add edi, esi
    shl ecx, 8
    movsx ebx, word ptr [_globalshiftval]
    {noimm8s} sub ecx, 0x100
    mov esi, dword ptr [esp + eax + 0x30]
    add ecx, ebx
    mov ebx, dword ptr [esp + eax + 0x50]
    mov eax, dword ptr [esp + eax + 0x20]
    call prevlineasm1_
engine_at_4551:
    dec dword ptr [esp + 0xb0]
engine_at_4558:
    mov esi, dword ptr [esp + 0xb0]
    test esi, esi
    jge engine_at_4500
engine_at_4563:
    mov eax, dword ptr [esp + 0x90]
    mov edi, dword ptr [esp + 0x9c]
    shl eax, 2
    add edi, eax
    mov dword ptr [esp + 0x9c], edi
    {disp32} jmp engine_at_3eec
engine_at_4582:
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizx]
    dec eax
    and edx, eax
engine_at_4594:
    cmp dword ptr [esp + 0x8c], 0
    jne engine_at_45b2
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizy]
    imul edx, eax
    jmp engine_at_45c6
engine_at_45b2:
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    sar ecx, 4
    shl edx, cl
engine_at_45c6:
    mov ebx, dword ptr [esp + 0xac]
    movsx eax, word ptr [_globalpicnum]
    mov edi, dword ptr [_globalhoriz]
    mov ecx, dword ptr [eax*4 + _waloff]
    sub ebx, edi
    mov eax, dword ptr [esp + 0xa8]
    inc ebx
    add ecx, edx
    imul ebx
    mov edx, dword ptr [_globalzd]
    add edx, eax
    mov eax, dword ptr [esp + 0xac]
    mov ebx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ebx, 2
    jl engine_at_462c
    mov ebx, dword ptr [esp + 0x9c]
    add ebx, dword ptr [_viewoffset]
    mov eax, dword ptr [eax + _ylookup]
    sar ebx, 2
    add eax, ebx
    mov ebx, dword ptr [_chainplace]
    jmp engine_at_4649
engine_at_462c:
    mov edi, dword ptr [esp + 0x9c]
    mov eax, dword ptr [eax + _ylookup]
    mov ebx, dword ptr [_frameplace]
    add eax, edi
    add eax, ebx
    mov ebx, dword ptr [_viewoffset]
engine_at_4649:
    add ebx, eax
    mov dword ptr [esp + 0xa4], ebx
    mov eax, dword ptr [esp + 0xac]
    mov edi, dword ptr [esp + 0xa4]
    sub esi, eax
    movsx eax, word ptr [_globalshiftval]
    shl esi, 8
    mov ebx, ebp
    add eax, esi
    mov esi, ecx
    mov ecx, eax
    mov eax, dword ptr [esp + 0xa8]
    call vlineasm1_
engine_at_4680:
    mov eax, dword ptr [esp + 0x90]
    add dword ptr [esp + 0x9c], eax
engine_at_468e:
    mov eax, dword ptr [esp + 0x9c]
    cmp eax, dword ptr [esp + 8]
    {disp32} jg engine_at_47f2
    mov edx, dword ptr [esp + 0xcc]
    shl eax, 2
    add eax, edx
    cmp dword ptr [eax], 4
    jle engine_at_4680
    mov eax, dword ptr [esp + 0x9c]
    mov edx, dword ptr [esp + 4]
    movsx edx, word ptr [edx + eax*2]
    movsx eax, word ptr [eax*2 + _umost]
    mov dword ptr [esp + 0xac], edx
    cmp eax, edx
    jle engine_at_46d9
    mov dword ptr [esp + 0xac], eax
engine_at_46d9:
    mov eax, dword ptr [esp + 0x9c]
    mov esi, dword ptr [esp]
    movsx esi, word ptr [esi + eax*2]
    movsx eax, word ptr [eax*2 + _dmost]
    cmp esi, eax
    jle engine_at_46f5
    mov esi, eax
engine_at_46f5:
    cmp esi, dword ptr [esp + 0xac]
    jle engine_at_4680
    mov eax, dword ptr [esp + 0x9c]
    mov ebp, dword ptr [esp + 0xcc]
    shl eax, 2
    add eax, ebp
    mov eax, dword ptr [eax]
    mov edx, eax
    test eax, eax
    jns engine_at_471b
    neg eax
engine_at_471b:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_4743
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_474e
engine_at_4743:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_474e:
    test edx, edx
    jns engine_at_4754
    neg eax
engine_at_4754:
    shl eax, 2
    mov ebx, dword ptr [_globvis]
    mov dword ptr [esp + 0xa8], eax
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    dec esi
    test eax, eax
    jge engine_at_4777
    xor eax, eax
engine_at_4777:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4785
    lea eax, [edx - 1]
engine_at_4785:
    mov ebp, dword ptr [esp + 0x80]
    shl eax, 8
    mov ebx, dword ptr [_globalyscale]
    add ebp, eax
    mov eax, dword ptr [esp + 0xa8]
    imul eax, ebx
    mov dword ptr [esp + 0xa8], eax
    mov eax, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp + 0xd0]
    shl eax, 2
    add eax, ecx
    mov edx, dword ptr [eax]
    mov edi, dword ptr [_globalxpanning]
    sar edx, 6
    mov eax, dword ptr [esp + 0x88]
    add edx, edi
    test eax, eax
    {disp32} jne engine_at_4582
    movsx eax, word ptr [_globalpicnum]
    movsx ebx, word ptr [eax*2 + _tilesizx]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {disp32} jmp engine_at_4594
engine_at_47f2:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_4834
    mov dh, byte ptr [esp + 0xb8]
    xor eax, eax
    add dh, dh
    mov al, dh
    mov byte ptr [esp + 0xb8], dh
    cmp eax, 0x10
    jne engine_at_481c
    mov byte ptr [esp + 0xb8], 1
engine_at_481c:
    {noimm8s} mov edx, 0x3c5
    xor eax, eax
    mov ebp, dword ptr [esp + 0x78]
    mov al, byte ptr [esp + 0xb8]
    inc ebp
    out dx, al
    mov dword ptr [esp + 0x78], ebp
engine_at_4834:
    cmp dword ptr [esp + 0x90], 4
    jne engine_at_4852
    mov al, byte ptr [esp + 0xb8]
    cmp al, byte ptr [esp + 0xb4]
    {disp32} jne engine_at_3eb0
engine_at_4852:
    call faketimerhandler_
engine_at_4857:
    {noimm8s} add esp, 0xbc
    {disp32} jmp engine_at_1225a
maskwallscan_:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x9c
    push eax
    push edx
    push ebx
    push ecx
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    add eax, eax
    cmp word ptr [eax + _tilesizx], 0
    {disp32} jle engine_at_545f
    cmp word ptr [eax + _tilesizy], 0
    {disp32} jle engine_at_545f
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 4]
    add eax, eax
    add eax, edx
    mov ebx, dword ptr [_ydimen]
    movsx eax, word ptr [eax]
    cmp eax, ebx
    jle engine_at_48d9
    mov eax, dword ptr [esp + 8]
    add eax, eax
    add eax, edx
    movsx eax, word ptr [eax]
    cmp eax, ebx
    {disp32} jg engine_at_545f
engine_at_48d9:
    mov eax, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp]
    add eax, eax
    add eax, edi
    cmp word ptr [eax], 0
    jge engine_at_48fc
    mov eax, dword ptr [esp + 8]
    add eax, eax
    add eax, edi
    cmp word ptr [eax], 0
    {disp32} jl engine_at_545f
engine_at_48fc:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_4912
    call loadtile_
engine_at_4912:
    mov eax, dword ptr [_globalorientation]
    {noimm8s} and eax, 0x100
    test eax, eax
    jle engine_at_493c
    mov ecx, dword ptr [_globalyscale]
    mov esi, dword ptr [_globalzd]
    neg ecx
    neg esi
    mov dword ptr [_globalyscale], ecx
    mov dword ptr [_globalzd], esi
engine_at_493c:
    cmp dword ptr [esp + 0xc], 0
    jge engine_at_4949
    xor ebp, ebp
    mov dword ptr [esp + 0xc], ebp
engine_at_4949:
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [_xdimen]
    cmp eax, edx
    jl engine_at_495e
    lea eax, [edx - 1]
    mov dword ptr [esp + 8], eax
engine_at_495e:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_49d8
    mov cl, byte ptr [esp + 0xc]
    mov ah, byte ptr [_viewoffset]
    {noimm8s} mov edi, 4
    add cl, ah
    mov al, 1
    and cl, 3
    {noimm8s} mov ebp, 0xc
    shl al, cl
    mov edx, dword ptr [esp + 0xc]
    mov byte ptr [esp + 0xa8], al
    mov byte ptr [esp + 0xa4], al
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x88], edi
    sub eax, edx
    mov dword ptr [esp + 0x74], ebp
    cmp eax, edi
    jge engine_at_49c7
    mov cl, byte ptr [esp + 8]
    mov dl, byte ptr [_viewoffset]
    inc cl
    add cl, dl
    mov al, 1
    and cl, 3
    shl al, cl
    mov byte ptr [esp + 0xa4], al
engine_at_49c7:
    xor eax, eax
    {noimm8s} mov edx, 0x3c5
    mov al, byte ptr [esp + 0xa8]
    out dx, al
    jmp engine_at_49ed
engine_at_49d8:
    {noimm8s} mov ecx, 1
    {noimm8s} mov esi, 3
    mov dword ptr [esp + 0x88], ecx
    mov dword ptr [esp + 0x74], esi
engine_at_49ed:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x70], eax
    movsx eax, word ptr [_globalpicnum]
    mov cl, byte ptr [eax + _picsiz]
    {noimm8s} mov edx, 1
    and cl, 0xf
    movsx eax, word ptr [eax*2 + _tilesizx]
    shl edx, cl
    cmp edx, eax
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esp + 0x84], eax
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    {noimm8s} mov edx, 1
    sar ecx, 4
    movsx eax, word ptr [eax*2 + _tilesizy]
    shl edx, cl
    cmp edx, eax
    sete al
    {noimm8s} and eax, 0xff
    mov dword ptr [esp + 0x80], eax
    mov eax, dword ptr [_globalpal]
    mov eax, dword ptr [eax*4 + _palookup]
    mov dword ptr [esp + 0x7c], eax
engine_at_4a67:
    mov eax, dword ptr [esp + 0x70]
    mov esi, dword ptr [esp + 8]
    mov ebx, dword ptr [_windowx1]
    mov ecx, dword ptr [_windowy1]
    mov dword ptr [esp + 0x98], eax
engine_at_4a82:
    mov edx, dword ptr [esp + 0x98]
    add edx, ebx
    mov eax, dword ptr [esp + 0x98]
    movsx edx, word ptr [edx*2 + _startumost]
    movsx eax, word ptr [eax*2 + _dmost]
    sub edx, ecx
    cmp edx, eax
    jle engine_at_4ac1
    cmp esi, dword ptr [esp + 0x98]
    jl engine_at_4ac1
    mov eax, dword ptr [esp + 0x88]
    add dword ptr [esp + 0x98], eax
    jmp engine_at_4a82
engine_at_4ac1:
    mov eax, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0x74]
    mov edx, dword ptr [esp + 0x98]
    sub eax, ebp
    cmp eax, edx
    {disp32} jl engine_at_527b
    xor ebx, ebx
    mov edi, edx
    mov dword ptr [esp + 0x8c], ebx
    mov dword ptr [esp + 0xa0], ebx
    {disp32} jmp engine_at_4ccc
engine_at_4af1:
    mov eax, dword ptr [_windowx1]
    add eax, edi
    mov ecx, dword ptr [esp + 4]
    movsx edx, word ptr [eax*2 + _startumost]
    lea eax, [edi + edi]
    mov ebx, dword ptr [_windowy1]
    add eax, ecx
    sub edx, ebx
    movsx eax, word ptr [eax]
    cmp eax, edx
    jle engine_at_4b1a
    mov edx, eax
engine_at_4b1a:
    mov eax, dword ptr [esp + 0xa0]
    mov dword ptr [esp + eax*4 + 0x50], edx
    mov eax, dword ptr [_windowx1]
    mov ebp, dword ptr [esp]
    add eax, edi
    mov esi, dword ptr [_windowy1]
    lea edx, [edi + edi]
    movsx eax, word ptr [eax*2 + _startdmost]
    add edx, ebp
    sub eax, esi
    movsx edx, word ptr [edx]
    cmp edx, eax
    jge engine_at_4b4d
    mov eax, edx
engine_at_4b4d:
    mov esi, dword ptr [esp + 0xa0]
    shl esi, 2
    mov dword ptr [esp + esi + 0x10], eax
    dec eax
    mov edx, dword ptr [esp + esi + 0x50]
    mov dword ptr [esp + esi + 0x10], eax
    cmp eax, edx
    jl engine_at_4b7d
    mov ebp, edi
    mov eax, dword ptr [esp + 0xbc]
    shl ebp, 2
    add eax, ebp
    mov ebx, dword ptr [eax]
    cmp ebx, 4
    jg engine_at_4ba9
engine_at_4b7d:
    mov cl, byte ptr [esp + 0xa0]
    {noimm8s} mov eax, 1
    mov edx, dword ptr [esp + 0x8c]
    shl eax, cl
    mov ebx, dword ptr [esp + 0x88]
    add edx, eax
    add edi, ebx
    mov dword ptr [esp + 0x8c], edx
    {disp32} jmp engine_at_4cc5
engine_at_4ba9:
    mov eax, ebx
    mov edx, eax
    test eax, eax
    jns engine_at_4bb3
    neg eax
engine_at_4bb3:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_4bdb
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_4be6
engine_at_4bdb:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_4be6:
    test edx, edx
    jns engine_at_4bec
    neg eax
engine_at_4bec:
    shl eax, 2
    mov dword ptr [esp + esi + 0x20], eax
    mov dword ptr [esp + esi + 0x60], eax
    mov eax, dword ptr [_globalyscale]
    mov edx, dword ptr [esp + esi + 0x20]
    imul edx, eax
    mov eax, dword ptr [esp + 0xc0]
    mov dword ptr [esp + esi + 0x20], edx
    mov edx, dword ptr [eax + ebp]
    mov ecx, dword ptr [_globalxpanning]
    sar edx, 6
    mov esi, dword ptr [esp + 0x84]
    add edx, ecx
    test esi, esi
    jne engine_at_4c3f
    movsx eax, word ptr [_globalpicnum]
    movsx ebx, word ptr [eax*2 + _tilesizx]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    jmp engine_at_4c51
engine_at_4c3f:
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizx]
    dec eax
    and edx, eax
engine_at_4c51:
    cmp dword ptr [esp + 0x80], 0
    jne engine_at_4c6f
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizy]
    imul edx, eax
    jmp engine_at_4c83
engine_at_4c6f:
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    sar ecx, 4
    shl edx, cl
engine_at_4c83:
    movsx eax, word ptr [_globalpicnum]
    mov ebx, dword ptr [eax*4 + _waloff]
    mov eax, dword ptr [esp + 0xa0]
    add edx, ebx
    mov dword ptr [esp + eax*4 + 0x30], edx
    mov ecx, dword ptr [_globalhoriz]
    mov edx, dword ptr [esp + eax*4 + 0x50]
    sub edx, ecx
    mov esi, dword ptr [esp + eax*4 + 0x20]
    inc edx
    imul edx, esi
    mov ebp, dword ptr [_globalzd]
    add edx, ebp
    mov dword ptr [esp + eax*4 + 0x40], edx
    add edi, dword ptr [esp + 0x88]
engine_at_4cc5:
    inc dword ptr [esp + 0xa0]
engine_at_4ccc:
    cmp dword ptr [esp + 0xa0], 4
    {disp32} jl engine_at_4af1
    cmp dword ptr [esp + 0x8c], 0xf
    {disp32} je engine_at_516c
    mov eax, dword ptr [esp + 0x60]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4d04
    xor eax, eax
engine_at_4d04:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4d12
    lea eax, [edx - 1]
engine_at_4d12:
    mov edx, dword ptr [esp + 0x7c]
    shl eax, 8
    mov ebx, dword ptr [_globvis]
    add edx, eax
    mov eax, dword ptr [esp + 0x6c]
    mov dword ptr [esp + 0x60], edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4d3b
    xor eax, eax
engine_at_4d3b:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4d49
    lea eax, [edx - 1]
engine_at_4d49:
    mov edx, dword ptr [esp + 0x7c]
    shl eax, 8
    add edx, eax
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x6c], edx
    cmp eax, edx
    jne engine_at_4d79
    test byte ptr [esp + 0x8c], 9
    jne engine_at_4d79
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x64], eax
    mov dword ptr [esp + 0x68], eax
    {disp32} jmp engine_at_4de7
engine_at_4d79:
    mov eax, dword ptr [esp + 0x64]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4d95
    xor eax, eax
engine_at_4d95:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4da3
    lea eax, [edx - 1]
engine_at_4da3:
    mov edx, dword ptr [esp + 0x7c]
    shl eax, 8
    mov ebx, dword ptr [_globvis]
    add edx, eax
    mov eax, dword ptr [esp + 0x68]
    mov dword ptr [esp + 0x64], edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_4dcc
    xor eax, eax
engine_at_4dcc:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_4dda
    lea eax, [edx - 1]
engine_at_4dda:
    mov edx, dword ptr [esp + 0x7c]
    shl eax, 8
    add edx, eax
    mov dword ptr [esp + 0x68], edx
engine_at_4de7:
    mov edx, dword ptr [_ydimen]
    xor ebp, ebp
    xor ecx, ecx
    mov dword ptr [esp + 0x90], ebp
    mov dword ptr [esp + 0x94], edx
    mov dword ptr [esp + 0xa0], ebp
    jmp engine_at_4e72
engine_at_4e08:
    mov eax, esi
    shl eax, 2
    mov ebx, dword ptr [esp + eax + 0x50]
    cmp edx, ebx
    jle engine_at_4e17
    mov edx, ebx
engine_at_4e17:
    mov eax, dword ptr [esp + 0xa0]
    shl eax, 2
    mov esi, dword ptr [esp + 0x90]
    mov ebx, dword ptr [esp + eax + 0x50]
    cmp ebx, esi
    jle engine_at_4e37
    mov dword ptr [esp + 0x90], ebx
engine_at_4e37:
    mov eax, dword ptr [esp + 0xa0]
    shl eax, 2
    mov edi, dword ptr [esp + 0x94]
    mov ebx, dword ptr [esp + eax + 0x10]
    cmp ebx, edi
    jge engine_at_4e57
    mov dword ptr [esp + 0x94], ebx
engine_at_4e57:
    mov eax, dword ptr [esp + 0xa0]
    shl eax, 2
    mov ebp, dword ptr [esp + eax + 0x10]
    cmp ecx, ebp
    jge engine_at_4e6b
    mov ecx, ebp
engine_at_4e6b:
    inc dword ptr [esp + 0xa0]
engine_at_4e72:
    mov esi, dword ptr [esp + 0xa0]
    cmp esi, 4
    jl engine_at_4e08
    cmp dword ptr [esp + 0x8c], 0
    jg engine_at_4e9c
    mov eax, dword ptr [esp + 0x90]
    cmp eax, dword ptr [esp + 0x94]
    {disp32} jl engine_at_4f8b
engine_at_4e9c:
    xor edx, edx
    mov dword ptr [esp + 0xa0], edx
    {disp32} jmp engine_at_4f76
engine_at_4eaa:
    mov cl, byte ptr [esp + 0xa0]
    {noimm8s} mov eax, 1
    mov ebx, dword ptr [esp + 0x8c]
    shl eax, cl
    test eax, ebx
    {disp32} jne engine_at_4f6f
    mov eax, edx
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_4f07
    mov edx, dword ptr [esp + 0x98]
    mov ebx, dword ptr [_viewoffset]
    mov eax, dword ptr [esp + eax + 0x50]
    add edx, ebx
    mov eax, dword ptr [eax*4 + _ylookup]
    sar edx, 2
    mov ecx, dword ptr [esp + 0xa0]
    add eax, edx
    mov edx, dword ptr [_chainplace]
    add eax, ecx
    jmp engine_at_4f2b
engine_at_4f07:
    mov eax, dword ptr [esp + eax + 0x50]
    mov esi, dword ptr [esp + 0x98]
    mov eax, dword ptr [eax*4 + _ylookup]
    add eax, esi
    mov ebp, dword ptr [_frameplace]
    add eax, edx
    mov edx, dword ptr [_viewoffset]
    add eax, ebp
engine_at_4f2b:
    add edx, eax
    mov dword ptr [esp + 0x9c], edx
    mov eax, dword ptr [esp + 0xa0]
    movsx ecx, word ptr [_globalshiftval]
    mov esi, dword ptr [esp + eax*4 + 0x30]
    mov ebp, dword ptr [esp + eax*4 + 0x40]
    mov edx, dword ptr [esp + eax*4 + 0x10]
    mov edi, dword ptr [esp + eax*4 + 0x50]
    mov ebx, dword ptr [esp + eax*4 + 0x60]
    sub edx, edi
    mov eax, dword ptr [esp + eax*4 + 0x20]
    shl edx, 8
    mov edi, dword ptr [esp + 0x9c]
    add ecx, edx
    mov edx, ebp
    call mvlineasm1_
engine_at_4f6f:
    inc dword ptr [esp + 0xa0]
engine_at_4f76:
    mov edx, dword ptr [esp + 0xa0]
    cmp edx, 4
    {disp32} jl engine_at_4eaa
    {disp32} jmp engine_at_516c
engine_at_4f8b:
    xor eax, eax
    mov dword ptr [esp + 0xa0], eax
    {disp32} jmp engine_at_5035
engine_at_4f99:
    mov eax, ecx
    mov edi, dword ptr [_chainnumpages]
    shl eax, 2
    cmp edi, 2
    jl engine_at_4fc0
    mov eax, dword ptr [esp + eax + 0x50]
    mov eax, dword ptr [eax*4 + _ylookup]
    add eax, edx
    mov edx, dword ptr [_chainplace]
    add eax, ecx
    jmp engine_at_4fe4
engine_at_4fc0:
    mov eax, dword ptr [esp + eax + 0x50]
    mov ebp, dword ptr [esp + 0x98]
    mov eax, dword ptr [eax*4 + _ylookup]
    add eax, ebp
    mov ebx, dword ptr [_frameplace]
    add eax, ecx
    mov edx, dword ptr [_viewoffset]
    add eax, ebx
engine_at_4fe4:
    add edx, eax
    mov dword ptr [esp + 0x9c], edx
    mov ebp, dword ptr [esp + 0xa0]
    mov eax, dword ptr [esp + 0x90]
    inc ebp
    movsx ecx, word ptr [_globalshiftval]
    mov esi, dword ptr [esp + ebp*4 + 0x2c]
    mov edi, dword ptr [esp + ebp*4 + 0x4c]
    mov edx, dword ptr [esp + ebp*4 + 0x3c]
    sub eax, edi
    mov ebx, dword ptr [esp + ebp*4 + 0x5c]
    shl eax, 8
    mov edi, dword ptr [esp + 0x9c]
    add ecx, eax
    mov eax, dword ptr [esp + ebp*4 + 0x1c]
    mov dword ptr [esp + 0xa0], ebp
    call mvlineasm1_
    mov dword ptr [esp + ebp*4 + 0x3c], eax
engine_at_5035:
    mov edx, dword ptr [esp + 0x98]
    mov ebx, dword ptr [_viewoffset]
    add edx, ebx
    mov ecx, dword ptr [esp + 0xa0]
    sar edx, 2
    cmp ecx, 4
    {disp32} jl engine_at_4f99
    mov eax, dword ptr [esp + 0x94]
    mov esi, dword ptr [esp + 0x90]
    cmp eax, esi
    {disp32} jle engine_at_50fa
    mov eax, esi
    mov edi, dword ptr [_chainnumpages]
    shl eax, 2
    cmp edi, 2
    jl engine_at_5095
    mov ebx, dword ptr [eax + _ylookup + 4]
    mov eax, dword ptr [_chainplace]
    add edx, ebx
    add eax, edx
    mov dword ptr [esp + 0x9c], eax
    jmp engine_at_50b6
engine_at_5095:
    mov ebp, dword ptr [esp + 0x98]
    mov eax, dword ptr [eax + _ylookup + 4]
    mov edx, dword ptr [_frameplace]
    add eax, ebp
    add eax, edx
    lea edx, [ebx + eax]
    mov dword ptr [esp + 0x9c], edx
engine_at_50b6:
    mov eax, dword ptr [esp + 0x94]
    mov ecx, dword ptr [esp + 0x90]
    mov edi, dword ptr [esp + 0x9c]
    lea esi, [esp + 0x60]
    sub eax, ecx
    lea edx, [esp + 0x30]
    shl eax, 8
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} sub eax, 0x100
    lea ebx, [esp + 0x20]
    add ecx, eax
    lea eax, [esp + 0x40]
    call mvlineasm4_
    mov dword ptr [esp + 0x9c], eax
engine_at_50fa:
    xor esi, esi
    mov ebp, dword ptr [esp + 0x94]
    mov dword ptr [esp + 0xa0], esi
    jmp engine_at_5160
engine_at_510c:
    shl eax, 2
    mov ebx, dword ptr [esp + 0x94]
    cmp ebx, dword ptr [esp + eax + 0x10]
    jge engine_at_5159
    mov edi, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp + 0xa0]
    mov ebx, dword ptr [esp + eax + 0x10]
    mov esi, dword ptr [esp + eax + 0x30]
    sub ebx, ebp
    add edi, ecx
    shl ebx, 8
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} sub ebx, 0x100
    mov edx, dword ptr [esp + eax + 0x40]
    add ecx, ebx
    mov ebx, dword ptr [esp + eax + 0x60]
    mov eax, dword ptr [esp + eax + 0x20]
    call mvlineasm1_
engine_at_5159:
    inc dword ptr [esp + 0xa0]
engine_at_5160:
    mov eax, dword ptr [esp + 0xa0]
    cmp eax, 4
    jl engine_at_510c
engine_at_516c:
    mov eax, dword ptr [esp + 0x88]
    mov edx, dword ptr [esp + 0x98]
    shl eax, 2
    add edx, eax
    mov dword ptr [esp + 0x98], edx
    {disp32} jmp engine_at_4ac1
engine_at_518b:
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizx]
    dec eax
    and edx, eax
engine_at_519d:
    cmp dword ptr [esp + 0x80], 0
    jne engine_at_51bb
    movsx eax, word ptr [_globalpicnum]
    movsx eax, word ptr [eax*2 + _tilesizy]
    imul edx, eax
    jmp engine_at_51cf
engine_at_51bb:
    movsx eax, word ptr [_globalpicnum]
    xor ecx, ecx
    mov cl, byte ptr [eax + _picsiz]
    sar ecx, 4
    shl edx, cl
engine_at_51cf:
    movsx eax, word ptr [_globalpicnum]
    mov ecx, dword ptr [_globalhoriz]
    mov ebx, dword ptr [eax*4 + _waloff]
    mov eax, esi
    add edx, ebx
    sub eax, ecx
    mov ebx, ebp
    inc eax
    imul ebx, eax
    add ebx, dword ptr [_globalzd]
    mov eax, esi
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_5225
    mov ecx, dword ptr [esp + 0x98]
    add ecx, dword ptr [_viewoffset]
    sar ecx, 2
    mov eax, dword ptr [eax + _ylookup]
    add eax, ecx
    mov ecx, dword ptr [_chainplace]
    jmp engine_at_5240
engine_at_5225:
    mov ecx, dword ptr [esp + 0x98]
    mov eax, dword ptr [eax + _ylookup]
    add eax, ecx
    add eax, dword ptr [_frameplace]
    mov ecx, dword ptr [_viewoffset]
engine_at_5240:
    add ecx, eax
    mov dword ptr [esp + 0x9c], ecx
    movsx ecx, word ptr [_globalshiftval]
    sub edi, esi
    mov eax, ebp
    shl edi, 8
    mov esi, edx
    mov edx, ebx
    add ecx, edi
    mov edi, dword ptr [esp + 0x9c]
    mov ebx, dword ptr [esp + 0x78]
    call mvlineasm1_
engine_at_526d:
    mov eax, dword ptr [esp + 0x88]
    add dword ptr [esp + 0x98], eax
engine_at_527b:
    mov eax, dword ptr [esp + 0x98]
    cmp eax, dword ptr [esp + 8]
    {disp32} jg engine_at_53fa
    mov edx, dword ptr [esp + 0xbc]
    shl eax, 2
    add eax, edx
    cmp dword ptr [eax], 4
    jle engine_at_526d
    mov eax, dword ptr [esp + 0x98]
    add eax, dword ptr [_windowx1]
    movsx esi, word ptr [eax*2 + _startumost]
    mov eax, dword ptr [esp + 0x98]
    mov ebp, dword ptr [esp + 4]
    add eax, eax
    mov edi, dword ptr [_windowy1]
    add eax, ebp
    sub esi, edi
    movsx eax, word ptr [eax]
    cmp eax, esi
    jle engine_at_52d2
    mov esi, eax
engine_at_52d2:
    mov eax, dword ptr [esp + 0x98]
    add eax, dword ptr [_windowx1]
    movsx edx, word ptr [eax*2 + _startdmost]
    mov eax, dword ptr [esp + 0x98]
    mov ecx, dword ptr [esp]
    add eax, eax
    mov ebx, dword ptr [_windowy1]
    add eax, ecx
    sub edx, ebx
    movsx eax, word ptr [eax]
    cmp eax, edx
    jl engine_at_5306
    mov eax, edx
engine_at_5306:
    lea edi, [eax - 1]
    cmp edi, esi
    {disp32} jl engine_at_526d
    mov eax, dword ptr [esp + 0x98]
    mov ebp, dword ptr [esp + 0xbc]
    shl eax, 2
    add eax, ebp
    mov eax, dword ptr [eax]
    mov edx, eax
    test eax, eax
    jns engine_at_532e
    neg eax
engine_at_532e:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_5356
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_5361
engine_at_5356:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_5361:
    test edx, edx
    jns engine_at_5367
    neg eax
engine_at_5367:
    mov ebp, eax
    shl ebp, 2
    mov ebx, dword ptr [_globvis]
    mov eax, ebp
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_5386
    xor eax, eax
engine_at_5386:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_5394
    lea eax, [edx - 1]
engine_at_5394:
    imul ebp, dword ptr [_globalyscale]
    mov edx, dword ptr [_globalpal]
    shl eax, 8
    mov edx, dword ptr [edx*4 + _palookup]
    add edx, eax
    mov eax, dword ptr [esp + 0x98]
    mov ecx, dword ptr [esp + 0xc0]
    shl eax, 2
    add eax, ecx
    mov dword ptr [esp + 0x78], edx
    mov edx, dword ptr [eax]
    mov eax, dword ptr [_globalxpanning]
    sar edx, 6
    mov ebx, dword ptr [esp + 0x84]
    add edx, eax
    test ebx, ebx
    {disp32} jne engine_at_518b
    movsx eax, word ptr [_globalpicnum]
    movsx ebx, word ptr [eax*2 + _tilesizx]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    {disp32} jmp engine_at_519d
engine_at_53fa:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_543c
    mov dh, byte ptr [esp + 0xa8]
    xor eax, eax
    add dh, dh
    mov al, dh
    mov byte ptr [esp + 0xa8], dh
    cmp eax, 0x10
    jne engine_at_5424
    mov byte ptr [esp + 0xa8], 1
engine_at_5424:
    {noimm8s} mov edx, 0x3c5
    xor eax, eax
    mov ebp, dword ptr [esp + 0x70]
    mov al, byte ptr [esp + 0xa8]
    inc ebp
    out dx, al
    mov dword ptr [esp + 0x70], ebp
engine_at_543c:
    cmp dword ptr [esp + 0x88], 4
    jne engine_at_545a
    mov al, byte ptr [esp + 0xa8]
    cmp al, byte ptr [esp + 0xa4]
    {disp32} jne engine_at_4a67
engine_at_545a:
    call faketimerhandler_
engine_at_545f:
    {noimm8s} add esp, 0xac
    {disp32} jmp engine_at_1225a
transmaskwallscan_:
    push ebx
    push ecx
    push esi
    push ebp
    sub esp, 4
    push eax
    push edx
    cmp byte ptr [_translucloaded], 0
    jne engine_at_549e
    {noimm8s} push OFFSET FLAT:_lwall
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} push OFFSET FLAT:_swall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    mov eax, dword ptr [esp + 0xc]
    call maskwallscan_
    {disp32} jmp engine_at_55db
engine_at_549e:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx edx, word ptr [_globalpicnum]
    lea eax, [edx + edx]
    cmp word ptr [eax + _tilesizx], 0
    {disp32} jle engine_at_55db
    cmp word ptr [eax + _tilesizy], 0
    {disp32} jle engine_at_55db
    cmp dword ptr [edx*4 + _waloff], 0
    jne engine_at_54ee
    mov eax, edx
    call loadtile_
engine_at_54ee:
    mov eax, dword ptr [_globalorientation]
    {noimm8s} and eax, 0x100
    test eax, eax
    jle engine_at_5518
    mov ecx, dword ptr [_globalyscale]
    mov esi, dword ptr [_globalzd]
    neg ecx
    neg esi
    mov dword ptr [_globalyscale], ecx
    mov dword ptr [_globalzd], esi
engine_at_5518:
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_55e3
    mov ch, byte ptr [esp + 4]
    mov dl, byte ptr [_viewoffset]
    mov eax, dword ptr [esp]
    add ch, dl
    mov ebp, dword ptr [esp + 4]
    and ch, 3
    sub eax, ebp
    mov byte ptr [esp + 8], ch
    cmp eax, 4
    jge engine_at_5553
    mov al, byte ptr [esp]
    inc al
    add al, dl
    and al, 3
    mov byte ptr [esp + 8], al
engine_at_5553:
    mov esi, dword ptr [esp + 4]
    mov ebp, dword ptr [esp]
engine_at_555a:
    {noimm8s} mov eax, 1
    mov cl, ch
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    mov al, ch
    xor ah, ah
    and al, 3
    cwde
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    out dx, ax
    mov edx, esi
engine_at_557f:
    mov eax, dword ptr [_windowx1]
    add eax, edx
    mov bx, word ptr [eax*2 + _startumost]
    cmp bx, word ptr [eax*2 + _startdmost]
    jle engine_at_55a2
    cmp edx, dword ptr [esp]
    jg engine_at_55a2
    add edx, 4
    jmp engine_at_557f
engine_at_55a2:
    mov eax, dword ptr [esp]
    sub eax, 4
    cmp edx, eax
    jg engine_at_55b8
    mov eax, edx
    call transmaskvline2_
    add edx, 8
    jmp engine_at_55a2
engine_at_55b8:
    cmp edx, ebp
    jg engine_at_55c8
    mov eax, edx
    call transmaskvline_
    add edx, 4
    jmp engine_at_55b8
engine_at_55c8:
    inc ch
    mov bl, byte ptr [esp + 8]
    and ch, 3
    inc esi
    cmp ch, bl
    jne engine_at_555a
engine_at_55d6:
    call faketimerhandler_
engine_at_55db:
    add esp, 0xc
    pop ebp
    pop esi
    pop ecx
    pop ebx
    ret
engine_at_55e3:
    mov edx, dword ptr [esp + 4]
engine_at_55e7:
    mov eax, dword ptr [_windowx1]
    add eax, edx
    mov bx, word ptr [eax*2 + _startumost]
    cmp bx, word ptr [eax*2 + _startdmost]
    jle engine_at_5608
    cmp edx, dword ptr [esp]
    jg engine_at_5608
    inc edx
    jmp engine_at_55e7
engine_at_5608:
    mov eax, dword ptr [esp]
    dec eax
    cmp edx, eax
    jg engine_at_561c
    mov eax, edx
    call transmaskvline2_
    add edx, 2
    jmp engine_at_5608
engine_at_561c:
    mov ebx, dword ptr [esp]
engine_at_561f:
    cmp edx, ebx
    jg engine_at_55d6
    mov eax, edx
    call transmaskvline_
    inc edx
    jmp engine_at_561f
loadboard_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push edx
    mov ebp, ebx
    mov dword ptr [esp + 4], ecx
    xor edx, edx
    call kopen4load_
    movsx esi, ax
    mov dword ptr [esp + 8], eax
    cmp esi, -1
    jne engine_at_565f
    {noimm8s} mov ebx, 6
    mov eax, esi
    mov dword ptr [_mapversion], ebx
    {disp32} jmp engine_at_57b8
engine_at_565f:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_mapversion
    mov eax, esi
    call kread_
    cmp dword ptr [_mapversion], 6
    je engine_at_5683
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_57b8
engine_at_5683:
    call initspritelists_
    {noimm8s} mov ecx, 0x20
    {noimm8s} mov edi, OFFSET FLAT:_show2dsector
    xor eax, eax
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x80
    {noimm8s} mov edi, OFFSET FLAT:_show2dsprite
    {noimm8s} mov ebx, 4
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x100
    {noimm8s} mov edi, OFFSET FLAT:_show2dwall
    mov edx, dword ptr [esp]
    rep stosd dword ptr es:[edi], eax
    mov eax, esi
    call kread_
    {noimm8s} mov ebx, 4
    mov edx, ebp
    mov eax, esi
    call kread_
    {noimm8s} mov ebx, 4
    mov edx, dword ptr [esp + 4]
    mov eax, esi
    call kread_
    {noimm8s} mov ebx, 2
    mov edx, dword ptr [esp + 0x20]
    mov eax, esi
    call kread_
    {noimm8s} mov ebx, 2
    mov edx, dword ptr [esp + 0x24]
    mov eax, esi
    call kread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numsectors
    mov eax, esi
    call kread_
    movsx edx, word ptr [_numsectors]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, esi
    add ebx, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    call kread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numwalls
    mov eax, esi
    call kread_
    {noimm8s} mov edx, OFFSET FLAT:_wall
    movsx ebx, word ptr [_numwalls]
    mov eax, esi
    shl ebx, 5
    call kread_
    {noimm8s} mov ebx, 2
    lea edx, [esp + 0xc]
    mov eax, esi
    call kread_
    movsx ebx, word ptr [esp + 0xc]
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    mov eax, esi
    call kread_
    xor ebx, ebx
    jmp engine_at_5794
engine_at_577a:
    movsx eax, bx
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    movsx eax, word ptr [eax + _sprite + 33]
    inc ebx
    call insertsprite_
engine_at_5794:
    cmp bx, word ptr [esp + 0xc]
    jl engine_at_577a
    mov eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x24]
    {disp8} mov edx, dword ptr [ebp]
    mov eax, dword ptr [eax]
    call updatesector_
    movsx eax, word ptr [esp + 8]
    call kclose_
    xor eax, eax
engine_at_57b8:
    add esp, 0x10
    {disp32} jmp engine_at_1225a
saveboard_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov ebp, edx
    mov dword ptr [esp], ebx
    mov edi, ecx
    {noimm8s} push 0x80
    {noimm8s} push 0x261
    push eax
    call open_
    add esp, 0xc
    movsx ecx, ax
    mov esi, eax
    cmp ecx, -1
    jne engine_at_57f1
    mov eax, ecx
    {disp32} jmp engine_at_5934
engine_at_57f1:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_mapversion
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    mov edx, ebp
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    mov edx, dword ptr [esp]
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 4
    mov edx, edi
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    mov edx, dword ptr [esp + 0x18]
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    mov edx, dword ptr [esp + 0x1c]
    mov eax, ecx
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numsectors
    mov eax, ecx
    call write_
    movsx edx, word ptr [_numsectors]
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    shl ebx, 2
    mov eax, ecx
    add ebx, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    call write_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:_numwalls
    mov eax, ecx
    call write_
    {noimm8s} mov edx, OFFSET FLAT:_wall
    movsx ebx, word ptr [_numwalls]
    mov eax, ecx
    shl ebx, 5
    call write_
    xor edx, edx
    xor edi, edi
    mov dword ptr [esp + 4], edx
    jmp engine_at_58d0
engine_at_58ae:
    mov ax, word ptr [eax*2 + _headspritestat]
engine_at_58b6:
    cwde
    cmp eax, -1
    je engine_at_58cf
    mov ebx, dword ptr [esp + 4]
    inc ebx
    mov ax, word ptr [eax*2 + _nextspritestat]
    mov dword ptr [esp + 4], ebx
    jmp engine_at_58b6
engine_at_58cf:
    inc edi
engine_at_58d0:
    movsx eax, di
    {noimm8s} cmp eax, 0x400
    jl engine_at_58ae
    {noimm8s} mov ebx, 2
    lea edx, [esp + 4]
    movsx eax, si
    call write_
    xor edi, edi
    jmp engine_at_5920
engine_at_58ef:
    mov ax, word ptr [eax*2 + _headspritestat]
engine_at_58f7:
    movsx ecx, ax
    cmp ecx, -1
    je engine_at_591f
    imul edx, ecx, 0x2b
    {noimm8s} mov ebx, 0x2b
    movsx eax, si
    {noimm8s} add edx, OFFSET FLAT:_sprite
    call write_
    mov ax, word ptr [ecx*2 + _nextspritestat]
    jmp engine_at_58f7
engine_at_591f:
    inc edi
engine_at_5920:
    movsx eax, di
    {noimm8s} cmp eax, 0x400
    jl engine_at_58ef
    movsx eax, si
    call close_
    xor eax, eax
engine_at_5934:
    add esp, 8
    {disp32} jmp engine_at_1225a
loadtables_:
    push ebx
    push ecx
    push edx
    cmp byte ptr [_tablesloaded], 0
    {disp32} jne engine_at_5a10
    call initksqrt_
    {noimm8s} mov edx, 0x7fffffff
    {noimm8s} mov ebx, 1
    mov dword ptr [_reciptable], edx
    jmp engine_at_5977
engine_at_5963:
    {noimm8s} mov eax, 0x40000000
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    inc ebx
    mov dword ptr [ebx*4 + _ry1 + 8188], eax
engine_at_5977:
    {noimm8s} cmp ebx, 0x400
    jl engine_at_5963
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 15004
    xor edx, edx
    call kopen4load_
    mov ecx, eax
    cmp eax, -1
    je engine_at_5a09
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_sintable
    call kread_
    {noimm8s} mov ebx, 1
    {noimm8s} mov edx, 0x1000
    mov eax, ecx
    call klseek_
    {noimm8s} mov ebx, 0x280
    {noimm8s} mov edx, OFFSET FLAT:_radarang
    mov eax, ecx
    call kread_
    {noimm8s} mov edx, 0x4000
    {noimm8s} mov ebx, 0x400
    mov eax, ecx
    mov word ptr [_radarang + 640], dx
    {noimm8s} mov edx, OFFSET FLAT:_textfont
    call kread_
    {noimm8s} mov ebx, 0x400
    {noimm8s} mov edx, OFFSET FLAT:_smalltextfont
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 0x400
    {noimm8s} mov edx, OFFSET FLAT:_britable
    mov eax, ecx
    call kread_
    mov eax, ecx
    call kclose_
engine_at_5a09:
    mov byte ptr [_tablesloaded], 1
engine_at_5a10:
    pop edx
    pop ecx
    pop ebx
    ret
loadpalette_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    cmp byte ptr [_paletteloaded], 0
    {disp32} jne engine_at_6309
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 15015
    xor edx, edx
    call kopen4load_
    mov edi, eax
    cmp eax, -1
    {disp32} je engine_at_5c05
    call kfilelength_
    {noimm8s} sub eax, 0x300
    sar eax, 7
    mov word ptr [_numpalookups], ax
    xor ah, ah
    and al, 1
    cwde
    test eax, eax
    {disp32} jle engine_at_5ae3
    movsx eax, word ptr [_numpalookups]
    {noimm8s} sub eax, 0xff
    sar eax, 1
    mov dl, byte ptr [_translucloaded]
    mov word ptr [_numpalookups], ax
    test dl, dl
    jne engine_at_5aea
    {noimm8s} mov eax, 0x10000
    call _nmalloc_
    mov dword ptr [_transluc], eax
    test eax, eax
    je engine_at_5a9e
    mov bl, 1
    call fixtransluscence_
    mov byte ptr [_translucloaded], bl
    jmp engine_at_5aea
engine_at_5a9e:
    mov edx, dword ptr [_cachesize]
    {noimm8s} cmp edx, 0x40000
    jl engine_at_5aea
    lea ebx, [edx - 0x10000]
    mov eax, dword ptr [_pic]
    mov edx, ebx
    mov dword ptr [_cachesize], ebx
    call initcache_
    mov eax, dword ptr [_pic]
    add eax, dword ptr [_cachesize]
    mov dh, 1
    mov dword ptr [_transluc], eax
    call fixtransluscence_
    mov byte ptr [_translucloaded], dh
    jmp engine_at_5aea
engine_at_5ae3:
    sar word ptr [_numpalookups], 1
engine_at_5aea:
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_palette
    mov eax, edi
    call kread_
    movsx eax, word ptr [_numpalookups]
    shl eax, 8
    call _nmalloc_
    mov dword ptr [_palookup], eax
    test eax, eax
    jne engine_at_5b49
    movsx eax, word ptr [_numpalookups]
    mov esi, dword ptr [_cachesize]
    shl eax, 8
    sub esi, eax
    mov eax, dword ptr [_pic]
    mov edx, esi
    mov dword ptr [_cachesize], esi
    call initcache_
    mov eax, dword ptr [_pic]
    mov ebp, dword ptr [_cachesize]
    add eax, ebp
    mov dword ptr [_palookup], eax
engine_at_5b49:
    xor eax, eax
    mov dword ptr [_globalpal], eax
    mov eax, dword ptr [_palookup]
    mov dword ptr [_globalpalwritten], eax
    call setpalookupaddress_
    movsx ebx, word ptr [_numpalookups]
    mov edx, dword ptr [_globalpal]
    mov eax, edi
    shl ebx, 8
    mov edx, dword ptr [edx*4 + _palookup]
    call kread_
    xor eax, eax
    mov al, byte ptr [_translucloaded]
    cmp eax, 1
    {disp32} jne engine_at_5bfe
    xor ecx, ecx
    jmp engine_at_5bd9
engine_at_5b91:
    mov eax, ecx
    shl eax, 8
    {noimm8s} mov ebx, 0xff
    add eax, ecx
    mov edx, dword ptr [_transluc]
    inc eax
    sub ebx, ecx
    add edx, eax
    mov eax, edi
    call kread_
    lea eax, [ecx + 1]
    jmp engine_at_5bd1
engine_at_5bb4:
    mov edx, dword ptr [_transluc]
    mov esi, ecx
    mov ebx, eax
    shl esi, 8
    shl ebx, 8
    add esi, eax
    add ebx, ecx
    add esi, edx
    add edx, ebx
    mov bl, byte ptr [esi]
    inc eax
    mov byte ptr [edx], bl
engine_at_5bd1:
    {noimm8s} cmp eax, 0x100
    jl engine_at_5bb4
    inc ecx
engine_at_5bd9:
    {noimm8s} cmp ecx, 0xff
    jl engine_at_5b91
    xor ecx, ecx
    jmp engine_at_5bf6
engine_at_5be5:
    mov eax, ecx
    shl eax, 8
    mov edx, dword ptr [_transluc]
    add eax, ecx
    mov byte ptr [edx + eax], cl
    inc ecx
engine_at_5bf6:
    {noimm8s} cmp ecx, 0x100
    jl engine_at_5be5
engine_at_5bfe:
    mov eax, edi
    call kclose_
engine_at_5c05:
    mov byte ptr [_paletteloaded], 1
    {disp32} jmp engine_at_6309
setgamemode_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    {disp32} je engine_at_6309
    mov ebx, dword ptr [_ooption0]
    cmp ebx, 5
    je engine_at_5c37
    cmp ebx, 6
    jne engine_at_5c59
engine_at_5c37:
    {noimm8s} mov eax, 0x13
    int 0x10
    cmp dword ptr [_ooption0], 5
    jne engine_at_5c4c
    call stereoinit_
engine_at_5c4c:
    xor edi, edi
    mov dword ptr [_stereopage], edi
    {disp32} jmp engine_at_5e76
engine_at_5c59:
    cmp byte ptr [_vidoption], 0
    jne engine_at_5cbc
    {noimm8s} mov eax, 0x13
    int 0x10
    mov edx, dword ptr [_ydim]
    mov eax, dword ptr [_xdim]
    call setxmode_
    test eax, eax
    jge engine_at_5ca6
    {noimm8s} mov eax, 3
    int 0x10
    mov esi, dword ptr [_ydim]
    push esi
    mov edi, dword ptr [_xdim]
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 15027
    call printf_
    add esp, 0xc
    xor eax, eax
    call exit_
engine_at_5ca6:
    {noimm8s} mov ebp, 0xa0000
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0x3c4
    mov dword ptr [_chainplace], ebp
    out dx, al
engine_at_5cbc:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 1
    {disp32} jne engine_at_5deb
    {noimm8s} cmp dword ptr [_xdim], 0x140
    jne engine_at_5ceb
    {noimm8s} cmp dword ptr [_ydim], 0xc8
    jne engine_at_5ceb
    {noimm8s} mov eax, 0x13
    int 0x10
engine_at_5ceb:
    mov ebx, dword ptr [_xdim]
    {noimm8s} mov eax, 1
    {noimm8s} cmp ebx, 0x280
    jne engine_at_5d14
    {noimm8s} cmp dword ptr [_ydim], 0x190
    jne engine_at_5d14
    {noimm8s} mov eax, 0x100
    call setvesamode_
engine_at_5d14:
    {noimm8s} cmp dword ptr [_xdim], 0x280
    jne engine_at_5d36
    {noimm8s} cmp dword ptr [_ydim], 0x1e0
    jne engine_at_5d36
    {noimm8s} mov eax, 0x101
    call setvesamode_
engine_at_5d36:
    {noimm8s} cmp dword ptr [_xdim], 0x320
    jne engine_at_5d58
    {noimm8s} cmp dword ptr [_ydim], 0x258
    jne engine_at_5d58
    {noimm8s} mov eax, 0x103
    call setvesamode_
engine_at_5d58:
    {noimm8s} cmp dword ptr [_xdim], 0x400
    jne engine_at_5d7a
    {noimm8s} cmp dword ptr [_ydim], 0x300
    jne engine_at_5d7a
    {noimm8s} mov eax, 0x105
    call setvesamode_
engine_at_5d7a:
    {noimm8s} cmp dword ptr [_xdim], 0x500
    jne engine_at_5d9c
    {noimm8s} cmp dword ptr [_ydim], 0x400
    jne engine_at_5d9c
    {noimm8s} mov eax, 0x107
    call setvesamode_
engine_at_5d9c:
    {noimm8s} cmp dword ptr [_xdim], 0x640
    jne engine_at_5dbe
    {noimm8s} cmp dword ptr [_ydim], 0x4b0
    jne engine_at_5dbe
    {noimm8s} mov eax, 0x120
    call setvesamode_
engine_at_5dbe:
    test eax, eax
    jge engine_at_5deb
    {noimm8s} mov eax, 3
    int 0x10
    mov ebx, dword ptr [_ydim]
    push ebx
    mov ecx, dword ptr [_xdim]
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 15065
    call printf_
    add esp, 0xc
    xor eax, eax
    call exit_
engine_at_5deb:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jne engine_at_5dfe
    {noimm8s} mov eax, 0x13
    int 0x10
engine_at_5dfe:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_5e41
    {noimm8s} mov eax, 0x13
    {noimm8s} mov edx, 0x3ce
    int 0x10
    {noimm8s} mov eax, 0x50f
    out dx, ax
    {noimm8s} mov eax, 0x8529
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x4806
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x2f
    {noimm8s} mov edx, 0x3d4
    out dx, ax
engine_at_5e41:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_5e76
    {noimm8s} mov eax, 0x13
    {noimm8s} mov edx, 0x3d4
    int 0x10
    {noimm8s} mov eax, 0x4838
    out dx, ax
    {noimm8s} mov eax, 0xa539
    out dx, ax
    {noimm8s} mov eax, 0x31
    out dx, al
    {noimm8s} mov edx, 0x3d5
    in al, dx
    or al, 9
    out dx, al
engine_at_5e76:
    xor eax, eax
    call clearallviews_
    xor eax, eax
    mov al, byte ptr [_curbrightness]
    {noimm8s} mov ebp, 0xc8
    call setbrightness_
    mov dword ptr [_qsetmode], ebp
    {disp32} jmp engine_at_6309
hline_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    mov edi, edx
    mov ebp, dword ptr [edx*4 + _lastx]
    cmp ebp, eax
    {disp32} jg engine_at_60e3
    mov ebx, dword ptr [_globalhoriz]
    mov eax, edx
    mov ecx, dword ptr [_horizycent]
    sub eax, ebx
    mov ebx, dword ptr [_horizlookup2]
    add eax, ecx
    mov ebx, dword ptr [ebx + eax*4]
    mov eax, dword ptr [_globalzd]
    imul ebx
    shrd eax, edx, 0xa
    mov ecx, eax
    mov eax, dword ptr [_globalx1]
    imul eax, ebp
    mov esi, dword ptr [_globaly1]
    mov ebx, ecx
    add eax, esi
    imul ebx
    shrd eax, edx, 8
    mov ebx, dword ptr [_globalxpanning]
    add ebx, eax
    mov eax, dword ptr [_globaly2]
    imul eax, ebp
    mov edx, dword ptr [_globalx2]
    mov dword ptr [esp + 0x18], ebx
    mov ebx, ecx
    add eax, edx
    imul ebx
    shrd eax, edx, 8
    mov ebx, dword ptr [_globalypanning]
    add ebx, eax
    mov eax, dword ptr [_globalx1]
    mov dword ptr [esp + 0x1c], ebx
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 8
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [_globaly2]
    imul ebx
    shrd eax, edx, 8
    mov dword ptr [_asm2], eax
    mov eax, ecx
    mov ebx, dword ptr [_globvis]
    test eax, eax
    jns engine_at_5f53
    neg eax
engine_at_5f53:
    imul ebx
    shrd eax, edx, 0x1a
    mov ebx, dword ptr [_globalshade]
    add ebx, eax
    mov dword ptr [esp + 0x14], ebx
    test ebx, ebx
    jge engine_at_5f6f
    xor ecx, ecx
    mov dword ptr [esp + 0x14], ecx
engine_at_5f6f:
    mov esi, dword ptr [esp + 0x14]
    movsx eax, word ptr [_numpalookups]
    cmp eax, esi
    jg engine_at_5f83
    dec eax
    mov dword ptr [esp + 0x14], eax
engine_at_5f83:
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_60ab
    mov eax, dword ptr [_asm1]
    mov dword ptr [esp + 8], eax
    shl eax, 2
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [_asm2]
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0xc], eax
    shl eax, 2
    inc ebx
    mov dword ptr [_asm2], eax
    lea eax, [ebp + 4]
    cmp ebx, eax
    jge engine_at_5fbf
    mov eax, ebx
engine_at_5fbf:
    mov ebx, dword ptr [_chainplace]
    mov ecx, dword ptr [edi*4 + _ylookup]
    add ecx, ebx
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 0x10], ecx
    cmp ebp, eax
    jge engine_at_603b
    mov ecx, dword ptr [_viewoffset]
    add ecx, ebp
    {noimm8s} mov eax, 1
    and ecx, 3
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    mov eax, dword ptr [_viewoffset]
    add eax, ebp
    mov edi, dword ptr [esp + 0x10]
    sar eax, 2
    mov esi, dword ptr [esp + 0x18]
    add edi, eax
    mov eax, dword ptr [esp]
    xor ebx, ebx
    sub eax, ebp
    mov edx, dword ptr [esp + 0x1c]
    sar eax, 2
    mov ecx, dword ptr [esp + 0x14]
    inc eax
    call hlineasm64_
    mov eax, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0x18]
    mov esi, dword ptr [esp + 0x1c]
    add ecx, eax
    mov eax, dword ptr [esp + 0xc]
    inc ebp
    add esi, eax
    mov dword ptr [esp + 0x18], ecx
    mov dword ptr [esp + 0x1c], esi
engine_at_603b:
    cmp ebp, dword ptr [esp + 4]
    {disp32} jge engine_at_60e3
    mov ecx, dword ptr [_viewoffset]
    add ecx, ebp
    {noimm8s} mov eax, 1
    and ecx, 3
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    mov eax, dword ptr [_viewoffset]
    add eax, ebp
    mov edi, dword ptr [esp + 0x10]
    sar eax, 2
    mov esi, dword ptr [esp + 0x18]
    add edi, eax
    mov eax, dword ptr [esp]
    {noimm8s} mov ebx, 0xffffffff
    sub eax, ebp
    mov edx, dword ptr [esp + 0x1c]
    sar eax, 2
    mov ecx, dword ptr [esp + 0x14]
    inc eax
    call hlineasm64_
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [esp + 0x18]
    mov ebx, dword ptr [esp + 0x1c]
    add edx, eax
    mov eax, dword ptr [esp + 0xc]
    inc ebp
    add ebx, eax
    mov dword ptr [esp + 0x18], edx
    mov dword ptr [esp + 0x1c], ebx
    jmp engine_at_603b
engine_at_60ab:
    mov esi, dword ptr [esp + 0x18]
    mov ecx, dword ptr [esp + 0x14]
    mov eax, dword ptr [edi*4 + _ylookup]
    mov edx, dword ptr [_frameplace]
    add eax, ebp
    mov ebx, dword ptr [_viewoffset]
    add eax, edx
    mov edx, dword ptr [esp + 0x1c]
    add ebx, eax
    mov eax, dword ptr [esp]
    mov dword ptr [esp + 0x10], ebx
    mov edi, ebx
    sub eax, ebp
    xor ebx, ebx
    inc eax
    call hlineasm64_
engine_at_60e3:
    add esp, 0x20
    {disp32} jmp engine_at_0d15
transmaskvline_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov esi, eax
    test eax, eax
    {disp32} jl engine_at_6306
    cmp eax, dword ptr [_xdimen]
    {disp32} jge engine_at_6306
    cmp dword ptr [eax*4 + _swall], 4
    {disp32} jle engine_at_6306
    mov eax, dword ptr [_windowx1]
    add eax, esi
    mov ecx, dword ptr [_windowy1]
    movsx edx, word ptr [eax*2 + _startumost]
    mov eax, esi
    sub edx, ecx
    movsx eax, word ptr [eax*2 + _uwall]
    cmp eax, edx
    jg engine_at_613f
    mov eax, edx
engine_at_613f:
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [_windowx1]
    add eax, esi
    mov edi, dword ptr [_windowy1]
    movsx edx, word ptr [eax*2 + _startdmost]
    movsx eax, word ptr [esi*2 + _dwall]
    sub edx, edi
    cmp eax, edx
    jl engine_at_6168
    mov eax, edx
engine_at_6168:
    mov edi, eax
    mov edx, dword ptr [esp + 0x10]
    dec edi
    cmp di, dx
    {disp32} jl engine_at_6306
    mov eax, dword ptr [esi*4 + _swall]
    mov edx, eax
    test eax, eax
    jns engine_at_6187
    neg eax
engine_at_6187:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_61af
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_61ba
engine_at_61af:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_61ba:
    test edx, edx
    jns engine_at_61c0
    neg eax
engine_at_61c0:
    mov ebp, eax
    shl ebp, 2
    mov ebx, dword ptr [_globvis]
    mov eax, ebp
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_61df
    xor eax, eax
engine_at_61df:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_61ed
    lea eax, [edx - 1]
engine_at_61ed:
    imul ebp, dword ptr [_globalyscale]
    mov edx, dword ptr [_globalpal]
    shl eax, 8
    mov ebx, dword ptr [edx*4 + _palookup]
    add ebx, eax
    movsx eax, word ptr [esp + 0x10]
    mov edx, dword ptr [_globalhoriz]
    mov dword ptr [esp + 0xc], eax
    sub eax, edx
    inc eax
    imul eax, ebp
    mov edx, dword ptr [_globalzd]
    add edx, eax
    mov ecx, dword ptr [_globalxpanning]
    mov dword ptr [esp + 8], edx
    mov edx, dword ptr [esi*4 + _lwall]
    movsx eax, word ptr [_globalpicnum]
    sar edx, 6
    mov dword ptr [esp], eax
    add edx, ecx
    mov ecx, eax
    movsx eax, word ptr [eax*2 + _tilesizx]
    mov dword ptr [esp + 4], eax
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp + 4]
    movsx ecx, word ptr [ecx*2 + _tilesizy]
    imul edx, ecx
    mov eax, dword ptr [esp]
    mov ecx, dword ptr [eax*4 + _waloff]
    mov eax, dword ptr [esp + 0xc]
    add edx, ecx
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_629c
    add esi, dword ptr [_viewoffset]
    mov eax, dword ptr [eax + _ylookup]
    sar esi, 2
    add eax, esi
    add eax, dword ptr [_chainplace]
    jmp engine_at_62b1
engine_at_629c:
    mov ecx, dword ptr [eax + _ylookup]
    mov eax, dword ptr [_frameplace]
    add esi, ecx
    add eax, esi
    add eax, dword ptr [_viewoffset]
engine_at_62b1:
    cmp byte ptr [_translucloaded], 0
    jne engine_at_62e1
    movsx esi, word ptr [esp + 0x10]
    movsx ecx, di
    mov edi, eax
    sub ecx, esi
    movsx esi, word ptr [_globalshiftval]
    shl ecx, 8
    mov eax, ebp
    add ecx, esi
    mov esi, edx
    mov edx, dword ptr [esp + 8]
    call mvlineasm1_
    jmp engine_at_6306
engine_at_62e1:
    movsx esi, word ptr [esp + 0x10]
    movsx ecx, di
    mov edi, eax
    sub ecx, esi
    movsx esi, word ptr [_globalshiftval]
    shl ecx, 8
    mov eax, ebp
    add ecx, esi
    mov esi, edx
    mov edx, dword ptr [esp + 8]
    call tvlineasm1_
engine_at_6306:
    add esp, 0x14
engine_at_6309:
    pop ebp
engine_at_630a:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
transmaskvline2_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x3c
    mov ebp, eax
    test eax, eax
    {disp32} jl engine_at_68e5
    mov edx, dword ptr [_xdimen]
    cmp eax, edx
    {disp32} jge engine_at_68e5
    shl eax, 2
    cmp dword ptr [eax + _swall], 4
    {disp32} jle engine_at_68e5
    cmp dword ptr [eax + _swall + 4], 4
    {disp32} jle engine_at_68e5
    lea eax, [edx - 1]
    cmp ebp, eax
    jne engine_at_635f
engine_at_6355:
    call transmaskvline_
    {disp32} jmp engine_at_68e5
engine_at_635f:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_6372
    {noimm8s} mov dword ptr [esp + 0x2c], 4
    jmp engine_at_637a
engine_at_6372:
    {noimm8s} mov dword ptr [esp + 0x2c], 1
engine_at_637a:
    mov eax, dword ptr [_windowx1]
    add eax, ebp
    mov ebx, dword ptr [_windowy1]
    movsx edx, word ptr [eax*2 + _startumost]
    movsx eax, word ptr [ebp*2 + _uwall]
    sub edx, ebx
    cmp eax, edx
    jle engine_at_639f
    mov edx, eax
engine_at_639f:
    mov eax, dword ptr [_windowx1]
    add eax, ebp
    mov ecx, dword ptr [_windowy1]
    mov edi, edx
    movsx edx, word ptr [eax*2 + _startdmost]
    movsx eax, word ptr [ebp*2 + _dwall]
    sub edx, ecx
    cmp eax, edx
    jl engine_at_63c6
    mov eax, edx
engine_at_63c6:
    lea edx, [eax - 1]
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 0x38], edx
    add eax, ebp
    cmp dx, di
    {disp32} jl engine_at_6355
    mov edx, dword ptr [_windowx1]
    mov esi, dword ptr [esp + 0x2c]
    add edx, ebp
    add edx, esi
    mov ebx, dword ptr [_windowy1]
    movsx edx, word ptr [edx*2 + _startumost]
    movsx eax, word ptr [eax*2 + _uwall]
    sub edx, ebx
    cmp eax, edx
    jg engine_at_6408
    mov eax, edx
engine_at_6408:
    mov esi, eax
    mov eax, dword ptr [_windowx1]
    mov ecx, dword ptr [esp + 0x2c]
    add eax, ebp
    add eax, ecx
    mov edx, dword ptr [_windowy1]
    movsx eax, word ptr [eax*2 + _startdmost]
    sub eax, edx
    lea edx, [ecx + ebp]
    movsx edx, word ptr [edx*2 + _dwall]
    cmp edx, eax
    jge engine_at_6438
    mov eax, edx
engine_at_6438:
    dec eax
    mov dword ptr [esp + 0x34], eax
    cmp ax, si
    jge engine_at_6449
    mov eax, ebp
    {disp32} jmp engine_at_6355
engine_at_6449:
    mov eax, dword ptr [ebp*4 + _swall]
    mov edx, eax
    test eax, eax
    jns engine_at_6458
    neg eax
engine_at_6458:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_6480
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_648b
engine_at_6480:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_648b:
    test edx, edx
    jns engine_at_6491
    neg eax
engine_at_6491:
    shl eax, 2
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 0x2c]
    add eax, ebp
    mov eax, dword ptr [eax*4 + _swall]
    mov edx, eax
    test eax, eax
    jns engine_at_64ad
    neg eax
engine_at_64ad:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_64d5
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_64e0
engine_at_64d5:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_64e0:
    test edx, edx
    jns engine_at_64e6
    neg eax
engine_at_64e6:
    shl eax, 2
    mov ebx, dword ptr [_globvis]
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp + 0x28]
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_6509
    xor eax, eax
engine_at_6509:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_6517
    lea eax, [edx - 1]
engine_at_6517:
    mov edx, dword ptr [_globalpal]
    shl eax, 8
    mov edx, dword ptr [edx*4 + _palookup]
    mov ebx, dword ptr [_globvis]
    add edx, eax
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [esp + 0x14], edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalshade]
    test eax, eax
    jge engine_at_6549
    xor eax, eax
engine_at_6549:
    movsx edx, word ptr [_numpalookups]
    cmp eax, edx
    jl engine_at_6557
    lea eax, [edx - 1]
engine_at_6557:
    mov edx, dword ptr [_globalpal]
    shl eax, 8
    mov edx, dword ptr [edx*4 + _palookup]
    mov ebx, dword ptr [esp + 0x14]
    add edx, eax
    movsx eax, word ptr [_globalshiftval]
    mov ecx, edx
    mov dword ptr [esp + 8], edx
    call setuptvlineasm2_
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [_globalyscale]
    imul eax, edx
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 0x30]
    imul eax, edx
    mov ecx, dword ptr [_globalhoriz]
    mov dword ptr [esp + 0x30], eax
    movsx eax, di
    sub eax, ecx
    mov edx, dword ptr [esp + 0x28]
    inc eax
    imul eax, edx
    mov edx, dword ptr [_globalzd]
    add edx, eax
    movsx eax, si
    sub eax, ecx
    mov ecx, dword ptr [esp + 0x30]
    inc eax
    imul eax, ecx
    mov dword ptr [esp + 0x18], edx
    mov edx, dword ptr [_globalzd]
    add edx, eax
    mov dword ptr [esp + 0x1c], edx
    mov edx, dword ptr [ebp*4 + _lwall]
    mov eax, dword ptr [_globalxpanning]
    sar edx, 6
    movsx ecx, word ptr [_globalpicnum]
    add edx, eax
    movsx eax, word ptr [ecx*2 + _tilesizx]
    mov dword ptr [esp], eax
    mov eax, edx
    sar edx, 0x1f
    idiv dword ptr [esp]
    movsx eax, word ptr [ecx*2 + _tilesizy]
    imul edx, eax
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [ecx*4 + _waloff]
    add eax, edx
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x2c]
    add eax, ebp
    mov ebx, ecx
    mov edx, dword ptr [eax*4 + _lwall]
    mov ecx, dword ptr [_globalxpanning]
    sar edx, 6
    add edx, ecx
    mov ecx, dword ptr [esp]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    imul edx, dword ptr [esp + 4]
    mov eax, dword ptr [ebx*4 + _waloff]
    add eax, edx
    mov dword ptr [esp + 0x10], eax
    cmp di, si
    jle engine_at_6659
    mov eax, edi
    jmp engine_at_665b
engine_at_6659:
    mov eax, esi
engine_at_665b:
    cwde
    mov edx, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x38]
    cmp ax, dx
    jl engine_at_666f
    mov eax, edx
engine_at_666f:
    cwde
    mov dword ptr [esp + 0x20], eax
    cmp di, si
    {disp32} je engine_at_6778
    mov edx, dword ptr [_viewoffset]
    mov ebx, dword ptr [esp + 0x24]
    add edx, ebp
    movsx eax, di
    sar edx, 2
    cmp eax, ebx
    jge engine_at_6705
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_66b3
    mov eax, dword ptr [eax + _ylookup]
    mov ebx, dword ptr [_chainplace]
    add eax, edx
    add eax, ebx
    jmp engine_at_66cb
engine_at_66b3:
    mov eax, dword ptr [eax + _ylookup]
    mov esi, dword ptr [_frameplace]
    add eax, ebp
    mov edx, dword ptr [_viewoffset]
    add eax, esi
    add eax, edx
engine_at_66cb:
    mov ebx, dword ptr [esp + 0x24]
    movsx edx, di
    mov esi, dword ptr [esp + 0xc]
    sub ebx, edx
    movsx ecx, word ptr [_globalshiftval]
    mov edx, ebx
    mov edi, eax
    shl edx, 8
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} sub edx, 0x100
    mov ebx, dword ptr [esp + 0x14]
    add ecx, edx
    mov edx, dword ptr [esp + 0x18]
    call tvlineasm1_
    mov dword ptr [esp + 0x18], eax
    jmp engine_at_6778
engine_at_6705:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_6724
    movsx eax, si
    mov eax, dword ptr [eax*4 + _ylookup]
    mov ebx, dword ptr [_chainplace]
    add eax, edx
    add eax, ebx
    jmp engine_at_6740
engine_at_6724:
    movsx eax, si
    mov eax, dword ptr [eax*4 + _ylookup]
    mov edi, dword ptr [_frameplace]
    add eax, ebp
    mov edx, dword ptr [_viewoffset]
    add eax, edi
    add eax, edx
engine_at_6740:
    lea edi, [eax + 1]
    mov edx, dword ptr [esp + 0x24]
    movsx eax, si
    sub edx, eax
    mov ebx, dword ptr [esp + 8]
    mov eax, edx
    movsx ecx, word ptr [_globalshiftval]
    shl eax, 8
    mov esi, dword ptr [esp + 0x10]
    {noimm8s} sub eax, 0x100
    mov edx, dword ptr [esp + 0x1c]
    add ecx, eax
    mov eax, dword ptr [esp + 0x30]
    call tvlineasm1_
    mov dword ptr [esp + 0x1c], eax
engine_at_6778:
    mov eax, dword ptr [esp + 0x20]
    mov ecx, dword ptr [esp + 0x24]
    cmp eax, ecx
    {disp32} jle engine_at_681e
    mov eax, ecx
    mov esi, dword ptr [_chainnumpages]
    shl eax, 2
    cmp esi, 2
    jl engine_at_67b5
    mov edx, dword ptr [_viewoffset]
    add edx, ebp
    mov eax, dword ptr [eax + _ylookup]
    sar edx, 2
    mov ebx, dword ptr [_chainplace]
    add eax, edx
    add eax, ebx
    jmp engine_at_67cd
engine_at_67b5:
    mov eax, dword ptr [eax + _ylookup]
    mov edi, dword ptr [_frameplace]
    add eax, ebp
    mov edx, dword ptr [_viewoffset]
    add eax, edi
    add eax, edx
engine_at_67cd:
    mov edx, dword ptr [esp + 0x30]
    mov ecx, dword ptr [esp + 0x24]
    mov dword ptr [_asm1], edx
    mov edx, dword ptr [esp + 0x20]
    sub edx, ecx
    mov esi, dword ptr [esp + 0x18]
    mov ebx, dword ptr [esp + 0x28]
    mov edx, dword ptr [edx*4 + _ylookup]
    mov edi, eax
    add edx, eax
    mov ecx, dword ptr [esp + 0xc]
    inc edx
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [_asm2], edx
    mov edx, dword ptr [esp + 0x10]
    call tvlineasm2_
    mov eax, dword ptr [_asm1]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [_asm2]
    mov dword ptr [esp + 0x1c], eax
engine_at_681e:
    mov eax, dword ptr [esp + 0x38]
    cmp ax, word ptr [esp + 0x34]
    {disp32} je engine_at_68e0
    mov eax, dword ptr [esp + 0x20]
    mov esi, dword ptr [_chainnumpages]
    shl eax, 2
    cmp esi, 2
    jl engine_at_685a
    mov edx, dword ptr [_viewoffset]
    add edx, ebp
    mov eax, dword ptr [eax + _ylookup + 4]
    sar edx, 2
    add eax, edx
    add eax, dword ptr [_chainplace]
    jmp engine_at_6872
engine_at_685a:
    mov eax, dword ptr [eax + _ylookup + 4]
    mov edi, dword ptr [_frameplace]
    add eax, ebp
    mov ebp, dword ptr [_viewoffset]
    add eax, edi
    add eax, ebp
engine_at_6872:
    mov edx, dword ptr [esp + 0x38]
    mov ecx, dword ptr [esp + 0x34]
    cmp dx, cx
    jle engine_at_68ae
    mov ecx, dword ptr [esp + 0x20]
    mov esi, dword ptr [esp + 0xc]
    movsx edx, dx
    mov ebx, dword ptr [esp + 0x14]
    sub edx, ecx
    mov edi, eax
    shl edx, 8
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} sub edx, 0x100
    mov eax, dword ptr [esp + 0x28]
    add ecx, edx
    mov edx, dword ptr [esp + 0x18]
    jmp engine_at_68db
engine_at_68ae:
    lea edi, [eax + 1]
    mov ebx, dword ptr [esp + 0x20]
    movsx eax, cx
    mov esi, dword ptr [esp + 0x10]
    sub eax, ebx
    mov edx, dword ptr [esp + 0x1c]
    shl eax, 8
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} sub eax, 0x100
    mov ebx, dword ptr [esp + 8]
    add ecx, eax
    mov eax, dword ptr [esp + 0x30]
engine_at_68db:
    call tvlineasm1_
engine_at_68e0:
    call faketimerhandler_
engine_at_68e5:
    add esp, 0x3c
    {disp32} jmp engine_at_6309
    {disp8} lea eax, [eax]
engine_dispatch_68f0:
    .long engine_at_6b63
engine_dispatch_68f4:
    .long engine_at_6bc9
engine_dispatch_68f8:
    .long engine_at_6bdc
engine_dispatch_68fc:
    .long engine_at_6bfc
engine_dispatch_6900:
    .long engine_at_6c20
engine_dispatch_6904:
    .long engine_at_6c3e
engine_dispatch_6908:
    .long engine_at_6c89
initengine_:
    push ecx
    push esi
    push edi
    push ebp
    mov byte ptr [_vidoption], al
    mov dword ptr [_xdim], edx
    mov dword ptr [_ydim], ebx
    call loadtables_
    mov edx, dword ptr [_ydim]
    mov eax, edx
    shl eax, 2
    sub eax, edx
    shl eax, 2
    call _nmalloc_
    mov dword ptr [_horizlookup], eax
    test eax, eax
    jne engine_at_6958
    {noimm8s} push OFFSET FLAT:__nullarea + 15100
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
engine_at_6958:
    mov edx, dword ptr [_ydim]
    mov eax, edx
    shl eax, 2
    sub eax, edx
    shl eax, 2
    call _nmalloc_
    mov dword ptr [_horizlookup2], eax
    test eax, eax
    jne engine_at_698a
    {noimm8s} push OFFSET FLAT:__nullarea + 15100
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
engine_at_698a:
    mov edx, dword ptr [_ydim]
    mov ecx, dword ptr [_ydim]
    mov eax, edx
    mov ebx, dword ptr [_xdim]
    shl eax, 2
    dec ecx
    sub eax, edx
    dec ebx
    sar eax, 1
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [_horizycent], eax
    mov dword ptr [_xyaspect], edx
    xor ah, ah
    xor edx, edx
    mov byte ptr [_loadtilelockmode], ah
    xor eax, eax
    call setview_
    {noimm8s} mov ecx, 0x10000
    xor edx, edx
    xor ebx, ebx
    xor eax, eax
    mov word ptr [_pskyoff], dx
    mov word ptr [_pskybits], dx
    mov dl, 2
    mov dword ptr [_parallaxyoffs], ebx
    mov byte ptr [_parallaxtype], dl
    xor dh, dh
    mov dword ptr [_parallaxyscale], ecx
    mov byte ptr [_showinvisibility], dh
    mov byte ptr [_paletteloaded], dh
    jmp engine_at_6a39
engine_at_6a05:
    lea edx, [eax - 0x40]
    imul edx, edx
    mov ebx, edx
    shl ebx, 4
    sub ebx, edx
    add ebx, ebx
    mov dword ptr [eax*4 + _rdist], ebx
    mov ebx, edx
    shl ebx, 4
    sub ebx, edx
    shl ebx, 2
    sub ebx, edx
    imul edx, edx, 0xb
    inc eax
    mov dword ptr [eax*4 + _clipobjectval + 1020], ebx
    mov dword ptr [eax*4 + _clipsectorlist + 1020], edx
engine_at_6a39:
    cmp eax, 0x40
    jle engine_at_6a05
    {noimm8s} mov eax, 0x41
    jmp engine_at_6a77
engine_at_6a45:
    {noimm8s} mov edx, 0x80
    sub edx, eax
    inc eax
    mov ecx, dword ptr [edx*4 + _rdist]
    mov dword ptr [eax*4 + _lastx + 4804], ecx
    mov ecx, dword ptr [edx*4 + _gdist]
    mov edx, dword ptr [edx*4 + _bdist]
    mov dword ptr [eax*4 + _clipobjectval + 1020], ecx
    mov dword ptr [eax*4 + _clipsectorlist + 1020], edx
engine_at_6a77:
    {noimm8s} cmp eax, 0x80
    jl engine_at_6a45
    {noimm8s} mov esi, 0xffffffff
    mov eax, dword ptr [_halfxdimen]
    xor ecx, ecx
    mov dword ptr [_searchx], eax
    mov eax, dword ptr [_ydimen]
    mov word ptr [_searchit], cx
    sar eax, 1
    mov word ptr [_searchstat], si
    mov dword ptr [_searchy], eax
    xor eax, eax
    jmp engine_at_6ab7
engine_at_6aad:
    inc eax
    xor esi, esi
    mov dword ptr [eax*4 + _waloff + 16380], esi
engine_at_6ab7:
    {noimm8s} cmp eax, 0x100
    jl engine_at_6aad
    {noimm8s} mov ecx, 0x1000
    {noimm8s} mov edi, OFFSET FLAT:_waloff
    xor eax, eax
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x20
    {noimm8s} mov edi, OFFSET FLAT:_show2dsector
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x80
    {noimm8s} mov edi, OFFSET FLAT:_show2dsprite
    xor bh, bh
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x100
    {noimm8s} mov edi, OFFSET FLAT:_show2dwall
    xor edx, edx
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov edi, 0xffffffff
    mov byte ptr [_automapping], bh
    mov word ptr [_highlightcnt], dx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [_pointhighlight], di
    mov word ptr [_linehighlight], di
    jmp engine_at_6b23
engine_at_6b1b:
    inc eax
    mov dword ptr [eax*4 + _sectorborder + 508], ebx
engine_at_6b23:
    {noimm8s} cmp eax, 0x4b1
    jle engine_at_6b1b
    call resettiming_
    {noimm8s} mov edi, 0x200
    mov al, byte ptr [_vidoption]
    mov dword ptr [_visibility], edi
    cmp al, 6
    {disp32} ja engine_at_6cd1
    mov ebx, dword ptr [_xdim]
    mov ebp, dword ptr [_ydim]
    {noimm8s} and eax, 0xff
    imul ebx, ebp
    jmp dword ptr cs:[eax*4 + engine_dispatch_68f0]
engine_at_6b63:
    mov eax, ebx
    sar eax, 2
    {noimm8s} add eax, 0xff
    xor al, al
    mov dword ptr [_chainsiz], eax
    mov ecx, eax
    {noimm8s} mov eax, 0x10000
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    {noimm8s} mov dword ptr [_chainplace], 0xa0000
    mov dword ptr [_chainnumpages], eax
    cmp eax, 1
    jne engine_at_6ba7
    mov eax, ebx
    call _nmalloc_
    mov dword ptr [_screen], eax
    mov dword ptr [_frameplace], eax
engine_at_6ba7:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_6bba
    mov eax, dword ptr [_xdim]
    sar eax, 2
    jmp engine_at_6bbf
engine_at_6bba:
    mov eax, dword ptr [_xdim]
engine_at_6bbf:
    call setvlinebpl_
    {disp32} jmp engine_at_6cd1
engine_at_6bc9:
    mov eax, ebx
    call _nmalloc_
    mov dword ptr [_screen], eax
    mov dword ptr [_frameplace], eax
    jmp engine_at_6bba
engine_at_6bdc:
    {noimm8s} mov ecx, 0xa0000
    {noimm8s} mov edx, 0x3cd
    xor esi, esi
    xor eax, eax
    mov dword ptr [_frameplace], ecx
    mov dword ptr [_page], esi
    out dx, al
    {disp32} jmp engine_at_6cd1
engine_at_6bfc:
    {noimm8s} mov edx, 0xa0000
    {noimm8s} mov eax, 9
    xor ebx, ebx
    mov dword ptr [_frameplace], edx
    {noimm8s} mov edx, 0x3ce
    mov dword ptr [_page], ebx
engine_at_6c19:
    out dx, ax
    {disp32} jmp engine_at_6cd1
engine_at_6c20:
    {noimm8s} mov ebp, 0xa0000
    xor eax, eax
    {noimm8s} mov edx, 0x3d4
    mov dword ptr [_page], eax
    {noimm8s} mov eax, 0x35
    mov dword ptr [_frameplace], ebp
    jmp engine_at_6c19
engine_at_6c3e:
    {noimm8s} mov eax, 0x10000
    mov ch, 1
    {noimm8s} mov esi, 0x8000
    {noimm8s} mov edi, 0x20
    call _nmalloc_
    mov dword ptr [_screen], eax
    mov dword ptr [_frameplace], eax
    mov dword ptr [_stereowidth], esi
    xor eax, eax
    mov dword ptr [_stereopixelwidth], edi
    mov al, byte ptr [_vidoption]
    mov byte ptr [_vidoption], ch
    {noimm8s} mov ecx, 1
    mov dword ptr [_ooption0], eax
    mov dword ptr [_stereofps], ecx
    jmp engine_at_6cd1
engine_at_6c89:
    {noimm8s} mov eax, 0x20000
    mov cl, 1
    {noimm8s} mov edx, 0x8000
    {noimm8s} mov ebx, 0x20
    call _nmalloc_
    mov dword ptr [_screen], eax
    mov dword ptr [_frameplace], eax
    xor eax, eax
    mov dword ptr [_stereowidth], edx
    mov al, byte ptr [_vidoption]
    mov dword ptr [_stereopixelwidth], ebx
    mov dword ptr [_ooption0], eax
    {noimm8s} mov eax, 1
    mov byte ptr [_vidoption], cl
    mov dword ptr [_stereofps], eax
engine_at_6cd1:
    call loadpalette_
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_6d04
    mov edi, dword ptr [_ydim]
    xor edx, edx
    xor eax, eax
    jmp engine_at_6cfe
engine_at_6ceb:
    mov ebx, dword ptr [_xdim]
    mov dword ptr [eax*4 + _ylookup], edx
    sar ebx, 2
    inc eax
    add edx, ebx
engine_at_6cfe:
    cmp eax, edi
    jle engine_at_6ceb
    jmp engine_at_6d24
engine_at_6d04:
    mov esi, dword ptr [_xdim]
    mov ecx, dword ptr [_ydim]
    xor edx, edx
    xor eax, eax
    jmp engine_at_6d20
engine_at_6d16:
    mov dword ptr [eax*4 + _ylookup], edx
    inc eax
    add edx, esi
engine_at_6d20:
    cmp eax, ecx
    jle engine_at_6d16
engine_at_6d24:
    {noimm8s} mov ebp, 1
    mov eax, dword ptr [_chainnumpages]
    mov dword ptr [_numpages], ebp
    cmp eax, 2
    jl engine_at_6d3e
    mov dword ptr [_numpages], eax
engine_at_6d3e:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jl engine_at_6d54
    {noimm8s} mov dword ptr [_numpages], 4
engine_at_6d54:
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
uninitengine_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov eax, 0x36
    {noimm8s} mov edx, 0x43
    out dx, al
    {noimm8s} mov eax, 0xff
    {noimm8s} mov edx, 0x40
    out dx, al
    out dx, al
    mov edx, dword ptr [_artfil]
    cmp edx, -1
    je engine_at_6d88
    mov eax, edx
    call kclose_
engine_at_6d88:
    mov ebx, dword ptr [_transluc]
    test ebx, ebx
    je engine_at_6da1
    mov eax, ebx
    xor ecx, ecx
    call _nfree_
    mov dword ptr [_transluc], ecx
engine_at_6da1:
    mov esi, dword ptr [_pic]
    test esi, esi
    je engine_at_6dba
    mov eax, esi
    xor edi, edi
    call _nfree_
    mov dword ptr [_pic], edi
engine_at_6dba:
    mov ebp, dword ptr [_screen]
    test ebp, ebp
    je engine_at_6dd2
    mov eax, ebp
    call _nfree_
    xor eax, eax
    mov dword ptr [_screen], eax
engine_at_6dd2:
    mov edx, dword ptr [_horizlookup]
    test edx, edx
    je engine_at_6deb
    mov eax, edx
    xor ebx, ebx
    call _nfree_
    mov dword ptr [_horizlookup], ebx
engine_at_6deb:
    mov ecx, dword ptr [_horizlookup2]
    test ecx, ecx
    je engine_at_6e04
    mov eax, ecx
    xor esi, esi
    call _nfree_
    mov dword ptr [_horizlookup2], esi
engine_at_6e04:
    xor ebx, ebx
    jmp engine_at_6e27
engine_at_6e08:
    mov edx, ebx
    shl edx, 2
    mov edi, dword ptr [edx + _palookup]
    test edi, edi
    je engine_at_6e26
    mov eax, edi
    xor ebp, ebp
    call _nfree_
    mov dword ptr [edx + _palookup], ebp
engine_at_6e26:
    inc ebx
engine_at_6e27:
    {noimm8s} cmp ebx, 0x100
    jl engine_at_6e08
    {disp32} jmp engine_at_6309
engine_dispatch_6e34:
    .long engine_at_6f25
engine_dispatch_6e38:
    .long engine_at_716f
engine_dispatch_6e3c:
    .long engine_at_720c
engine_dispatch_6e40:
    .long engine_at_7237
engine_dispatch_6e44:
    .long engine_at_725b
nextpage_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov edx, dword ptr [_qsetmode]
    {noimm8s} cmp edx, 0x15e
    jb engine_at_6e8a
    mov eax, dword ptr [_pageoffset]
    sar eax, 0xb
    shl eax, 8
    add eax, 0xc
    {noimm8s} cmp edx, 0x15e
    {disp32} jbe engine_at_7278
    {noimm8s} cmp edx, 0x1e0
    {disp32} je engine_at_729c
    {disp32} jmp engine_at_72c3
engine_at_6e8a:
    {noimm8s} cmp edx, 0xc8
    {disp32} jne engine_at_72c3
    mov ecx, dword ptr [_stereofps]
    test ecx, ecx
    je engine_at_6f01
    cmp dword ptr [_ooption0], 5
    jne engine_at_6ec5
    mov edx, dword ptr [_screen]
    mov eax, dword ptr [_stereopage]
    call stereoblit_
engine_at_6eb9:
    xor byte ptr [_stereopage], 1
    {disp32} jmp engine_at_72c3
engine_at_6ec5:
    cmp dword ptr [_stereopage], 0
    jne engine_at_6eb9
    mov ebx, dword ptr [_screen]
    mov ecx, dword ptr [_stereopixelwidth]
    lea edx, [ebx + 0x10000]
    {noimm8s} mov esi, 0xfa00
    add ebx, ecx
    xor ecx, ecx
engine_at_6ee9:
    mov eax, dword ptr [edx + ecx]
    shl eax, 4
    add eax, dword ptr [ebx + ecx]
    mov dword ptr [ecx + 0xa0000], eax
    add ecx, 4
    cmp ecx, esi
    jb engine_at_6ee9
    jmp engine_at_6eb9
engine_at_6f01:
    mov al, byte ptr [_vidoption]
    cmp al, 4
    {disp32} ja engine_at_72c3
    xor edx, edx
    mov dl, al
    mov eax, dword ptr [_page]
    shl eax, 0xe
    add eax, 0xc
    jmp dword ptr cs:[edx*4 + engine_dispatch_6e34]
engine_at_6f25:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_6f8d
    mov eax, dword ptr [_chainplace]
    {noimm8s} and eax, 0xff00
    {noimm8s} mov edx, 0x3d4
    add eax, 0xc
    out dx, ax
    mov eax, dword ptr [_chainsiz]
    mov ecx, dword ptr [_chainplace]
    add ecx, eax
    add eax, ecx
    mov dword ptr [_chainplace], ecx
    {noimm8s} cmp eax, 0xb0000
    jl engine_at_6f68
    {noimm8s} mov dword ptr [_chainplace], 0xa0000
engine_at_6f68:
    cmp dword ptr [_chainnumpages], 2
    {disp32} jne engine_at_72c3
    {noimm8s} mov dx, 0x3da
engine_at_6f79:
    in al, dx
    test al, 8
    jne engine_at_6f79
engine_at_6f7e:
    in al, dx
    test al, 8
    je engine_at_6f7e
    call faketimerhandler_
    {disp32} jmp engine_at_72c3
engine_at_6f8d:
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0x3c4
    {noimm8s} mov ebp, 0xa0000
    out dx, al
    mov dword ptr [esp + 4], ecx
    mov eax, dword ptr [_frameplace]
    {noimm8s} mov edx, 0x3c5
    mov dword ptr [esp], eax
    {disp32} jmp engine_at_715a
engine_at_6fb3:
    {noimm8s} mov eax, 1
    mov esi, dword ptr [esp]
    out dx, al
    mov ecx, dword ptr [_xdim]
    mov edi, ebp
    sar ecx, 3
    shr ecx, 1
    jae engine_at_6fe3
    mov al, byte ptr [esi + 8]
    mov ah, byte ptr [esi + 0xc]
    shl eax, 0x10
    mov al, byte ptr [esi]
    mov ah, byte ptr [esi + 4]
    mov dword ptr [edi], eax
    add esi, 0x10
    add edi, 4
    test ecx, ecx
engine_at_6fe3:
    je engine_at_7011
engine_at_6fe5:
    mov al, byte ptr [esi + 8]
    mov bl, byte ptr [esi + 0x18]
    mov ah, byte ptr [esi + 0xc]
    mov bh, byte ptr [esi + 0x1c]
    shl eax, 0x10
    add edi, 8
    shl ebx, 0x10
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 0x10]
    mov ah, byte ptr [esi + 4]
    mov bh, byte ptr [esi + 0x14]
    add esi, 0x20
    mov dword ptr [edi - 8], eax
    dec ecx
    mov dword ptr [edi - 4], ebx
    jne engine_at_6fe5
engine_at_7011:
    {noimm8s} mov eax, 2
    mov esi, dword ptr [esp]
    out dx, al
    mov edi, ebp
    mov ecx, dword ptr [_xdim]
    inc esi
    sar ecx, 3
    shr ecx, 1
    jae engine_at_7042
    mov al, byte ptr [esi + 8]
    mov ah, byte ptr [esi + 0xc]
    shl eax, 0x10
    mov al, byte ptr [esi]
    mov ah, byte ptr [esi + 4]
    mov dword ptr [edi], eax
    add esi, 0x10
    add edi, 4
    test ecx, ecx
engine_at_7042:
    je engine_at_7070
engine_at_7044:
    mov al, byte ptr [esi + 8]
    mov bl, byte ptr [esi + 0x18]
    mov ah, byte ptr [esi + 0xc]
    mov bh, byte ptr [esi + 0x1c]
    shl eax, 0x10
    add edi, 8
    shl ebx, 0x10
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 0x10]
    mov ah, byte ptr [esi + 4]
    mov bh, byte ptr [esi + 0x14]
    add esi, 0x20
    mov dword ptr [edi - 8], eax
    dec ecx
    mov dword ptr [edi - 4], ebx
    jne engine_at_7044
engine_at_7070:
    {noimm8s} mov eax, 4
    mov esi, dword ptr [esp]
    out dx, al
    mov edi, ebp
    mov ecx, dword ptr [_xdim]
    add esi, 2
    sar ecx, 3
    shr ecx, 1
    jae engine_at_70a3
    mov al, byte ptr [esi + 8]
    mov ah, byte ptr [esi + 0xc]
    shl eax, 0x10
    mov al, byte ptr [esi]
    mov ah, byte ptr [esi + 4]
    mov dword ptr [edi], eax
    add esi, 0x10
    add edi, 4
    test ecx, ecx
engine_at_70a3:
    je engine_at_70d1
engine_at_70a5:
    mov al, byte ptr [esi + 8]
    mov bl, byte ptr [esi + 0x18]
    mov ah, byte ptr [esi + 0xc]
    mov bh, byte ptr [esi + 0x1c]
    shl eax, 0x10
    add edi, 8
    shl ebx, 0x10
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 0x10]
    mov ah, byte ptr [esi + 4]
    mov bh, byte ptr [esi + 0x14]
    add esi, 0x20
    mov dword ptr [edi - 8], eax
    dec ecx
    mov dword ptr [edi - 4], ebx
    jne engine_at_70a5
engine_at_70d1:
    {noimm8s} mov eax, 8
    mov esi, dword ptr [esp]
    out dx, al
    mov edi, ebp
    mov ecx, dword ptr [_xdim]
    add esi, 3
    sar ecx, 3
    shr ecx, 1
    jae engine_at_7104
    mov al, byte ptr [esi + 8]
    mov ah, byte ptr [esi + 0xc]
    shl eax, 0x10
    mov al, byte ptr [esi]
    mov ah, byte ptr [esi + 4]
    mov dword ptr [edi], eax
    add esi, 0x10
    add edi, 4
    test ecx, ecx
engine_at_7104:
    je engine_at_7132
engine_at_7106:
    mov al, byte ptr [esi + 8]
    mov bl, byte ptr [esi + 0x18]
    mov ah, byte ptr [esi + 0xc]
    mov bh, byte ptr [esi + 0x1c]
    shl eax, 0x10
    add edi, 8
    shl ebx, 0x10
    mov al, byte ptr [esi]
    mov bl, byte ptr [esi + 0x10]
    mov ah, byte ptr [esi + 4]
    mov bh, byte ptr [esi + 0x14]
    add esi, 0x20
    mov dword ptr [edi - 8], eax
    dec ecx
    mov dword ptr [edi - 4], ebx
    jne engine_at_7106
engine_at_7132:
    mov esi, dword ptr [esp]
    mov eax, dword ptr [_xdim]
    mov edi, dword ptr [esp + 4]
    add eax, eax
    add edi, 2
    add esi, eax
    mov eax, dword ptr [_xdim]
    mov dword ptr [esp + 4], edi
    sar eax, 1
    mov dword ptr [esp], esi
    add ebp, eax
    call faketimerhandler_
engine_at_715a:
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [_ydim]
    {disp32} jl engine_at_6fb3
    {disp32} jmp engine_at_72c3
engine_at_716f:
    mov ebp, dword ptr [_xdim]
    mov edi, dword ptr [_ydim]
    mov dword ptr [esp + 4], ecx
    imul ebp, edi
    {disp32} jmp engine_at_7201
engine_at_7187:
    call faketimerhandler_
    {noimm8s} cmp dword ptr [_xdim], 0x140
    jg engine_at_71a4
    {noimm8s} cmp dword ptr [_ydim], 0xc8
    jle engine_at_71cb
engine_at_71a4:
    mov edx, dword ptr [esp + 4]
    sar edx, 0x10
    mov cl, byte ptr [_vesapageshift]
    shl dx, cl
    cmp dl, byte ptr [_curpag]
    je engine_at_71cb
    mov byte ptr [_curpag], dl
    {noimm8s} mov ax, 0x4f05
    xor bx, bx
    int 0x10
engine_at_71cb:
    mov edx, dword ptr [esp + 4]
    mov eax, ebp
    sub eax, edx
    {noimm8s} cmp eax, 0x10000
    jl engine_at_71df
    {noimm8s} mov eax, 0x10000
engine_at_71df:
    mov ebx, dword ptr [esp + 4]
    {noimm8s} mov edi, 0xa0000
    mov edx, dword ptr [esp + 6]
    mov ecx, eax
    mov esi, dword ptr [_frameplace]
    sar ecx, 2
    add esi, ebx
    inc edx
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov word ptr [esp + 6], dx
engine_at_7201:
    cmp ebp, dword ptr [esp + 4]
    jg engine_at_7187
    {disp32} jmp engine_at_72c3
engine_at_720c:
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    mov eax, dword ptr [_page]
    inc eax
    and eax, 3
    mov dword ptr [_page], eax
    mov esi, dword ptr [_page]
    shl eax, 4
    {noimm8s} mov edx, 0x3cd
    add eax, esi
    out dx, al
    {disp32} jmp engine_at_72c3
engine_at_7237:
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    mov eax, dword ptr [_page]
    inc eax
    and eax, 3
    mov dword ptr [_page], eax
    shl eax, 0xc
    {noimm8s} mov edx, 0x3ce
    add eax, 9
engine_at_7257:
    out dx, ax
    jmp engine_at_72c3
engine_at_725b:
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    mov eax, dword ptr [_page]
    inc eax
    and eax, 3
    mov dword ptr [_page], eax
    shl eax, 8
    add eax, 0x35
    jmp engine_at_7257
engine_at_7278:
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov dx, 0x3da
engine_at_7283:
    in al, dx
    test al, 8
    jne engine_at_7283
engine_at_7288:
    in al, dx
    test al, 8
    je engine_at_7288
    {noimm8s} mov eax, 0x37000
    mov ebx, dword ptr [_pageoffset]
    sub eax, ebx
    jmp engine_at_72be
engine_at_729c:
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov dx, 0x3da
engine_at_72a7:
    in al, dx
    test al, 8
    jne engine_at_72a7
engine_at_72ac:
    in al, dx
    test al, 8
    je engine_at_72ac
    {noimm8s} mov eax, 0x61800
    mov edx, dword ptr [_pageoffset]
    sub eax, edx
engine_at_72be:
    mov dword ptr [_pageoffset], eax
engine_at_72c3:
    call faketimerhandler_
    inc dword ptr [_numframes]
    add esp, 8
    {disp32} jmp engine_at_6309
loadtile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov esi, eax
    test ax, ax
    {disp32} jl engine_at_6309
    movsx ebx, ax
    {noimm8s} cmp ebx, 0x1000
    {disp32} jge engine_at_6309
    movsx edx, word ptr [ebx*2 + _tilesizx]
    movsx ecx, word ptr [ebx*2 + _tilesizy]
    imul ecx, edx
    test ecx, ecx
    {disp32} jle engine_at_6309
    mov bl, byte ptr [ebx + _tilefilenum]
    mov edx, dword ptr [_artfilnum]
    {noimm8s} and ebx, 0xff
    cmp ebx, edx
    {disp32} je engine_at_73b4
    mov edi, dword ptr [_artfil]
    cmp edi, -1
    je engine_at_733d
    mov eax, edi
    call kclose_
engine_at_733d:
    {noimm8s} mov edi, 0xa
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv edi
    add edx, 0x30
    mov byte ptr [_artfilename + 7], dl
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv edi
    mov edx, eax
    sar edx, 0x1f
    idiv edi
    add edx, 0x30
    {noimm8s} mov edi, 0x64
    mov byte ptr [_artfilename + 6], dl
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv edi
    mov dword ptr [_artfilnum], ebx
    mov edx, eax
    {noimm8s} mov ebx, 0xa
    sar edx, 0x1f
    idiv ebx
    xor ebp, ebp
    add edx, 0x30
    {noimm8s} mov eax, OFFSET FLAT:_artfilename
    mov byte ptr [_artfilename + 5], dl
    xor edx, edx
    mov dword ptr [_artfilplc], ebp
    call kopen4load_
    mov dword ptr [_artfil], eax
    call faketimerhandler_
engine_at_73b4:
    movsx eax, si
    shl eax, 2
    cmp dword ptr [eax + _waloff], 0
    jne engine_at_73e5
    mov dl, byte ptr [_loadtilelockmode]
    {noimm8s} add eax, OFFSET FLAT:_waloff
    test dl, dl
    jne engine_at_73d9
    {noimm8s} mov ebx, OFFSET FLAT:_zerochar
    jmp engine_at_73de
engine_at_73d9:
    {noimm8s} mov ebx, OFFSET FLAT:_onechar
engine_at_73de:
    mov edx, ecx
    call allocache_
engine_at_73e5:
    movsx edx, si
    shl edx, 2
    mov eax, dword ptr [_artfilplc]
    mov ebx, dword ptr [edx + _tilefileoffs]
    cmp eax, ebx
    je engine_at_7412
    mov edx, ebx
    {noimm8s} mov ebx, 1
    sub edx, eax
    mov eax, dword ptr [_artfil]
    call klseek_
    call faketimerhandler_
engine_at_7412:
    mov eax, dword ptr [_artfil]
    movsx esi, si
    mov ebx, ecx
    mov edx, dword ptr [esi*4 + _waloff]
    call kread_
    call faketimerhandler_
    mov eax, dword ptr [esi*4 + _tilefileoffs]
    add eax, ecx
    mov dword ptr [_artfilplc], eax
    {disp32} jmp engine_at_6309
allocatepermanenttile_:
    push ecx
    push esi
    push edi
    mov edi, eax
    mov esi, edx
    test edx, edx
    jle engine_at_7457
    test ebx, ebx
    jle engine_at_7457
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_7460
engine_at_7457:
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    ret
engine_at_7460:
    imul edx, ebx
    mov ecx, dword ptr [_cachesize]
    sub ecx, edx
    mov edx, ecx
    {noimm8s} cmp ecx, 0x40000
    jl engine_at_7457
    mov dword ptr [_cachesize], ecx
    mov ecx, dword ptr [_pic]
    add ecx, edx
    mov word ptr [eax*2 + _tilesizx], si
    mov dword ptr [eax*4 + _waloff], ecx
    xor ecx, ecx
    mov word ptr [eax*2 + _tilesizy], bx
    mov dword ptr [eax*4 + _picanm], ecx
    {noimm8s} mov eax, 0xf
engine_at_74a8:
    test eax, eax
    jle engine_at_74bc
    {noimm8s} mov edx, 1
    mov cl, al
    shl edx, cl
    cmp edx, esi
    jle engine_at_74bc
    dec eax
    jmp engine_at_74a8
engine_at_74bc:
    movsx edx, di
    mov byte ptr [edx + _picsiz], al
    {noimm8s} mov eax, 0xf
engine_at_74ca:
    test eax, eax
    jle engine_at_74de
    {noimm8s} mov edx, 1
    mov cl, al
    shl edx, cl
    cmp edx, ebx
    jle engine_at_74de
    dec eax
    jmp engine_at_74ca
engine_at_74de:
    movsx ebx, di
    shl al, 4
    mov ah, byte ptr [ebx + _picsiz]
    add ah, al
    mov edx, dword ptr [_cachesize]
    mov byte ptr [ebx + _picsiz], ah
    mov eax, dword ptr [_pic]
    call initcache_
    mov eax, dword ptr [ebx*4 + _waloff]
    pop edi
    pop esi
    pop ecx
    ret
loadpics_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov edx, eax
    {noimm8s} mov eax, OFFSET FLAT:_artfilename
    call strcpy_
    xor edx, edx
    jmp engine_at_7542
engine_at_7526:
    xor ecx, ecx
    mov word ptr [ebx*2 + _tilesizx], cx
    mov word ptr [ebx*2 + _tilesizy], cx
    xor ecx, ecx
    inc edx
    mov dword ptr [ebx*4 + _picanm], ecx
engine_at_7542:
    movsx ebx, dx
    {noimm8s} cmp ebx, 0x1000
    jl engine_at_7526
    xor edx, edx
    mov dword ptr [_artsize], edx
    mov dword ptr [_numtilefiles], edx
engine_at_755b:
    mov ax, word ptr [_numtilefiles]
    {noimm8s} mov ecx, 0xa
    movsx ebx, ax
    mov word ptr [esp + 8], ax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    add edx, 0x30
    mov byte ptr [_artfilename + 7], dl
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    add edx, 0x30
    {noimm8s} mov ecx, 0x64
    mov byte ptr [_artfilename + 6], dl
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    {noimm8s} mov ebx, 0xa
    sar edx, 0x1f
    idiv ebx
    add edx, 0x30
    {noimm8s} mov eax, OFFSET FLAT:_artfilename
    mov byte ptr [_artfilename + 5], dl
    xor edx, edx
    call kopen4load_
    movsx ecx, ax
    mov esi, eax
    cmp ecx, -1
    {disp32} je engine_at_76e5
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_artversion
    mov eax, ecx
    call kread_
    cmp dword ptr [_artversion], 1
    je engine_at_75fa
engine_at_75f0:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_77ef
engine_at_75fa:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:_numtiles
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 4
    lea edx, [esp + 4]
    mov eax, ecx
    call kread_
    {noimm8s} mov ebx, 4
    mov edx, esp
    mov eax, ecx
    call kread_
    mov eax, dword ptr [esp]
    mov ebp, dword ptr [esp + 4]
    sub eax, ebp
    add eax, eax
    {disp8} lea edx, [ebp + ebp]
    lea ebx, [eax + 2]
    {noimm8s} add edx, OFFSET FLAT:_tilesizx
    mov eax, ecx
    call kread_
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [esp + 4]
    sub ebx, eax
    add ebx, ebx
    lea edx, [eax + eax]
    add ebx, 2
    {noimm8s} add edx, OFFSET FLAT:_tilesizy
    mov eax, ecx
    call kread_
    mov eax, dword ptr [esp]
    mov edx, dword ptr [esp + 4]
    sub eax, edx
    shl eax, 2
    shl edx, 2
    lea ebx, [eax + 4]
    {noimm8s} add edx, OFFSET FLAT:_picanm
    mov eax, ecx
    call kread_
    mov eax, dword ptr [esp]
    sub eax, dword ptr [esp + 4]
    shl eax, 3
    mov edx, dword ptr [esp + 4]
    lea ebx, [eax + 0x18]
    jmp engine_at_76cd
engine_at_7698:
    mov cl, byte ptr [esp + 8]
    mov dword ptr [eax*4 + _tilefileoffs], ebx
    mov byte ptr [eax + _tilefilenum], cl
    movsx ecx, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    imul eax, ecx
    mov edi, dword ptr [_artsize]
    inc edx
    add edi, eax
    add ebx, eax
    mov dword ptr [_artsize], edi
engine_at_76cd:
    mov ecx, dword ptr [esp]
    movsx eax, dx
    cmp eax, ecx
    jle engine_at_7698
    movsx eax, si
    call kclose_
    inc dword ptr [_numtilefiles]
engine_at_76e5:
    movsx eax, word ptr [esp + 8]
    mov ebp, dword ptr [_numtilefiles]
    cmp eax, ebp
    {disp32} jne engine_at_755b
    {noimm8s} mov ecx, 0x80
    {noimm8s} mov edi, OFFSET FLAT:_gotpic
    xor eax, ebp
    rep stosd dword ptr es:[edi], eax
    mov eax, dword ptr [_artsize]
    {noimm8s} cmp eax, 0x100000
    jg engine_at_7717
    {noimm8s} mov eax, 0x100000
engine_at_7717:
    mov dword ptr [_cachesize], eax
engine_at_771c:
    mov eax, dword ptr [_cachesize]
    call _nmalloc_
    mov dword ptr [_pic], eax
    test eax, eax
    jne engine_at_774e
    mov edx, dword ptr [_cachesize]
    {noimm8s} sub edx, 0x10000
    mov dword ptr [_cachesize], edx
    {noimm8s} cmp edx, 0x10000
    jge engine_at_771c
    {disp32} jmp engine_at_75f0
engine_at_774e:
    mov edx, dword ptr [_cachesize]
    call initcache_
    xor edx, edx
    {disp32} jmp engine_at_77ca
engine_at_7760:
    {noimm8s} mov eax, 0xf
engine_at_7765:
    test ax, ax
    jle engine_at_7786
    {noimm8s} mov esi, 1
    movsx ebx, dx
    movsx ecx, ax
    movsx ebx, word ptr [ebx*2 + _tilesizx]
    shl esi, cl
    cmp esi, ebx
    jle engine_at_7786
    dec eax
    jmp engine_at_7765
engine_at_7786:
    movsx ebx, dx
    mov byte ptr [ebx + _picsiz], al
    {noimm8s} mov eax, 0xf
engine_at_7794:
    test ax, ax
    jle engine_at_77b5
    {noimm8s} mov esi, 1
    movsx ebx, dx
    movsx ecx, ax
    movsx ebx, word ptr [ebx*2 + _tilesizy]
    shl esi, cl
    cmp esi, ebx
    jle engine_at_77b5
    dec eax
    jmp engine_at_7794
engine_at_77b5:
    movsx ebx, dx
    shl al, 4
    mov ah, byte ptr [ebx + _picsiz]
    add ah, al
    inc edx
    mov byte ptr [ebx + _picsiz], ah
engine_at_77ca:
    movsx eax, dx
    {noimm8s} cmp eax, 0x1000
    jl engine_at_7760
    {noimm8s} mov ecx, 0xffffffff
    xor edi, edi
    xor eax, eax
    mov dword ptr [_artfil], ecx
    mov dword ptr [_artfilnum], ecx
    mov dword ptr [_artfilplc], edi
engine_at_77ef:
    add esp, 0xc
    {disp32} jmp engine_at_6309
showengineinfo_:
    push ebx
    push ecx
    push edx
    cmp dword ptr [_totalclock], 0
    je engine_at_786d
    mov edx, dword ptr [_numframes]
    mov eax, edx
    shl eax, 2
    sub eax, edx
    shl eax, 4
    sub eax, edx
    shl eax, 3
    sub eax, edx
    shl eax, 5
    mov edx, eax
    sar edx, 0x1f
    mov ebx, dword ptr [_totalclock]
    idiv ebx
    mov edx, eax
    {noimm8s} mov ecx, 0xa
    sar edx, 0x1f
    mov ebx, eax
    idiv ecx
    movsx eax, dx
    push eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    movsx eax, dx
    {noimm8s} mov ecx, 0x64
    push eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    cwde
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15115
    call printf_
    add esp, 0x10
engine_at_786d:
    pop edx
    pop ecx
    pop ebx
    ret
resettiming_:
    push edx
    xor edx, edx
    mov dword ptr [_numframes], edx
    mov dword ptr [_totalclock], edx
    mov dword ptr [_totalclocklock], edx
    pop edx
    ret
clipinsidebox_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov ebp, eax
    mov dword ptr [esp + 8], edx
    movsx eax, bx
    shl eax, 5
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov ebx, dword ptr [eax]
    mov edi, dword ptr [eax + 4]
    movsx eax, word ptr [eax + 8]
    lea esi, [ecx + ecx]
    shl eax, 5
    add edi, ecx
    {noimm8s} add eax, OFFSET FLAT:_wall
    add ebx, ecx
    sub edi, edx
    mov edx, dword ptr [eax]
    sub ebx, ebp
    add edx, ecx
    mov eax, dword ptr [eax + 4]
    add eax, ecx
    sub edx, ebp
    sub eax, dword ptr [esp + 8]
    test ebx, ebx
    jge engine_at_78d9
    test edx, edx
    jge engine_at_78d9
engine_at_78d2:
    xor eax, eax
    {disp32} jmp engine_at_796c
engine_at_78d9:
    test edi, edi
    jge engine_at_78e1
    test eax, eax
    jl engine_at_78d2
engine_at_78e1:
    cmp ebx, esi
    jl engine_at_78e9
    cmp edx, esi
    jge engine_at_78d2
engine_at_78e9:
    cmp edi, esi
    jl engine_at_78f1
    cmp eax, esi
    jge engine_at_78d2
engine_at_78f1:
    mov ebp, ecx
    sub ebp, edi
    sub edx, ebx
    imul ebp, edx
    sub eax, edi
    sub ecx, ebx
    mov dword ptr [esp], ebp
    mov ebp, eax
    imul ebp, ecx
    mov ecx, esi
    sub ecx, edi
    imul ecx, edx
    mov dword ptr [esp + 4], ebp
    mov ebp, dword ptr [esp]
    cmp ebp, dword ptr [esp + 4]
    jl engine_at_7943
    test edx, edx
    jle engine_at_7925
    neg edi
    imul edx, edi
    jmp engine_at_7927
engine_at_7925:
    mov edx, ecx
engine_at_7927:
    test eax, eax
    jle engine_at_7932
    sub esi, ebx
    imul eax, esi
    jmp engine_at_7937
engine_at_7932:
    neg ebx
    imul eax, ebx
engine_at_7937:
    cmp edx, eax
    setl al
    {noimm8s} and eax, 0xff
    jmp engine_at_796c
engine_at_7943:
    test edx, edx
    jle engine_at_794b
    mov edx, ecx
    jmp engine_at_7950
engine_at_794b:
    neg edi
    imul edx, edi
engine_at_7950:
    test eax, eax
    jle engine_at_795b
    neg ebx
    imul eax, ebx
    jmp engine_at_7960
engine_at_795b:
    sub esi, ebx
    imul eax, esi
engine_at_7960:
    cmp edx, eax
    setge al
    {noimm8s} and eax, 0xff
    add eax, eax
engine_at_796c:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
clipinsideboxline_:
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    mov edi, edx
    mov edx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x24]
    mov esi, dword ptr [esp + 0x24]
    sub ebp, dword ptr [esp]
    add esi, esi
    add ebx, ebp
    add edx, ebp
    test ebx, ebx
    jge engine_at_79a4
    test edx, edx
    jge engine_at_79a4
engine_at_799d:
    xor eax, eax
    {disp32} jmp engine_at_7a4b
engine_at_79a4:
    cmp ebx, esi
    jl engine_at_79ac
    cmp edx, esi
    jge engine_at_799d
engine_at_79ac:
    mov ebp, dword ptr [esp + 0x24]
    sub ebp, edi
    add ecx, ebp
    add eax, ebp
    test ecx, ecx
    jge engine_at_79be
    test eax, eax
    jl engine_at_799d
engine_at_79be:
    cmp ecx, esi
    jl engine_at_79c6
    cmp eax, esi
    jge engine_at_799d
engine_at_79c6:
    sub edx, ebx
    mov edi, dword ptr [esp + 0x24]
    mov ebp, edx
    sub edi, ecx
    imul ebp, edi
    sub eax, ecx
    mov edi, dword ptr [esp + 0x24]
    mov dword ptr [esp + 4], ebp
    mov ebp, eax
    sub edi, ebx
    imul ebp, edi
    mov edi, esi
    sub edi, ecx
    imul edi, edx
    mov dword ptr [esp + 8], ebp
    mov ebp, dword ptr [esp + 4]
    cmp ebp, dword ptr [esp + 8]
    jl engine_at_7a22
    test edx, edx
    jle engine_at_7a04
    neg ecx
    imul edx, ecx
    jmp engine_at_7a06
engine_at_7a04:
    mov edx, edi
engine_at_7a06:
    test eax, eax
    jle engine_at_7a11
    sub esi, ebx
    imul eax, esi
    jmp engine_at_7a16
engine_at_7a11:
    neg ebx
    imul eax, ebx
engine_at_7a16:
    cmp edx, eax
    setl al
    {noimm8s} and eax, 0xff
    jmp engine_at_7a4b
engine_at_7a22:
    test edx, edx
    jle engine_at_7a2a
    mov edx, edi
    jmp engine_at_7a2f
engine_at_7a2a:
    neg ecx
    imul edx, ecx
engine_at_7a2f:
    test eax, eax
    jle engine_at_7a3a
    neg ebx
    imul eax, ebx
    jmp engine_at_7a3f
engine_at_7a3a:
    sub esi, ebx
    imul eax, esi
engine_at_7a3f:
    cmp edx, eax
    setge al
    {noimm8s} and eax, 0xff
    add eax, eax
engine_at_7a4b:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
readpixel16_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ebx, eax
    mov ecx, eax
    and ecx, 7
    {noimm8s} mov esi, 1
    xor cl, 7
    mov edx, dword ptr [_qsetmode]
    shl esi, cl
    {noimm8s} cmp edx, 0x1e0
    jne engine_at_7a93
    {noimm8s} cmp dword ptr [_ydim16], 0x150
    jg engine_at_7a93
    {noimm8s} cmp eax, 0x34800
    jl engine_at_7a93
    lea ebx, [eax - 0x34800]
    jmp engine_at_7a99
engine_at_7a93:
    add ebx, dword ptr [_pageoffset]
engine_at_7a99:
    {noimm8s} mov eax, 4
    {noimm8s} mov edx, 0x3ce
    sar ebx, 3
    out dx, al
    {noimm8s} mov edx, 0x3cf
    xor eax, eax
    lea edi, [ebx + 0xa0000]
    out dx, al
    mov al, byte ptr [edi]
    and eax, esi
    test eax, eax
    setg al
    mov ecx, eax
    {noimm8s} mov eax, 1
    lea edi, [ebx + 0xa0000]
    out dx, al
    mov al, byte ptr [edi]
    and eax, esi
    {noimm8s} and ecx, 0xff
    test eax, eax
    setg al
    {noimm8s} and eax, 0xff
    add eax, eax
    add ecx, eax
    {noimm8s} mov eax, 2
    lea edi, [ebx + 0xa0000]
    out dx, al
    mov al, byte ptr [edi]
    and eax, esi
    test eax, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 2
    add ecx, eax
    {noimm8s} mov eax, 3
    lea edi, [ebx + 0xa0000]
    out dx, al
    mov al, byte ptr [edi]
    and eax, esi
    test eax, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 3
    add eax, ecx
    {disp32} jmp engine_at_630a
screencapture_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov ebx, eax
    mov byte ptr [esp + 0x14], dl
    movsx edx, word ptr [_capturecount]
    {noimm8s} mov ecx, 0x3e8
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    {noimm8s} mov ecx, 0xa
    sar edx, 0x1f
    idiv ecx
    add edx, 0x30
    mov byte ptr [ebx + 4], dl
    movsx edx, word ptr [_capturecount]
    {noimm8s} mov ecx, 0x64
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    {noimm8s} mov ecx, 0xa
    sar edx, 0x1f
    idiv ecx
    add edx, 0x30
    mov byte ptr [ebx + 5], dl
    movsx edx, word ptr [_capturecount]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov edx, eax
    sar edx, 0x1f
    idiv ecx
    add edx, 0x30
    mov byte ptr [ebx + 6], dl
    movsx edx, word ptr [_capturecount]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} push 0x80
    {noimm8s} push 0x261
    add edx, 0x30
    push ebx
    mov byte ptr [ebx + 7], dl
    call open_
    add esp, 0xc
    mov dword ptr [esp + 8], eax
    cmp eax, -1
    {disp32} je engine_at_8040
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    {disp32} jne engine_at_7c6a
    mov al, byte ptr [_xdim]
    dec al
    mov byte ptr [_pcxheader + 8], al
    mov eax, dword ptr [_xdim]
    dec eax
    sar eax, 8
    {noimm8s} and eax, 0xff
    mov byte ptr [_pcxheader + 9], al
    mov al, byte ptr [_ydim]
    dec al
    mov byte ptr [_pcxheader + 10], al
    mov eax, dword ptr [_ydim]
    dec eax
    sar eax, 8
    {noimm8s} and eax, 0xff
    mov byte ptr [_pcxheader + 11], al
    mov al, byte ptr [_xdim]
    mov byte ptr [_pcxheader + 12], al
    mov eax, dword ptr [_xdim]
    sar eax, 8
    {noimm8s} and eax, 0xff
    mov byte ptr [_pcxheader + 13], al
    mov al, byte ptr [_ydim]
    mov byte ptr [_pcxheader + 14], al
    mov eax, dword ptr [_ydim]
    sar eax, 8
    {noimm8s} and eax, 0xff
    mov byte ptr [_pcxheader + 15], al
    mov al, byte ptr [_pcxheader + 12]
    mov byte ptr [_pcxheader + 66], al
    mov al, byte ptr [_pcxheader + 13]
    mov byte ptr [_pcxheader + 67], al
    jmp engine_at_7cce
engine_at_7c6a:
    mov byte ptr [_pcxheader + 8], 0x7f
    mov al, byte ptr [_qsetmode]
    dec al
    mov byte ptr [_pcxheader + 10], al
    mov eax, dword ptr [_qsetmode]
    dec eax
    mov dl, 2
    sar eax, 8
    mov byte ptr [_pcxheader + 9], dl
    {noimm8s} and eax, 0xff
    mov dh, 0x80
    mov byte ptr [_pcxheader + 11], al
    mov al, byte ptr [_qsetmode]
    mov byte ptr [_pcxheader + 12], dh
    mov byte ptr [_pcxheader + 14], al
    mov eax, dword ptr [_qsetmode]
    mov byte ptr [_pcxheader + 13], dl
    sar eax, 8
    mov byte ptr [_pcxheader + 66], dh
    {noimm8s} and eax, 0xff
    mov byte ptr [_pcxheader + 67], dl
    mov byte ptr [_pcxheader + 15], al
engine_at_7cce:
    {noimm8s} mov ebx, 0x80
    {noimm8s} mov edx, OFFSET FLAT:_pcxheader
    mov eax, dword ptr [esp + 8]
    call write_
    mov ebx, dword ptr [_qsetmode]
    {noimm8s} cmp ebx, 0xc8
    jne engine_at_7d1f
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_7d00
    mov esi, dword ptr [_chainplace]
    jmp engine_at_7d06
engine_at_7d00:
    mov esi, dword ptr [_frameplace]
engine_at_7d06:
    mov ebp, dword ptr [_xdim]
    mov eax, dword ptr [_xdim]
    mov edi, dword ptr [_ydim]
    mov dword ptr [esp], eax
    imul ebp, edi
    jmp engine_at_7d31
engine_at_7d1f:
    mov eax, ebx
    {noimm8s} mov ecx, 0x280
    lea eax, [eax + eax*4]
    mov ebp, eax
    mov dword ptr [esp], ecx
    shl ebp, 7
engine_at_7d31:
    xor edi, edi
    xor ecx, ecx
engine_at_7d35:
    cmp ecx, ebp
    {disp32} jge engine_at_7f31
    {noimm8s} mov edx, 0x61
    in al, dx
    or al, 3
    out dx, al
    mov eax, dword ptr [_qsetmode]
    lea ebx, [ecx + 1]
    {noimm8s} cmp eax, 0xc8
    jne engine_at_7d9e
    lea eax, [esi + 1]
    mov edx, dword ptr [_chainnumpages]
    mov dword ptr [esp + 4], eax
    cmp edx, 2
    jl engine_at_7d8e
    mov eax, ecx
    and eax, 3
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    out dx, ax
    xor eax, eax
    mov al, byte ptr [esi]
    mov ecx, ebx
    mov dword ptr [esp + 0xc], eax
    test bl, 3
    jne engine_at_7dc7
    mov esi, dword ptr [esp + 4]
    jmp engine_at_7dc7
engine_at_7d8e:
    xor eax, eax
    mov ecx, ebx
    mov al, byte ptr [esi]
    mov esi, dword ptr [esp + 4]
    mov dword ptr [esp + 0xc], eax
    jmp engine_at_7dc7
engine_at_7d9e:
    mov eax, ecx
    xor edx, edx
    call readpixel16_
    mov dl, byte ptr [esp + 0x14]
    mov dword ptr [esp + 0xc], eax
    mov ecx, ebx
    cmp edx, 1
    jne engine_at_7dc7
    test al, 7
    je engine_at_7dc2
    and eax, 7
    cmp eax, 7
    jne engine_at_7dc7
engine_at_7dc2:
    xor byte ptr [esp + 0xc], 0xf
engine_at_7dc7:
    {noimm8s} mov ebx, 1
    mov eax, dword ptr [_qsetmode]
    mov dword ptr [esp + 0x10], ebx
    {noimm8s} cmp eax, 0xc8
    jne engine_at_7e01
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_7dfd
engine_at_7de5:
    mov eax, ecx
    and eax, 3
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    xor ebx, ebx
    out dx, ax
engine_at_7df9:
    mov bl, byte ptr [esi]
    jmp engine_at_7e24
engine_at_7dfd:
    xor ebx, ebx
    jmp engine_at_7df9
engine_at_7e01:
    mov eax, ecx
engine_at_7e03:
    xor edx, edx
    call readpixel16_
    mov dl, byte ptr [esp + 0x14]
    mov ebx, eax
    cmp edx, 1
    jne engine_at_7e24
    test al, 7
    je engine_at_7e21
    and eax, 7
    cmp eax, 7
    jne engine_at_7e24
engine_at_7e21:
    xor bl, 0xf
engine_at_7e24:
    cmp ebx, dword ptr [esp + 0xc]
    {disp32} jne engine_at_7e97
    cmp ecx, ebp
    jge engine_at_7e97
    cmp dword ptr [esp + 0x10], 0x3f
    jge engine_at_7e97
    mov ebx, dword ptr [esp]
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebx
    test edx, edx
    je engine_at_7e97
    mov ebx, dword ptr [esp + 0x10]
    lea eax, [ecx + 1]
    inc ebx
    mov ecx, dword ptr [_qsetmode]
    mov dword ptr [esp + 0x10], ebx
    {noimm8s} cmp ecx, 0xc8
    jne engine_at_7e90
    mov edx, dword ptr [_chainnumpages]
    lea ebx, [esi + 1]
    cmp edx, 2
    jl engine_at_7e82
    mov ecx, eax
    test al, 3
    {disp32} jne engine_at_7de5
    mov esi, ebx
    {disp32} jmp engine_at_7de5
engine_at_7e82:
    mov ecx, eax
    mov esi, ebx
    mov bl, byte ptr [ebx]
    {noimm8s} and ebx, 0xff
    jmp engine_at_7e24
engine_at_7e90:
    mov ecx, eax
    {disp32} jmp engine_at_7e03
engine_at_7e97:
    {noimm8s} mov edx, 0x61
    in al, dx
    {noimm8s} and eax, 0xfc
    out dx, al
    cmp dword ptr [esp + 0x10], 1
    jg engine_at_7eb4
    {noimm8s} cmp dword ptr [esp + 0xc], 0xc0
    jl engine_at_7ef8
engine_at_7eb4:
    mov al, byte ptr [esp + 0x10]
    inc edi
    or al, 0xc0
    mov byte ptr [edi + _dotp + 4799], al
    {noimm8s} cmp edi, 0x1000
    jne engine_at_7ef8
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    call write_
    xor edi, edi
    {noimm8s} cmp eax, 0x1000
    jge engine_at_7ef8
engine_at_7ee5:
    mov eax, dword ptr [esp + 8]
    call close_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_8040
engine_at_7ef8:
    inc edi
    mov al, byte ptr [esp + 0xc]
    mov byte ptr [edi + _dotp + 4799], al
    {noimm8s} cmp edi, 0x1000
    {disp32} jne engine_at_7d35
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    call write_
    xor edi, edi
    {noimm8s} cmp eax, 0x1000
    {disp32} jge engine_at_7d35
    jmp engine_at_7ee5
engine_at_7f31:
    inc edi
    mov byte ptr [edi + _dotp + 4799], 0xc
    {noimm8s} cmp edi, 0x1000
    jne engine_at_7f5d
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    call write_
    xor edi, edi
    {noimm8s} cmp eax, 0x1000
    jl engine_at_7ee5
engine_at_7f5d:
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    jne engine_at_7fb8
    {noimm8s} mov edx, 0x3c7
    xor eax, eax
    out dx, al
    xor ecx, ecx
    jmp engine_at_7fae
engine_at_7f75:
    {noimm8s} mov edx, 0x3c9
    in al, dx
    inc edi
    shl al, 2
    mov byte ptr [edi + _dotp + 4799], al
    {noimm8s} cmp edi, 0x1000
    jne engine_at_7fad
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    call write_
    xor edi, edi
    {noimm8s} cmp eax, 0x1000
    {disp32} jl engine_at_7ee5
engine_at_7fad:
    inc ecx
engine_at_7fae:
    {noimm8s} cmp ecx, 0x300
    jl engine_at_7f75
    jmp engine_at_800a
engine_at_7fb8:
    xor ecx, ecx
    jmp engine_at_8002
engine_at_7fbc:
    lea eax, [edi + 1]
    cmp ecx, 0x30
    jge engine_at_7fcf
    mov dl, byte ptr [ecx + _vgapal16]
    shl dl, 2
    jmp engine_at_7fd1
engine_at_7fcf:
    xor dl, dl
engine_at_7fd1:
    mov byte ptr [edi + _tempbuf], dl
    mov edi, eax
    {noimm8s} cmp edi, 0x1000
    jne engine_at_8001
    {noimm8s} mov ebx, 0x1000
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    call write_
    xor edi, edi
    {noimm8s} cmp eax, 0x1000
    {disp32} jl engine_at_7ee5
engine_at_8001:
    inc ecx
engine_at_8002:
    {noimm8s} cmp ecx, 0x300
    jl engine_at_7fbc
engine_at_800a:
    test edi, edi
    jle engine_at_8026
    {noimm8s} mov edx, OFFSET FLAT:_tempbuf
    mov eax, dword ptr [esp + 8]
    mov ebx, edi
    call write_
    cmp eax, edi
    {disp32} jl engine_at_7ee5
engine_at_8026:
    mov eax, dword ptr [esp + 8]
    call close_
    mov dx, word ptr [_capturecount]
    inc edx
    xor eax, eax
    mov word ptr [_capturecount], dx
engine_at_8040:
    add esp, 0x18
    {disp32} jmp engine_at_0d15
inside_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push eax
    push edx
    mov eax, ebx
    test bx, bx
    jl engine_at_8061
    cmp bx, word ptr [_numsectors]
    jl engine_at_806b
engine_at_8061:
    {noimm8s} mov edx, 0xffffffff
    {disp32} jmp engine_at_810a
engine_at_806b:
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    xor eax, eax
    mov ax, word ptr [edx + _sector]
    xor bl, bl
    shl eax, 5
    mov dx, word ptr [edx + _sector + 2]
    {noimm8s} add eax, OFFSET FLAT:_wall
    {noimm8s} and edx, 0xffff
    jmp engine_at_80fb
engine_at_809c:
    mov esi, dword ptr [esp]
    mov edi, dword ptr [esp]
    movsx edx, word ptr [eax + 8]
    mov ecx, dword ptr [eax + 4]
    shl edx, 5
    sub ecx, esi
    mov esi, dword ptr [edx + _wall + 4]
    sub esi, edi
    mov edi, ecx
    xor edi, esi
    test edi, edi
    jge engine_at_80f3
    mov ebp, dword ptr [esp + 4]
    mov edi, dword ptr [eax]
    mov edx, dword ptr [edx + _wall]
    sub edi, ebp
    sub edx, ebp
    mov ebp, edi
    xor ebp, edx
    test ebp, ebp
    jge engine_at_80ec
    imul edi, esi
    imul edx, ecx
    cmp edi, edx
    setl dl
    cmp ecx, esi
    setl dh
    xor dl, dh
    xor bl, dl
    jmp engine_at_80f3
engine_at_80ec:
    test edi, edi
    jl engine_at_80f3
    xor bl, 1
engine_at_80f3:
    mov edx, dword ptr [esp + 8]
    dec edx
    add eax, 0x20
engine_at_80fb:
    mov dword ptr [esp + 8], edx
    cmp dword ptr [esp + 8], 0
    jg engine_at_809c
    xor edx, edx
    mov dl, bl
engine_at_810a:
    mov eax, edx
engine_at_810c:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
getangle_:
    push ebx
    push ecx
    mov ebx, eax
    mov ecx, edx
    or eax, edx
    {disp32} je engine_at_81fd
    test ebx, ebx
    jne engine_at_813b
    test edx, edx
    setl al
    {noimm8s} and eax, 0xff
    shl eax, 0xa
    {noimm8s} add eax, 0x200
    pop ecx
    pop ebx
    ret
engine_at_813b:
    test edx, edx
    jne engine_at_814f
    test ebx, ebx
    setl al
    {noimm8s} and eax, 0xff
    shl eax, 0xa
    pop ecx
    pop ebx
    ret
engine_at_814f:
    cmp ebx, edx
    jne engine_at_8168
    test edx, edx
    setl al
    {noimm8s} and eax, 0xff
    shl eax, 0xa
    {noimm8s} add eax, 0x100
    pop ecx
    pop ebx
    ret
engine_at_8168:
    mov eax, edx
    neg eax
    cmp ebx, eax
    jne engine_at_8185
    test eax, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 0xa
    {noimm8s} add eax, 0x300
    pop ecx
    pop ebx
    ret
engine_at_8185:
    mov eax, ebx
    test eax, eax
    jns engine_at_818d
    neg eax
engine_at_818d:
    mov edx, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_8197
    neg eax
engine_at_8197:
    cmp edx, eax
    jle engine_at_81bb
    mov edx, ecx
    shl edx, 2
    add edx, ecx
    shl edx, 5
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    movsx edx, word ptr [eax*2 + _radarang + 320]
    sar edx, 6
    test ebx, ebx
    jmp engine_at_81e6
engine_at_81bb:
    mov edx, ebx
    shl edx, 2
    add edx, ebx
    shl edx, 5
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    {noimm8s} mov edx, 0xa0
    sub edx, eax
    movsx eax, word ptr [edx*2 + _radarang]
    sar eax, 6
    lea edx, [eax + 0x200]
    test ecx, ecx
engine_at_81e6:
    setl al
    {noimm8s} and eax, 0xff
    shl eax, 0xa
    add eax, edx
    {noimm8s} add eax, 0x800
    {noimm8s} and eax, 0x7ff
engine_at_81fd:
    pop ecx
    pop ebx
    ret
ksqrt_:
    push ebx
    push ecx
    push edx
    test eax, eax
    jns engine_at_8209
    neg eax
engine_at_8209:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_821b
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_822f
engine_at_821b:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_822f:
    sar eax, 0xa
    pop edx
    pop ecx
    pop ebx
    ret
krecip_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    test eax, eax
    jns engine_at_8241
    neg eax
engine_at_8241:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_8269
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_8274
engine_at_8269:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_8274:
    test edx, edx
    jns engine_at_827a
    neg eax
engine_at_827a:
    pop edx
    pop ecx
    pop ebx
    ret
initksqrt_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    xor edi, edi
    {disp32} jmp engine_at_8301
engine_at_828a:
    mov esi, edi
    {noimm8s} mov ecx, 0x80
    shl esi, 0x14
engine_at_8294:
    mov eax, esi
    xor edx, edx
    div ecx
    mov ebx, ecx
    add ecx, eax
    shr ecx, 1
    mov eax, ebx
    sub eax, ecx
    inc eax
    cmp eax, 2
    ja engine_at_8294
    mov ebx, ecx
    imul ebx, ecx
    sub ebx, esi
engine_at_82b1:
    mov eax, ebx
    lea edx, [ecx + ecx]
    sub eax, edx
    inc eax
    test eax, eax
    jns engine_at_82bf
    neg eax
engine_at_82bf:
    mov esi, eax
    mov eax, ebx
    test eax, eax
    jns engine_at_82c9
    neg eax
engine_at_82c9:
    cmp esi, eax
    jge engine_at_82d7
    mov eax, edx
    neg eax
    inc eax
    dec ecx
    add ebx, eax
    jmp engine_at_82b1
engine_at_82d7:
    lea esi, [ecx + ecx]
    lea eax, [ebx + esi + 1]
    test eax, eax
    jns engine_at_82e4
    neg eax
engine_at_82e4:
    mov edx, eax
    mov eax, ebx
    test eax, eax
    jns engine_at_82ee
    neg eax
engine_at_82ee:
    cmp edx, eax
    jge engine_at_82f8
    inc esi
    inc ecx
    add ebx, esi
    jmp engine_at_82d7
engine_at_82f8:
    inc edi
    mov word ptr [edi*2 + _rx1 + 8190], cx
engine_at_8301:
    {noimm8s} cmp edi, 0x800
    jb engine_at_828a
    {disp32} jmp engine_at_630a
copytilepiece_:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    push ebx
    push ecx
    movsx ebx, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr [esp + 0xc], ebx
    movsx ebx, word ptr [eax*2 + _tilesizx]
    mov dword ptr [esp + 0x10], ebx
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov ebx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x1c], eax
    test ebx, ebx
    {disp32} jle engine_at_8455
    cmp dword ptr [esp + 0x20], 0
    {disp32} jle engine_at_8455
    cmp dword ptr [esp + 0x10], 0
    {disp32} jle engine_at_8455
    test eax, eax
    {disp32} jle engine_at_8455
    mov eax, dword ptr [esp + 8]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_838d
    movsx eax, word ptr [esp + 8]
    call loadtile_
engine_at_838d:
    mov eax, dword ptr [esp + 0x38]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_83a5
    movsx eax, word ptr [esp + 0x38]
    call loadtile_
engine_at_83a5:
    xor ecx, ecx
    mov dword ptr [esp + 0x18], edx
    mov dword ptr [esp + 0x14], ecx
    {disp32} jmp engine_at_8448
engine_at_83b4:
    mov eax, dword ptr [esp + 4]
    xor edx, edx
    {disp32} jmp engine_at_8427
engine_at_83bf:
    mov ebx, dword ptr [esp + 0x3c]
    mov esi, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x40]
    add ebx, esi
    add ecx, edx
    test ebx, ebx
    jl engine_at_841b
    test ecx, ecx
    jl engine_at_841b
    cmp ebx, dword ptr [esp + 0x10]
    jge engine_at_841b
    cmp ecx, dword ptr [esp + 0x1c]
    jge engine_at_841b
    mov edi, dword ptr [esp + 0x18]
    imul edi, dword ptr [esp + 0x20]
    imul ebx, dword ptr [esp + 0x1c]
    mov esi, dword ptr [esp + 8]
    mov esi, dword ptr [esi*4 + _waloff]
    add esi, edi
    mov edi, dword ptr [esp + 0x38]
    add ebx, dword ptr [edi*4 + _waloff]
    add ecx, ebx
    mov bl, byte ptr [esi + eax]
    movzx esi, bl
    {noimm8s} cmp esi, 0xff
    je engine_at_841b
    mov byte ptr [ecx], bl
engine_at_841b:
    mov ebx, dword ptr [esp + 0x20]
    inc eax
    cmp eax, ebx
    jl engine_at_8426
    xor eax, eax
engine_at_8426:
    inc edx
engine_at_8427:
    cmp edx, dword ptr [esp + 0x34]
    jl engine_at_83bf
    mov ebp, dword ptr [esp + 0x18]
    inc ebp
    mov edx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x18], ebp
    cmp ebp, edx
    jl engine_at_8444
    xor ebx, ebx
    mov dword ptr [esp + 0x18], ebx
engine_at_8444:
    inc dword ptr [esp + 0x14]
engine_at_8448:
    mov eax, dword ptr [esp + 0x14]
    cmp eax, dword ptr [esp]
    {disp32} jl engine_at_83b4
engine_at_8455:
    add esp, 0x24
engine_at_8458:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x10
printext_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    push ebx
    mov edx, ecx
    movsx eax, cx
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_847b
    call loadtile_
engine_at_847b:
    movsx eax, dx
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, dx
    mov eax, dword ptr [eax*4 + _waloff]
    mov esi, dword ptr [_chainnumpages]
    mov dword ptr [esp + 0x14], eax
    cmp esi, 2
    jl engine_at_84b1
    {noimm8s} mov dword ptr [esp + 0xc], 0xa0000
engine_at_84b1:
    xor ebp, ebp
    mov dword ptr [esp + 0x10], ebp
    {disp32} jmp engine_at_86a4
engine_at_84bc:
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_84fc
    mov ebx, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0xc]
    mov ecx, dword ptr [eax + _ylookup]
    mov al, byte ptr [esp + 8]
    sar ebx, 2
    and al, 3
    add ebx, ecx
    mov byte ptr [esp + 0x24], al
    mov ax, word ptr [_ylookup + 4]
    add ebp, ebx
    mov dword ptr [esp + 0x1c], eax
    {disp32} jmp engine_at_8573
engine_at_84fc:
    mov esi, dword ptr [esp + 8]
    mov ebp, dword ptr [eax + _ylookup]
    mov ax, word ptr [_xdim]
    mov edi, dword ptr [_frameplace]
    mov dword ptr [esp + 0x1c], eax
    xor eax, eax
    add ebp, esi
    mov al, byte ptr [_vidoption]
    add ebp, edi
    cmp eax, 2
    jne engine_at_8539
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x10]
    shl eax, 4
    add eax, edx
    {noimm8s} mov edx, 0x3cd
    out dx, al
engine_at_8539:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_8556
    mov eax, dword ptr [esp + 0x10]
    shl eax, 0xc
    {noimm8s} mov edx, 0x3ce
    add eax, 9
    out dx, ax
engine_at_8556:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_8573
    mov eax, dword ptr [esp + 0x10]
    shl eax, 8
    {noimm8s} mov edx, 0x3d4
    add eax, 0x35
    out dx, ax
engine_at_8573:
    xor edx, edx
    mov dword ptr [esp + 0x18], edx
engine_at_8579:
    movsx eax, word ptr [esp + 0x18]
    add eax, dword ptr [esp]
    mov dl, byte ptr [eax]
    test dl, dl
    {disp32} je engine_at_8688
    mov al, dl
    {noimm8s} and eax, 0xff
    mov edx, dword ptr [esp + 0x14]
    mov ebx, eax
    xor ecx, ecx
    and ebx, 0xf
    sar eax, 4
    shl ebx, 9
    shl eax, 3
    add ebx, edx
    mov dword ptr [esp + 0x20], ecx
    add ebx, eax
    {disp32} jmp engine_at_8671
engine_at_85b3:
    mov ecx, dword ptr [_chainnumpages]
    mov esi, ebp
    cmp ecx, 2
    jl engine_at_85d8
    mov cl, byte ptr [esp + 0x24]
    {noimm8s} mov eax, 0x100
    and cl, 3
    shl eax, cl
    {noimm8s} mov edx, 0x3c4
    add eax, 2
    out dx, ax
engine_at_85d8:
    xor eax, eax
    mov al, byte ptr [esp + 0x38]
    {noimm8s} cmp eax, 0xff
    jne engine_at_860e
    xor edx, edx
    jmp engine_at_8604
engine_at_85e9:
    mov al, byte ptr [ebx]
    {noimm8s} and eax, 0xff
    {noimm8s} cmp eax, 0xff
    je engine_at_85fb
    mov edi, esi
    mov byte ptr [edi], al
engine_at_85fb:
    movsx eax, word ptr [esp + 0x1c]
    inc ebx
    inc edx
    add esi, eax
engine_at_8604:
    movsx eax, dx
    cmp eax, 8
    jl engine_at_85e9
    jmp engine_at_863e
engine_at_860e:
    xor edx, edx
    jmp engine_at_8636
engine_at_8612:
    mov al, byte ptr [ebx]
    xor ecx, ecx
    mov cl, al
    {noimm8s} cmp ecx, 0xff
    jne engine_at_8624
    mov al, byte ptr [esp + 0x38]
engine_at_8624:
    {noimm8s} and eax, 0xff
    mov edi, esi
    mov byte ptr [edi], al
    inc ebx
    movsx eax, word ptr [esp + 0x1c]
    inc edx
    add esi, eax
engine_at_8636:
    movsx eax, dx
    cmp eax, 8
    jl engine_at_8612
engine_at_863e:
    mov esi, dword ptr [_chainnumpages]
    lea eax, [ebp + 1]
    cmp esi, 2
    jl engine_at_8663
    mov dh, byte ptr [esp + 0x24]
    inc dh
    mov byte ptr [esp + 0x24], dh
    mov dl, dh
    xor ecx, ecx
    and dl, 3
    mov cl, dl
    test ecx, ecx
    jne engine_at_8665
engine_at_8663:
    mov ebp, eax
engine_at_8665:
    mov edi, dword ptr [esp + 0x20]
    inc edi
    add ebx, 0x38
    mov dword ptr [esp + 0x20], edi
engine_at_8671:
    movsx eax, word ptr [esp + 0x20]
    cmp eax, 8
    {disp32} jl engine_at_85b3
    inc dword ptr [esp + 0x18]
    {disp32} jmp engine_at_8579
engine_at_8688:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_86a0
    mov ebp, dword ptr [esp + 0xc]
    mov eax, dword ptr [_chainsiz]
    add ebp, eax
    mov dword ptr [esp + 0xc], ebp
engine_at_86a0:
    inc dword ptr [esp + 0x10]
engine_at_86a4:
    mov eax, dword ptr [esp + 0x10]
    cmp eax, dword ptr [_numpages]
    {disp32} jl engine_at_84bc
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jne engine_at_86d6
    mov eax, dword ptr [_page]
    mov ebx, dword ptr [_page]
    shl eax, 4
    {noimm8s} mov edx, 0x3cd
    add eax, ebx
    out dx, al
engine_at_86d6:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_86f4
    mov eax, dword ptr [_page]
    shl eax, 0xc
    {noimm8s} mov edx, 0x3ce
    add eax, 9
    out dx, ax
engine_at_86f4:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_8712
    mov eax, dword ptr [_page]
    shl eax, 8
    {noimm8s} mov edx, 0x3d4
    add eax, 0x35
    out dx, ax
engine_at_8712:
    add esp, 0x28
engine_at_8715:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
drawmasks_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x20
    cmp dword ptr [_chainnumpages], 0
    jle engine_at_8738
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0x3c4
    out dx, al
engine_at_8738:
    mov eax, dword ptr [_spritesortcnt]
    dec eax
    mov dword ptr [esp + 0x10], eax
    {disp32} jmp engine_at_8862
engine_at_8747:
    imul ecx, ebx, 0x2b
    mov edi, dword ptr [_globalposx]
    mov eax, dword ptr [ecx + _tsprite]
    sub eax, edi
    mov ebp, dword ptr [_globalposy]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [ecx + _tsprite + 4]
    mov ebx, dword ptr [_cosglobalang]
    sub eax, ebp
    mov edi, dword ptr [_singlobalang]
    mov dword ptr [esp + 4], eax
    mov esi, eax
    mov eax, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0x10]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 6
    shl ebp, 2
    mov dword ptr [esp + 0xc], eax
    mov dword ptr [esp], eax
    {noimm8s} cmp eax, 0x400
    jle engine_at_87e6
    mov esi, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 4]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 6
    mov ebx, dword ptr [_xdimen]
    mov esi, dword ptr [esp + 0xc]
    shl ebx, 7
    mov ecx, esi
    add eax, esi
    imul ebx
    idiv ecx
    mov dword ptr [ebp + _spritesx], eax
    jmp engine_at_8850
engine_at_87e6:
    mov ax, word ptr [ecx + _tsprite + 12]
    xor ah, ah
    and al, 0x30
    cwde
    test eax, eax
    jne engine_at_8850
    mov edx, dword ptr [_spritesortcnt]
    dec edx
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_spritesortcnt], edx
    cmp eax, edx
    je engine_at_885e
    imul esi, edx, 0x2b
    {noimm8s} mov edi, OFFSET FLAT:_tsprite
    add edi, ecx
    {noimm8s} mov ecx, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_tsprite
    test cl, 1
    je engine_at_8826
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_8826:
    shr ecx, 2
    jae engine_at_882d
    movsw word ptr es:[edi], word ptr [esi]
engine_at_882d:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [_spritesortcnt]
    mov edx, dword ptr [eax*4 + _spritesx]
    mov eax, dword ptr [eax*4 + _spritesy]
    mov dword ptr [ebp + _spritesx], edx
    mov dword ptr [ebp + _spritesy], eax
    jmp engine_at_885e
engine_at_8850:
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp]
    mov dword ptr [eax*4 + _spritesy], edx
engine_at_885e:
    dec dword ptr [esp + 0x10]
engine_at_8862:
    mov ebx, dword ptr [esp + 0x10]
    test ebx, ebx
    {disp32} jge engine_at_8747
    {noimm8s} mov ecx, OFFSET FLAT:_tsprite + 43989
    mov eax, dword ptr [_spritesortcnt]
    mov dword ptr [esp + 0x14], ecx
    mov dword ptr [esp + 0x18], eax
engine_at_8880:
    mov ebp, dword ptr [esp + 0x18]
    cmp ebp, 1
    {disp32} jle engine_at_8b81
    mov eax, ebp
    xor edx, edx
    sar eax, 1
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x18], eax
    {disp32} jmp engine_at_8a36
engine_at_88a0:
    mov ebp, ecx
    {disp32} jmp engine_at_8a2a
engine_at_88a7:
    mov eax, dword ptr [esp + 0x18]
    add eax, ebp
    mov ecx, dword ptr [ebp*4 + _spritesy]
    sub ecx, dword ptr [eax*4 + _spritesy]
    test ecx, ecx
    {disp32} jl engine_at_8a32
    imul ebx, ebp, 0x2b
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_tsprite
    {noimm8s} add ebx, OFFSET FLAT:_tsprite
    add edx, eax
    test ecx, ecx
    {disp32} jne engine_at_899a
    movsx ecx, word ptr [ebx + 0x23]
    movsx eax, word ptr [edx + 0x23]
    sub ecx, eax
    test ecx, ecx
    {disp32} jl engine_at_8a32
    {disp32} jne engine_at_899a
    mov ax, word ptr [ebx + 0xc]
    xor ah, ah
    and al, 0x30
    cwde
    cmp eax, 0x20
    jne engine_at_8951
    mov edi, dword ptr [_globalposz]
    mov eax, dword ptr [edx + 8]
    sub eax, edi
    mov dword ptr [esp + 0x1c], eax
    mov ax, word ptr [edx + 0xc]
    xor ah, ah
    and al, 0x30
    mov ecx, dword ptr [ebx + 8]
    cwde
    sub ecx, edi
    cmp eax, 0x20
    je engine_at_892e
    {noimm8s} sub dword ptr [esp + 0x1c], 0x100
engine_at_892e:
    cmp ecx, dword ptr [esp + 0x1c]
    setl al
    mov esi, eax
    {noimm8s} and esi, 0xff
    test ecx, ecx
    setl al
    {noimm8s} and eax, 0xff
    cmp eax, esi
    {disp32} jne engine_at_8a32
    jmp engine_at_899a
engine_at_8951:
    mov ax, word ptr [edx + 0xc]
    xor ah, ah
    and al, 0x30
    cwde
    cmp eax, 0x20
    jne engine_at_899a
    mov edi, dword ptr [_globalposz]
    mov eax, dword ptr [ebx + 8]
    sub eax, edi
    lea ecx, [eax - 0x100]
    mov eax, dword ptr [edx + 8]
    sub eax, edi
    mov dword ptr [esp + 0x1c], eax
    mov esi, eax
    cmp ecx, eax
    setg al
    mov ecx, eax
    {noimm8s} and ecx, 0xff
    test esi, esi
    setl al
    {noimm8s} and eax, 0xff
    cmp eax, ecx
    {disp32} je engine_at_8a32
engine_at_899a:
    {noimm8s} mov ecx, 0x2b
    mov edi, dword ptr [esp + 0x14]
    mov esi, ebx
    test cl, 1
    je engine_at_89ab
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_89ab:
    shr ecx, 2
    jae engine_at_89b2
    movsw word ptr es:[edi], word ptr [esi]
engine_at_89b2:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov ecx, 0x2b
    mov edi, ebx
    mov esi, edx
    test cl, 1
    je engine_at_89c3
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_89c3:
    shr ecx, 2
    jae engine_at_89ca
    movsw word ptr es:[edi], word ptr [esi]
engine_at_89ca:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov ecx, 0x2b
    mov esi, dword ptr [esp + 0x14]
    mov ebx, dword ptr [esp + 0x18]
    mov edi, edx
    add ebx, ebp
    test cl, 1
    je engine_at_89e3
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_89e3:
    shr ecx, 2
    jae engine_at_89ea
    movsw word ptr es:[edi], word ptr [esi]
engine_at_89ea:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov edi, dword ptr [esp + 0x18]
    mov ecx, dword ptr [ebx*4 + _spritesx]
    mov eax, dword ptr [ebp*4 + _spritesx]
    mov dword ptr [ebp*4 + _spritesx], ecx
    mov ecx, dword ptr [ebx*4 + _spritesy]
    mov dword ptr [ebx*4 + _spritesx], eax
    mov eax, dword ptr [ebp*4 + _spritesy]
    mov dword ptr [ebp*4 + _spritesy], ecx
    sub ebp, edi
    mov dword ptr [ebx*4 + _spritesy], eax
engine_at_8a2a:
    test ebp, ebp
    {disp32} jge engine_at_88a7
engine_at_8a32:
    inc dword ptr [esp + 0x10]
engine_at_8a36:
    mov ebx, dword ptr [esp + 0x18]
    mov eax, dword ptr [_spritesortcnt]
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    cmp eax, ecx
    {disp32} jg engine_at_88a0
    {disp32} jmp engine_at_8880
engine_at_8a52:
    {noimm8s} mov esi, 0xffffffff
    mov eax, dword ptr [_spritesortcnt]
    xor edi, edi
    mov dword ptr [esp + 0x1c], esi
    sub eax, 2
    mov dword ptr [esp + 0x18], edi
    mov dword ptr [esp + 0x10], eax
    jmp engine_at_8ad3
engine_at_8a6f:
    mov eax, ecx
    mov edx, dword ptr [ebx*4 + _spritesx]
    shl eax, 2
    sar edx, 8
    cmp edx, dword ptr [eax + _xb1]
    jl engine_at_8acf
    cmp edx, dword ptr [eax + _xb2]
    jg engine_at_8acf
    imul ebx, ebx, 0x2b
    {noimm8s} mov eax, OFFSET FLAT:_tsprite
    movsx edx, word ptr [ecx*2 + _thewall]
    add eax, ebx
    call spritewallfront_
    test eax, eax
    jne engine_at_8acf
    mov eax, dword ptr [esp + 0x10]
    call drawsprite_
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} mov esi, 0xffffffff
    inc eax
    mov word ptr [ebx + _tsprite + 31], si
    mov dword ptr [esp + 0x18], eax
engine_at_8acf:
    dec dword ptr [esp + 0x10]
engine_at_8ad3:
    mov ebx, dword ptr [esp + 0x10]
    test ebx, ebx
    jge engine_at_8a6f
    mov ecx, dword ptr [esp + 0x1c]
    test ecx, ecx
    {disp32} jl engine_at_8b6e
    mov dword ptr [esp + 0x10], ecx
    jmp engine_at_8b52
engine_at_8aed:
    imul eax, eax, 0x2b
    cmp word ptr [eax + _tsprite + 31], 0
    jl engine_at_8b4e
    mov edx, dword ptr [esp + 0x10]
    mov edi, dword ptr [esp + 0x1c]
    cmp edx, edi
    jle engine_at_8b4a
    mov ebp, edi
    imul edi, edi, 0x2b
    {noimm8s} mov esi, OFFSET FLAT:_tsprite
    {noimm8s} mov ecx, 0x2b
    add esi, eax
    {noimm8s} add edi, OFFSET FLAT:_tsprite
    test cl, 1
    je engine_at_8b23
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_8b23:
    shr ecx, 2
    jae engine_at_8b2a
    movsw word ptr es:[edi], word ptr [esi]
engine_at_8b2a:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, ebp
    mov ebx, dword ptr [edx*4 + _spritesx]
    mov edx, dword ptr [edx*4 + _spritesy]
    mov dword ptr [eax*4 + _spritesx], ebx
    mov dword ptr [eax*4 + _spritesy], edx
engine_at_8b4a:
    inc dword ptr [esp + 0x1c]
engine_at_8b4e:
    inc dword ptr [esp + 0x10]
engine_at_8b52:
    mov eax, dword ptr [esp + 0x10]
    mov ebx, dword ptr [_spritesortcnt]
    cmp eax, ebx
    jl engine_at_8aed
    mov eax, dword ptr [esp + 0x18]
    mov ecx, ebx
    sub ecx, eax
    mov dword ptr [_spritesortcnt], ecx
engine_at_8b6e:
    mov ax, word ptr [_maskwallcnt]
    dec eax
    mov word ptr [_maskwallcnt], ax
    cwde
    call drawmaskwall_
engine_at_8b81:
    mov ebx, dword ptr [_spritesortcnt]
    test ebx, ebx
    jle engine_at_8bd8
    mov dx, word ptr [_maskwallcnt]
    test dx, dx
    jle engine_at_8bd8
    lea eax, [ebx - 1]
    imul eax, eax, 0x2b
    movsx ecx, dx
    movsx ecx, word ptr [ecx*2 + _uwall + 3198]
    movsx edx, word ptr [ecx*2 + _thewall]
    {noimm8s} add eax, OFFSET FLAT:_tsprite
    call spritewallfront_
    test eax, eax
    {disp32} jne engine_at_8a52
    mov ebp, dword ptr [_spritesortcnt]
    dec ebp
    mov eax, ebp
    mov dword ptr [_spritesortcnt], ebp
    call drawsprite_
    jmp engine_at_8b81
engine_at_8bd8:
    mov eax, dword ptr [_spritesortcnt]
    test eax, eax
    jle engine_at_8bf3
    lea edx, [eax - 1]
    mov eax, edx
    mov dword ptr [_spritesortcnt], edx
    call drawsprite_
    jmp engine_at_8bd8
engine_at_8bf3:
    mov bx, word ptr [_maskwallcnt]
    test bx, bx
    jle engine_at_8c13
    mov ecx, ebx
    dec ecx
    movsx eax, cx
    mov word ptr [_maskwallcnt], cx
    call drawmaskwall_
    jmp engine_at_8bf3
engine_at_8c13:
    add esp, 0x20
    {disp32} jmp engine_at_6309
drawmaskwall_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x20
    movsx ebp, ax
    movsx ebp, word ptr [ebp*2 + _maskwall]
    movsx edx, word ptr [ebp*2 + _thewall]
    movsx eax, word ptr [ebp*2 + _thesector]
    mov dword ptr [esp + 0x14], edx
    mov dword ptr [esp], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 10]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov dword ptr [esp + 0xc], edx
    shl eax, 2
    mov ecx, dword ptr [esp + 0xc]
    add eax, ebx
    mov esi, dword ptr [ecx + 0xc]
    mov edx, dword ptr [eax + _sector + 12]
    cmp edx, esi
    jle engine_at_8c8c
    mov eax, edx
    jmp engine_at_8c8e
engine_at_8c8c:
    mov eax, esi
engine_at_8c8e:
    mov dword ptr [esp + 8], eax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add eax, ebx
    mov ebx, dword ptr [esp + 0xc]
    mov edx, dword ptr [eax + _sector + 16]
    mov edi, dword ptr [ebx + 0x10]
    cmp edx, edi
    jge engine_at_8cb3
    mov eax, edx
    jmp engine_at_8cb5
engine_at_8cb3:
    mov eax, edi
engine_at_8cb5:
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 4], eax
    cmp eax, edx
    {disp32} jle engine_at_8c13
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    movzx edi, byte ptr [eax + _wall + 22]
    mov eax, dword ptr [ebp*4 + _ry1]
    neg eax
    imul eax, edi
    mov ebx, dword ptr [_xdimen]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [ebp*4 + _rx1]
    imul ebx
    shrd eax, edx, 2
    mov edx, dword ptr [_halfxdimen]
    mov esi, eax
    mov eax, dword ptr [ebp*4 + _xb1]
    mov ebx, dword ptr [ebp*4 + _ry1]
    sub eax, edx
    imul ebx
    shrd eax, edx, 1
    sub esi, eax
    imul edi, esi
    mov ebx, dword ptr [ebp*4 + _ry1]
    mov eax, dword ptr [ebp*4 + _ry2]
    sub eax, ebx
    sar eax, 1
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [ebp*4 + _rx1]
    mov esi, dword ptr [ebp*4 + _rx2]
    mov ebx, dword ptr [_xdimen]
    sub eax, esi
    imul ebx
    shrd eax, edx, 3
    mov edx, dword ptr [_halfxdimen]
    mov esi, eax
    mov eax, dword ptr [ebp*4 + _xb1]
    mov ebx, dword ptr [esp + 0x18]
    sub eax, edx
    imul ebx
    shrd eax, edx, 1
    mov ecx, dword ptr [ebp*4 + _xb1]
    jmp engine_at_8d99
engine_at_8d6f:
    test esi, esi
    je engine_at_8d8c
    mov ebx, esi
    mov eax, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov dword ptr [ecx*4 + _lwall], eax
engine_at_8d8c:
    mov ebx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x18]
    add ecx, 2
    add edi, ebx
engine_at_8d99:
    add esi, eax
    mov eax, ebp
    shl eax, 2
    mov edx, dword ptr [eax + _xb2]
    inc edx
    cmp ecx, edx
    jle engine_at_8d6f
    mov ecx, dword ptr [eax + _xb1]
    inc ecx
    jmp engine_at_8dce
engine_at_8db4:
    mov edx, dword ptr [ecx*4 + _xdimenscale]
    add edx, dword ptr [ecx*4 + _lwall + 4]
    add ecx, 2
    sar edx, 1
    mov dword ptr [ecx*4 + _ydimen], edx
engine_at_8dce:
    mov eax, ebp
    shl eax, 2
    cmp ecx, dword ptr [eax + _xb2]
    jle engine_at_8db4
    mov eax, dword ptr [eax + _xb1]
    shl eax, 2
    cmp dword ptr [eax + _lwall], 0
    jge engine_at_8df5
    xor ecx, ecx
    mov dword ptr [eax + _lwall], ecx
engine_at_8df5:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    cmp byte ptr [eax + _wall + 22], 0
    jbe engine_at_8e2e
    mov edx, dword ptr [ebp*4 + _xb2]
    mov al, byte ptr [eax + _wall + 22]
    shl edx, 2
    {noimm8s} and eax, 0xff
    mov esi, dword ptr [edx + _lwall]
    shl eax, 9
    cmp eax, esi
    jg engine_at_8e2e
    dec eax
    mov dword ptr [edx + _lwall], eax
engine_at_8e2e:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    mov dx, word ptr [eax + _wall + 20]
    xor dh, dh
    and dl, 8
    movsx edx, dx
    test edx, edx
    jle engine_at_8e7e
    mov al, byte ptr [eax + _wall + 22]
    {noimm8s} and eax, 0xff
    shl eax, 9
    mov ecx, dword ptr [ebp*4 + _xb1]
    lea esi, [eax - 1]
    jmp engine_at_8e75
engine_at_8e62:
    mov edx, esi
    mov ebx, dword ptr [ecx*4 + _lwall]
    inc ecx
    sub edx, ebx
    mov dword ptr [ecx*4 + _xdimenscale], edx
engine_at_8e75:
    cmp ecx, dword ptr [ebp*4 + _xb2]
    jle engine_at_8e62
engine_at_8e7e:
    mov eax, dword ptr [_xdimenscale]
    mov ebx, dword ptr [ebp*4 + _yb1]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov edi, eax
    mov ebx, dword ptr [ebp*4 + _yb2]
    mov eax, dword ptr [_xdimenscale]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov edx, eax
    mov esi, dword ptr [ebp*4 + _xb1]
    mov eax, dword ptr [ebp*4 + _xb2]
    sub eax, esi
    sub edx, edi
    lea ebx, [eax + 1]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ebx, dword ptr [esp + 8]
    mov esi, eax
    mov eax, dword ptr [_globalposz]
    mov edx, ebp
    sub ebx, eax
    {noimm8s} mov eax, OFFSET FLAT:_uwall
    call owallmost_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [_globalposz]
    {noimm8s} mov eax, OFFSET FLAT:_dwall
    sub ebx, edx
    mov edx, ebp
    call owallmost_
    mov ebx, dword ptr [ebp*4 + _xb1]
    mov edx, edi
    mov eax, ebx
    mov ecx, dword ptr [ebp*4 + _xb2]
    shl eax, 2
    sub ecx, ebx
    {noimm8s} add eax, OFFSET FLAT:_swall
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_8f3f
engine_at_8f28:
    mov dword ptr [eax], edx
    add edx, esi
    mov dword ptr [eax + 4], edx
    add edx, esi
    add eax, 8
    dec ecx
    jne engine_at_8f28
    {noimm8s} test ebx, 1
    je engine_at_8f41
engine_at_8f3f:
    mov dword ptr [eax], edx
engine_at_8f41:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    movsx edx, word ptr [eax + _wall + 20]
    mov ax, word ptr [eax + _wall + 16]
    mov word ptr [_globalpicnum], ax
    cwde
    mov dword ptr [_globalorientation], edx
    {noimm8s} test eax, 0xfffff000
    je engine_at_8f73
    xor edx, edx
    mov word ptr [_globalpicnum], dx
engine_at_8f73:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    xor edx, edx
    mov dl, byte ptr [eax + _wall + 24]
    mov dword ptr [_globalxpanning], edx
    mov al, byte ptr [eax + _wall + 25]
    {noimm8s} and eax, 0xff
    mov dword ptr [_globalypanning], eax
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_8fc0
    movsx edx, word ptr [esp + 0x14]
    {noimm8s} add edx, 0x4000
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_8fc0:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    movsx eax, byte ptr [eax + _wall + 18]
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0xc]
    mov bh, byte ptr [eax + 0x1e]
    test bh, bh
    je engine_at_9000
    mov al, bh
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_9000:
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    mov al, byte ptr [eax + _wall + 19]
    {noimm8s} and eax, 0xff
    mov dword ptr [_globalpal], eax
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, word ptr [_globalshiftval]
    movsx edx, word ptr [eax*2 + _tilesizy]
    {noimm8s} mov eax, 1
    shl eax, cl
    cmp eax, edx
    je engine_at_9051
    inc word ptr [_globalshiftval]
engine_at_9051:
    {noimm8s} mov eax, 0x20
    mov si, word ptr [_globalshiftval]
    sub eax, esi
    mov word ptr [_globalshiftval], ax
    mov eax, dword ptr [esp + 0x14]
    shl eax, 5
    mov al, byte ptr [eax + _wall + 23]
    movsx ecx, word ptr [_globalshiftval]
    {noimm8s} and eax, 0xff
    sub ecx, 0x13
    shl eax, cl
    mov cl, byte ptr [_globalorientation]
    mov dword ptr [_globalyscale], eax
    test cl, 4
    jne engine_at_90a9
    mov edi, dword ptr [esp + 8]
    mov eax, dword ptr [_globalposz]
    mov edx, dword ptr [_globalyscale]
    sub eax, edi
    imul eax, edx
    jmp engine_at_90bd
engine_at_90a9:
    mov ecx, dword ptr [esp + 4]
    mov eax, dword ptr [_globalposz]
    mov esi, dword ptr [_globalyscale]
    sub eax, ecx
    imul eax, esi
engine_at_90bd:
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [_globalypanning]
    mov ebx, dword ptr [_globalzd]
    shl eax, 0x18
    xor ecx, ecx
    add ebx, eax
    mov dword ptr [esp + 0x1c], ecx
    mov dword ptr [_globalzd], ebx
    {disp32} jmp engine_at_9221
engine_at_90e6:
    mov ax, word ptr [esi*2 + _smostwall]
    and ah, 0x3f
    movsx esi, ax
    mov ecx, dword ptr [esi*4 + _xb1]
    mov eax, dword ptr [ebx + _xb2]
    mov edi, dword ptr [esi*4 + _xb2]
    cmp ecx, eax
    {disp32} jg engine_at_921d
    cmp edi, dword ptr [ebx + _xb1]
    {disp32} jl engine_at_921d
    mov edx, ebp
    mov eax, esi
    call wallfront_
    test eax, eax
    {disp32} jne engine_at_921d
    mov eax, dword ptr [ebx + _xb1]
    cmp ecx, eax
    jge engine_at_9139
    mov ecx, eax
engine_at_9139:
    mov eax, ebp
    shl eax, 2
    mov edx, dword ptr [eax + _xb2]
    cmp edi, edx
    jle engine_at_914a
    mov edi, edx
engine_at_914a:
    mov ebx, dword ptr [esp + 0x1c]
    add ebx, ebx
    movsx eax, word ptr [ebx + _smostwall]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x4000
    jb engine_at_917d
    shl esi, 2
    {noimm8s} cmp eax, 0x4000
    jbe engine_at_91b5
    {noimm8s} cmp eax, 0x8000
    {disp32} je engine_at_91ea
    {disp32} jmp engine_at_921d
engine_at_917d:
    test eax, eax
    {disp32} jne engine_at_921d
    cmp ecx, edi
    {disp32} jg engine_at_921d
    mov edx, edi
    sub edx, ecx
    {noimm8s} mov edi, OFFSET FLAT:_dwall
    add edx, edx
    add ecx, ecx
    add edx, 2
    add edi, ecx
    mov ecx, edx
    test cl, 1
    je engine_at_91a7
    stosb byte ptr es:[edi], al
engine_at_91a7:
    shr ecx, 2
    jae engine_at_91ae
    stosw word ptr es:[edi], ax
engine_at_91ae:
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_921d
engine_at_91b5:
    movsx ebx, word ptr [ebx + _smoststart]
    sub ebx, dword ptr [esi + _xb1]
    jmp engine_at_91e4
engine_at_91c4:
    lea eax, [ebx + ecx]
    add eax, eax
    mov si, word ptr [eax + _smost]
    lea edx, [ecx + ecx]
    cmp si, word ptr [edx + _uwall]
    jle engine_at_91e3
    mov word ptr [edx + _uwall], si
engine_at_91e3:
    inc ecx
engine_at_91e4:
    cmp ecx, edi
    jle engine_at_91c4
    jmp engine_at_921d
engine_at_91ea:
    movsx ebx, word ptr [ebx + _smoststart]
    sub ebx, dword ptr [esi + _xb1]
    jmp engine_at_9219
engine_at_91f9:
    lea edx, [ebx + ecx]
    add edx, edx
    mov si, word ptr [edx + _smost]
    lea eax, [ecx + ecx]
    cmp si, word ptr [eax + _dwall]
    jge engine_at_9218
    mov word ptr [eax + _dwall], si
engine_at_9218:
    inc ecx
engine_at_9219:
    cmp ecx, edi
    jle engine_at_91f9
engine_at_921d:
    inc dword ptr [esp + 0x1c]
engine_at_9221:
    mov esi, dword ptr [esp + 0x1c]
    mov ebx, ebp
    movsx eax, word ptr [_smostwallcnt]
    shl ebx, 2
    cmp eax, esi
    {disp32} jg engine_at_90e6
    movsx eax, word ptr [_searchit]
    cmp eax, 1
    jl engine_at_92a2
    mov eax, dword ptr [_searchx]
    cmp eax, dword ptr [ebx + _xb1]
    jl engine_at_92a2
    cmp eax, dword ptr [ebx + _xb2]
    jg engine_at_92a2
    add eax, eax
    mov ebx, dword ptr [_searchy]
    movsx edx, word ptr [eax + _uwall]
    cmp edx, ebx
    jg engine_at_92a2
    movsx eax, word ptr [eax + _dwall]
    cmp eax, ebx
    jl engine_at_92a2
    mov eax, dword ptr [esp]
    mov word ptr [_searchsector], ax
    mov eax, dword ptr [esp + 0x14]
    {noimm8s} mov edi, 4
    mov word ptr [_searchwall], ax
    {noimm8s} mov eax, 1
    mov word ptr [_searchstat], di
    mov word ptr [_searchit], ax
engine_at_92a2:
    mov eax, ebp
    mov ch, byte ptr [_globalorientation]
    shl eax, 2
    test ch, 0x80
    jne engine_at_92dc
    {noimm8s} push OFFSET FLAT:_lwall
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [eax + _xb2]
    mov eax, dword ptr [eax + _xb1]
    call maskwallscan_
    {disp32} jmp engine_at_8c13
engine_at_92dc:
    mov edx, dword ptr [eax + _xb2]
    mov eax, dword ptr [eax + _xb1]
    call transmaskwallscan_
    {disp32} jmp engine_at_8c13
drawsprite_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0xd8
    mov ebx, eax
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_tsprite
    add edx, eax
    mov eax, ebx
    mov dword ptr [esp + 0x74], edx
    mov edx, dword ptr [eax*4 + _spritesx]
    mov eax, dword ptr [eax*4 + _spritesy]
    mov dword ptr [esp + 0x68], eax
    mov eax, dword ptr [esp + 0x74]
    mov ax, word ptr [eax + 0x15]
    mov dword ptr [esp + 0x88], edx
    mov dword ptr [esp + 0xc0], eax
    mov eax, dword ptr [esp + 0x74]
    movsx ebx, word ptr [esp + 0xc0]
    mov ax, word ptr [eax + 0x1f]
    mov dl, byte ptr [ebx*4 + _picanm]
    mov word ptr [esp + 0xbc], ax
    test dl, 0xc0
    je engine_at_9373
    movsx edx, ax
    {noimm8s} add edx, 0x8000
    mov eax, ebx
    call animateoffs_
    add dword ptr [esp + 0xc0], eax
engine_at_9373:
    movsx eax, word ptr [esp + 0xc0]
    add eax, eax
    cmp word ptr [eax + _tilesizx], 0
    {disp32} jle engine_at_be53
    cmp word ptr [eax + _tilesizy], 0
    {disp32} jle engine_at_be53
    cmp word ptr [esp + 0xbc], 0
    {disp32} jl engine_at_be53
    mov eax, dword ptr [esp + 0x74]
    movsx eax, word ptr [eax + 0x21]
    mov dword ptr [esp + 0x84], eax
    mov edx, eax
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov eax, dword ptr [esp + 0x74]
    mov al, byte ptr [eax + 0xc]
    mov byte ptr [esp + 0xd4], al
    mov eax, dword ptr [esp + 0x74]
    mov al, byte ptr [eax + 0xf]
    mov byte ptr [esp + 0xc8], al
    mov eax, dword ptr [esp + 0x74]
    mov al, byte ptr [eax + 0xe]
    mov byte ptr [esp + 0xcc], al
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [esp + 0x70], edx
    and al, 2
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_941b
    cmp byte ptr [_translucloaded], 0
    jne engine_at_941b
    and byte ptr [esp + 0xd4], 0xfd
engine_at_941b:
    movsx eax, word ptr [esp + 0xc0]
    mov edx, dword ptr [eax*4 + _picanm]
    sar edx, 8
    {noimm8s} and edx, 0xff
    mov eax, dword ptr [eax*4 + _picanm]
    movsx ebx, dl
    mov edx, dword ptr [esp + 0x74]
    sar eax, 0x10
    movsx edx, byte ptr [edx + 0x13]
    {noimm8s} and eax, 0xff
    add ebx, edx
    movsx edx, al
    mov eax, dword ptr [esp + 0x74]
    movsx eax, byte ptr [eax + 0x14]
    mov dword ptr [esp + 0xac], ebx
    add edx, eax
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [esp + 0xa4], edx
    and al, 0x30
    {noimm8s} and eax, 0xff
    je engine_at_9483
    cmp eax, 0x30
    {disp32} jne engine_at_9d51
engine_at_9483:
    mov ecx, dword ptr [esp + 0x68]
    {noimm8s} cmp ecx, 0x400
    {disp32} jle engine_at_be53
    mov eax, dword ptr [_xdimenscale]
    mov ebx, ecx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x13
    shl eax, 0x13
    idiv ebx
    mov edx, dword ptr [esp + 0x74]
    mov edi, eax
    mov esi, eax
    xor eax, eax
    mov al, byte ptr [edx + 0x11]
    mov ebx, dword ptr [_xyaspect]
    shl eax, 0x10
    movsx ecx, word ptr [esp + 0xc0]
    imul ebx
    shrd eax, edx, 0x10
    mov ebp, eax
    movsx eax, word ptr [ecx*2 + _tilesizx]
    mov dword ptr [esp + 0x94], eax
    movsx eax, word ptr [ecx*2 + _tilesizy]
    mov ebx, ebp
    mov dword ptr [esp + 0x64], eax
    imul ebx, dword ptr [esp + 0x94]
    mov eax, edi
    imul ebx
    shrd eax, edx, 0x1e
    mov dword ptr [esp + 0x98], eax
    mov dword ptr [esp + 0x9c], eax
    mov eax, dword ptr [esp + 0x74]
    xor ebx, ebx
    mov edx, dword ptr [esp + 0x64]
    mov bl, byte ptr [eax + 0x12]
    imul ebx, edx
    mov eax, edi
    imul ebx
    shrd eax, edx, 0xe
    mov edx, eax
    mov dword ptr [esp + 0xb4], eax
    movsx eax, word ptr [ecx*2 + _tilesizx]
    mov ebx, dword ptr [esp + 0x98]
    sar eax, 0xb
    cmp eax, ebx
    {disp32} jge engine_at_be53
    mov eax, edx
    mov ecx, dword ptr [esp + 0x64]
    sar eax, 1
    cmp eax, ecx
    {disp32} jle engine_at_be53
    mov eax, ebx
    mov edx, dword ptr [esp + 0x88]
    sar eax, 1
    sub edx, eax
    mov dword ptr [esp + 0x60], edx
    test byte ptr [esp + 0x94], 1
    je engine_at_9583
    mov ebx, ebp
    mov eax, edi
    mov edi, dword ptr [esp + 0x60]
    imul ebx
    shrd eax, edx, 0x1f
    add edi, eax
    mov dword ptr [esp + 0x60], edi
engine_at_9583:
    mov ebx, dword ptr [esp + 0xac]
    imul ebx, ebp
    mov eax, esi
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, eax
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    {noimm8s} and eax, 0xff
    jne engine_at_95ad
    sub dword ptr [esp + 0x60], edx
    jmp engine_at_95b1
engine_at_95ad:
    add dword ptr [esp + 0x60], edx
engine_at_95b1:
    mov eax, dword ptr [esp + 0x74]
    mov edx, dword ptr [_globalposz]
    mov eax, dword ptr [eax + 8]
    mov ebx, esi
    sub eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    mov eax, dword ptr [esp + 0x74]
    xor ebx, esi
    mov edi, dword ptr [esp + 0xa4]
    mov bl, byte ptr [eax + 0x12]
    imul ebx, edi
    mov eax, esi
    imul ebx
    shrd eax, edx, 0xe
    sub ecx, eax
    mov eax, dword ptr [_globalhoriz]
    mov ebp, dword ptr [esp + 0xb4]
    shl eax, 8
    sub eax, ebp
    mov dword ptr [esp + 0x5c], ecx
    lea edx, [ecx + eax]
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [esp + 0x5c], edx
    and al, 0x80
    {noimm8s} and eax, 0xff
    je engine_at_9644
    mov eax, ebp
    sar eax, 1
    lea ebx, [edx + eax]
    mov dh, byte ptr [esp + 0x64]
    mov dword ptr [esp + 0x5c], ebx
    test dh, 1
    je engine_at_9644
    mov eax, dword ptr [esp + 0x74]
    xor ebx, ebx
    mov al, byte ptr [eax + 0x12]
    mov bl, al
    mov eax, esi
    mov ecx, dword ptr [esp + 0x5c]
    imul ebx
    shrd eax, edx, 0xf
    add ecx, eax
    mov dword ptr [esp + 0x5c], ecx
engine_at_9644:
    mov eax, dword ptr [esp + 0x60]
    add eax, dword ptr [esp + 0x9c]
    mov ebp, dword ptr [esp + 0xb4]
    mov dword ptr [esp + 0x58], eax
    mov eax, dword ptr [esp + 0x5c]
    mov edx, dword ptr [esp + 0x5c]
    add eax, ebp
    or dl, 0xff
    mov dword ptr [esp + 0x54], eax
    or al, 0xff
    cmp edx, eax
    {disp32} jge engine_at_be53
    mov eax, dword ptr [esp + 0x60]
    sar eax, 8
    inc eax
    mov dword ptr [esp + 0x50], eax
    test eax, eax
    jge engine_at_968b
    xor edx, edx
    mov dword ptr [esp + 0x50], edx
engine_at_968b:
    mov eax, dword ptr [esp + 0x58]
    sar eax, 8
    mov ebx, dword ptr [_xdimen]
    mov dword ptr [esp + 0x4c], eax
    cmp eax, ebx
    jl engine_at_96a7
    lea eax, [ebx - 1]
    mov dword ptr [esp + 0x4c], eax
engine_at_96a7:
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x70]
    mov bl, byte ptr [eax + 0x1e]
    test bl, bl
    je engine_at_96d4
    mov al, bl
    add al, 0x10
    xor ebx, ebx
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_96d4:
    mov eax, dword ptr [esp + 0x68]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x1b
    movsx dx, byte ptr [esp + 0xcc]
    add edx, eax
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1a]
    add edx, 6
    and al, 1
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_970f
    mov eax, dword ptr [esp + 0x70]
    movsx ax, byte ptr [eax + 0x14]
    jmp engine_at_9718
engine_at_970f:
    mov eax, dword ptr [esp + 0x70]
    movsx ax, byte ptr [eax + 0x15]
engine_at_9718:
    add edx, eax
    test dx, dx
    jge engine_at_9721
    xor edx, edx
engine_at_9721:
    mov di, word ptr [_numpalookups]
    cmp dx, di
    jl engine_at_9730
    mov edx, edi
    dec edx
engine_at_9730:
    xor eax, eax
    movsx edx, dx
    mov al, byte ptr [esp + 0xc8]
    shl edx, 8
    mov eax, dword ptr [eax*4 + _palookup]
    add eax, edx
    movsx edx, word ptr [esp + 0xc0]
    mov ecx, dword ptr [edx*4 + _waloff]
    mov dword ptr [esp + 0x30], eax
    test ecx, ecx
    jne engine_at_9766
    mov eax, edx
    call loadtile_
engine_at_9766:
    movsx eax, word ptr [esp + 0xc0]
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [esp + 0xc0]
    mov edx, dword ptr [esp + 0x64]
    mov eax, dword ptr [eax*4 + _waloff]
    mov ebx, dword ptr [esp + 0xb4]
    mov dword ptr [esp + 0xb0], eax
    xor eax, eax
    idiv ebx
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1a]
    and al, 3
    {noimm8s} and eax, 0xff
    jne engine_at_97db
    mov ebx, dword ptr [esp + 0x70]
    mov edi, dword ptr [_globalposz]
    mov ebx, dword ptr [ebx + 0xc]
    mov eax, esi
    sub ebx, edi
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalhoriz]
    lea ecx, [eax - 1]
    jmp engine_at_97dd
engine_at_97db:
    xor ecx, ecx
engine_at_97dd:
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1b]
    and al, 3
    {noimm8s} and eax, 0xff
    jne engine_at_980f
    mov ebx, dword ptr [esp + 0x70]
    mov edx, dword ptr [_globalposz]
    mov ebx, dword ptr [ebx + 0x10]
    mov eax, esi
    sub ebx, edx
    imul ebx
    shrd eax, edx, 0x18
    add eax, dword ptr [_globalhoriz]
    lea esi, [eax + 1]
    jmp engine_at_9814
engine_at_980f:
    {noimm8s} mov esi, 0x7fffffff
engine_at_9814:
    mov eax, dword ptr [esp + 0x5c]
    sar eax, 8
    cmp eax, ecx
    jle engine_at_9821
    mov ecx, eax
engine_at_9821:
    mov eax, dword ptr [esp + 0x54]
    sar eax, 8
    cmp eax, esi
    jge engine_at_982e
    mov esi, eax
engine_at_982e:
    {noimm8s} cmp ecx, 0xffff8000
    jge engine_at_983b
    {noimm8s} mov ecx, 0xffff8000
engine_at_983b:
    {noimm8s} cmp esi, 0x7fff
    jle engine_at_9848
    {noimm8s} mov esi, 0x7fff
engine_at_9848:
    cmp ecx, esi
    {disp32} jge engine_at_be53
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    mov edi, dword ptr [esp + 0x50]
    {noimm8s} and eax, 0xff
    shl edi, 8
    test eax, eax
    jne engine_at_9898
    mov ebx, dword ptr [esp + 0x9c]
    mov eax, dword ptr [esp + 0x94]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    mov edx, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0xb8], eax
    sub edi, edx
    mov ebx, eax
    mov eax, edi
    jmp engine_at_98d0
engine_at_9898:
    mov ebx, dword ptr [esp + 0x9c]
    mov eax, dword ptr [esp + 0x94]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    mov dword ptr [esp + 0xb8], eax
    mov ebp, eax
    mov eax, dword ptr [esp + 0x58]
    neg ebp
    sub edi, eax
    mov ebx, ebp
    mov eax, edi
    mov dword ptr [esp + 0xb8], ebp
engine_at_98d0:
    imul ebx
    shrd eax, edx, 8
    mov dword ptr [esp + 0x38], eax
    mov al, byte ptr [esp + 0xd4]
    and al, 8
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_98fe
    mov ebx, dword ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x54]
    neg ebx
    mov dword ptr [esp + 0x5c], eax
    mov dword ptr [esp + 0x34], ebx
engine_at_98fe:
    mov eax, dword ptr [esp + 0x50]
    xor bh, bh
    mov ebp, dword ptr [_windowy1]
    mov byte ptr [esp + 0xd0], bh
    mov dword ptr [esp + 0x3c], eax
    mov ebx, dword ptr [_windowy1]
    jmp engine_at_9972
engine_at_991d:
    add eax, dword ptr [_windowx1]
    movsx edx, word ptr [eax*2 + _startumost]
    movsx eax, cx
    sub edx, ebx
    cmp edx, eax
    jle engine_at_9936
    mov eax, edx
engine_at_9936:
    mov edx, eax
    mov eax, dword ptr [esp + 0x3c]
    mov edi, dword ptr [_windowx1]
    mov word ptr [eax*2 + _uwall], dx
    add eax, edi
    movsx eax, word ptr [eax*2 + _startdmost]
    movsx edx, si
    sub eax, ebp
    cmp eax, edx
    jl engine_at_995f
    mov eax, edx
engine_at_995f:
    mov edx, eax
    mov eax, dword ptr [esp + 0x3c]
    inc eax
    mov word ptr [eax*2 + _swplc + 6398], dx
    mov dword ptr [esp + 0x3c], eax
engine_at_9972:
    mov eax, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [esp + 0x4c]
    jle engine_at_991d
    xor ebp, ebp
    mov dword ptr [esp + 0x44], ebp
    {disp32} jmp engine_at_9b45
engine_at_9987:
    mov ax, word ptr [ebp*2 + _smostwall]
    and ah, 0x3f
    cwde
    mov dword ptr [esp + 0x40], eax
    shl eax, 2
    mov edi, dword ptr [esp + 0x4c]
    mov edx, dword ptr [eax + _xb1]
    mov ebp, dword ptr [eax + _xb2]
    mov dword ptr [esp + 0x48], edx
    cmp edx, edi
    {disp32} jg engine_at_9b41
    cmp ebp, dword ptr [esp + 0x50]
    {disp32} jl engine_at_9b41
    mov edx, dword ptr [eax + _yb1]
    mov ebx, dword ptr [esp + 0x68]
    shl edx, 8
    cmp edx, ebx
    jl engine_at_99e2
    mov eax, dword ptr [eax + _yb2]
    shl eax, 8
    cmp eax, ebx
    {disp32} jge engine_at_9b41
engine_at_99e2:
    mov edx, dword ptr [esp + 0x40]
    mov eax, dword ptr [esp + 0x74]
    movsx edx, word ptr [edx*2 + _thewall]
    call spritewallfront_
    test eax, eax
    je engine_at_9a28
    mov eax, dword ptr [esp + 0x40]
    shl eax, 2
    mov edx, dword ptr [eax + _yb1]
    mov esi, dword ptr [esp + 0x68]
    shl edx, 8
    cmp edx, esi
    {disp32} jge engine_at_9b41
    mov eax, dword ptr [eax + _yb2]
    shl eax, 8
    cmp eax, esi
    {disp32} jge engine_at_9b41
engine_at_9a28:
    mov eax, dword ptr [esp + 0x48]
    mov edx, dword ptr [esp + 0x50]
    cmp eax, edx
    jge engine_at_9a38
    mov dword ptr [esp + 0x48], edx
engine_at_9a38:
    mov ebx, dword ptr [esp + 0x4c]
    cmp ebp, ebx
    jle engine_at_9a42
    mov ebp, ebx
engine_at_9a42:
    mov eax, dword ptr [esp + 0x44]
    add eax, eax
    movsx edx, word ptr [eax + _smostwall]
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x4000
    jb engine_at_9a7d
    mov ebx, dword ptr [esp + 0x40]
    shl ebx, 2
    {noimm8s} cmp edx, 0x4000
    jbe engine_at_9ab8
    {noimm8s} cmp edx, 0x8000
    {disp32} je engine_at_9afd
    {disp32} jmp engine_at_9b41
engine_at_9a7d:
    test edx, edx
    {disp32} jne engine_at_9b41
    mov edi, dword ptr [esp + 0x48]
    cmp ebp, edi
    {disp32} jl engine_at_9b41
    mov ecx, ebp
    sub ecx, edi
    xor eax, eax
    add ecx, ecx
    add edi, edi
    add ecx, 2
    {noimm8s} add edi, OFFSET FLAT:_dwall
    test cl, 1
    je engine_at_9aaa
    stosb byte ptr es:[edi], al
engine_at_9aaa:
    shr ecx, 2
    jae engine_at_9ab1
    stosw word ptr es:[edi], ax
engine_at_9ab1:
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_9b41
engine_at_9ab8:
    mov edx, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax + _smoststart]
    mov esi, dword ptr [ebx + _xb1]
    mov dword ptr [esp + 0x3c], edx
    sub eax, esi
    jmp engine_at_9af3
engine_at_9ad1:
    lea ebx, [edx + eax]
    add ebx, ebx
    add edx, edx
    mov cx, word ptr [ebx + _smost]
    cmp cx, word ptr [edx + _uwall]
    jle engine_at_9aef
    mov word ptr [edx + _uwall], cx
engine_at_9aef:
    inc dword ptr [esp + 0x3c]
engine_at_9af3:
    mov edx, dword ptr [esp + 0x3c]
    cmp ebp, edx
    jge engine_at_9ad1
    jmp engine_at_9b41
engine_at_9afd:
    mov edx, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax + _smoststart]
    mov ecx, dword ptr [ebx + _xb1]
    mov dword ptr [esp + 0x3c], edx
    sub eax, ecx
    jmp engine_at_9b39
engine_at_9b16:
    lea edx, [esi + eax]
    add edx, edx
    lea ebx, [esi + esi]
    mov cx, word ptr [edx + _smost]
    cmp cx, word ptr [ebx + _dwall]
    jge engine_at_9b35
    mov word ptr [ebx + _dwall], cx
engine_at_9b35:
    inc dword ptr [esp + 0x3c]
engine_at_9b39:
    mov esi, dword ptr [esp + 0x3c]
    cmp ebp, esi
    jge engine_at_9b16
engine_at_9b41:
    inc dword ptr [esp + 0x44]
engine_at_9b45:
    mov ebp, dword ptr [esp + 0x44]
    movsx eax, word ptr [_smostwallcnt]
    cmp eax, ebp
    {disp32} jg engine_at_9987
    movsx eax, word ptr [_searchit]
    cmp eax, 1
    jl engine_at_9bc7
    mov edx, dword ptr [esp + 0x50]
    mov eax, dword ptr [_searchx]
    cmp eax, edx
    jl engine_at_9bc7
    cmp eax, dword ptr [esp + 0x4c]
    jg engine_at_9bc7
    lea edx, [eax + eax]
    mov ecx, dword ptr [_searchy]
    movsx eax, word ptr [edx + _uwall]
    cmp eax, ecx
    jg engine_at_9bc7
    movsx eax, word ptr [edx + _dwall]
    cmp eax, ecx
    jle engine_at_9bc7
    mov eax, dword ptr [esp + 0x84]
    mov word ptr [_searchsector], ax
    mov eax, dword ptr [esp + 0xbc]
    {noimm8s} mov edx, 1
    mov word ptr [_searchwall], ax
    {noimm8s} mov eax, 3
    mov word ptr [_searchit], dx
    mov word ptr [_searchstat], ax
engine_at_9bc7:
    mov eax, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x3c], eax
    {disp32} jmp engine_at_9d00
engine_at_9bd4:
    movsx esi, word ptr [eax*2 + _uwall]
    movsx eax, word ptr [eax*2 + _dwall]
    dec eax
    mov dword ptr [esp + 0x6c], eax
    cmp esi, eax
    {disp32} jge engine_at_9ce6
    mov ebp, dword ptr [esp + 0x38]
    mov ecx, dword ptr [esp + 0x64]
    sar ebp, 0xc
    imul ebp, ecx
    mov bl, 1
    mov eax, esi
    mov edx, dword ptr [esp + 0x5c]
    shl eax, 8
    mov byte ptr [esp + 0xd0], bl
    {noimm8s} add eax, 0x100
    mov ebx, dword ptr [esp + 0x34]
    sub eax, edx
    imul ebx
    shrd eax, edx, 8
    mov ebx, eax
    mov eax, esi
    mov edi, dword ptr [esp + 0xb0]
    shl eax, 2
    mov ecx, dword ptr [_chainnumpages]
    add ebp, edi
    cmp ecx, 2
    jl engine_at_9c89
    mov edx, dword ptr [esp + 0x3c]
    add edx, dword ptr [_viewoffset]
    mov ecx, dword ptr [eax + _ylookup]
    mov edi, edx
    mov eax, dword ptr [_chainplace]
    sar edi, 2
    and edx, 3
    add edi, ecx
    mov cl, dl
    add edi, eax
    {noimm8s} mov eax, 1
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    mov eax, dword ptr [esp + 0x3c]
    add eax, dword ptr [_viewoffset]
    and eax, 3
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    out dx, ax
    jmp engine_at_9ca5
engine_at_9c89:
    mov edi, dword ptr [eax + _ylookup]
    mov eax, dword ptr [esp + 0x3c]
    mov edx, dword ptr [_frameplace]
    add edi, eax
    mov ecx, dword ptr [_viewoffset]
    add edi, edx
    add edi, ecx
engine_at_9ca5:
    mov al, byte ptr [esp + 0xd4]
    xor edx, edx
    and al, 2
    mov dl, al
    mov eax, dword ptr [esp + 0x6c]
    sub eax, esi
    shl eax, 8
    lea ecx, [eax + 0x18]
    test edx, edx
    jne engine_at_9cd5
    mov eax, dword ptr [esp + 0x34]
    mov esi, ebp
    mov edx, ebx
    mov ebx, dword ptr [esp + 0x30]
    call mvlineasm1_
    jmp engine_at_9ce6
engine_at_9cd5:
    mov eax, dword ptr [esp + 0x34]
    mov esi, ebp
    mov edx, ebx
    mov ebx, dword ptr [esp + 0x30]
    call tvlineasm1_
engine_at_9ce6:
    mov eax, dword ptr [esp + 0xb8]
    mov ebx, dword ptr [esp + 0x38]
    mov ecx, dword ptr [esp + 0x3c]
    add ebx, eax
    inc ecx
    mov dword ptr [esp + 0x38], ebx
    mov dword ptr [esp + 0x3c], ecx
engine_at_9d00:
    mov eax, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [esp + 0x4c]
    {disp32} jle engine_at_9bd4
    xor eax, eax
    mov al, byte ptr [_automapping]
    cmp eax, 1
    jne engine_at_9d47
    xor eax, eax
    mov al, byte ptr [esp + 0xd0]
    cmp eax, 1
    jne engine_at_9d47
    movsx eax, word ptr [esp + 0xbc]
    mov cl, byte ptr [esp + 0xbc]
    mov dl, 1
    and cl, 7
    sar eax, 3
    shl dl, cl
    or byte ptr [eax + _show2dsprite], dl
engine_at_9d47:
    call faketimerhandler_
    {disp32} jmp engine_at_be53
engine_at_9d51:
    cmp eax, 0x10
    {disp32} jne engine_at_ab35
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_9d77
    mov edi, ebx
    neg edi
    mov dword ptr [esp + 0xac], edi
engine_at_9d77:
    mov al, byte ptr [esp + 0xd4]
    and al, 8
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_9d90
    neg dword ptr [esp + 0xa4]
engine_at_9d90:
    movsx eax, word ptr [esp + 0xc0]
    movsx edx, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0x64], eax
    mov eax, dword ptr [esp + 0x74]
    mov ebx, dword ptr [esp + 0x74]
    xor ecx, ecx
    movsx eax, word ptr [eax + 0x17]
    mov dword ptr [esp + 0x94], edx
    lea edx, [eax + 0x1000]
    mov cl, byte ptr [ebx + 0x11]
    {noimm8s} and edx, 0x7ff
    mov ebp, ecx
    movsx edx, word ptr [edx*2 + _sintable]
    imul ebp, edx
    {noimm8s} add eax, 0xe00
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    imul ecx, eax
    mov eax, dword ptr [esp + 0x94]
    mov edx, dword ptr [esp + 0xac]
    sar eax, 1
    add edx, eax
    mov esi, dword ptr [ebx]
    mov dword ptr [esp + 0x44], edx
    mov eax, ebp
    mov edx, dword ptr [_globalposx]
    mov ebx, dword ptr [esp + 0x44]
    sub esi, edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x94]
    sub esi, eax
    mov eax, ebp
    mov dword ptr [esp + 0x60], esi
    imul ebx
    shrd eax, edx, 0x10
    lea edx, [esi + eax]
    mov esi, dword ptr [esp + 0x74]
    mov ebx, dword ptr [_globalposy]
    mov esi, dword ptr [esi + 4]
    mov eax, ecx
    sub esi, ebx
    mov ebx, dword ptr [esp + 0x44]
    mov dword ptr [esp + 0x58], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x94]
    sub esi, eax
    mov eax, ecx
    mov dword ptr [esp + 0x5c], esi
    imul ebx
    shrd eax, edx, 0x10
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    lea edx, [esi + eax]
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x54], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 0x54]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov ecx, eax
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esp + 0x58]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x1c], eax
    test ecx, ecx
    jg engine_at_9ec9
    test eax, eax
    {disp32} jle engine_at_be53
engine_at_9ec9:
    mov esi, dword ptr [esp + 0x60]
    mov eax, dword ptr [esp + 0x5c]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 0x58]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    mov ecx, eax
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x54]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov edi, dword ptr [esp + 0x60]
    mov ebx, eax
    mov esi, eax
    mov eax, dword ptr [_globalposx]
    mov ebp, dword ptr [esp + 0x5c]
    add edi, eax
    mov eax, dword ptr [_globalposy]
    mov edx, dword ptr [esp + 0x58]
    add ebp, eax
    mov eax, dword ptr [_globalposx]
    add edx, eax
    mov dword ptr [esp + 0x58], edx
    mov edx, dword ptr [esp + 0x20]
    imul edx, ebx
    mov dword ptr [esp + 0x60], edi
    mov edi, dword ptr [esp + 0x54]
    add edi, dword ptr [_globalposy]
    xor al, al
    mov byte ptr [esp + 0xc4], al
    mov eax, dword ptr [esp + 0x1c]
    imul eax, ecx
    mov dword ptr [esp + 0x5c], ebp
    mov dword ptr [esp + 0x54], edi
    cmp eax, edx
    jle engine_at_9fbe
    mov al, byte ptr [esp + 0xd4]
    and al, 0x40
    {noimm8s} and eax, 0xff
    {disp32} jne engine_at_be53
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 0x24], ebx
    mov esi, ecx
    mov dword ptr [esp + 0x5c], edi
    mov dword ptr [esp + 0x54], ebp
    mov ebx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [esp + 0x1c], ebx
    mov eax, dword ptr [esp + 0x58]
    mov ebx, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x60], eax
    mov ah, 1
    mov dword ptr [esp + 0x58], ebx
    mov byte ptr [esp + 0xc4], ah
engine_at_9fbe:
    mov eax, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x24]
    neg eax
    cmp eax, ebp
    jg engine_at_a02a
    mov edx, dword ptr [esp + 0x20]
    cmp ebp, edx
    {disp32} jg engine_at_be53
    test edx, edx
    {disp32} je engine_at_be53
    mov ebx, dword ptr [_halfxdimen]
    mov ecx, edx
    mov eax, ebp
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add eax, edx
    mov dword ptr [_xb1 + 8188], eax
    test ebp, ebp
    jl engine_at_a008
    lea edi, [eax + 1]
    mov dword ptr [_xb1 + 8188], edi
engine_at_a008:
    mov eax, dword ptr [_xb1 + 8188]
    mov ebp, dword ptr [_xdimen]
    cmp eax, ebp
    jl engine_at_a01f
    lea eax, [ebp - 1]
    mov dword ptr [_xb1 + 8188], eax
engine_at_a01f:
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [_yb1 + 8188], eax
    jmp engine_at_a06b
engine_at_a02a:
    mov eax, dword ptr [esp + 0x1c]
    neg eax
    cmp esi, eax
    {disp32} jl engine_at_be53
    mov ecx, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x1c]
    sub ecx, edx
    xor eax, eax
    add ecx, ebp
    mov dword ptr [_xb1 + 8188], eax
    sub ecx, esi
    {disp32} je engine_at_be53
    mov edi, dword ptr [esp + 0x20]
    mov eax, edx
    lea ebx, [edi + ebp]
    sub eax, edi
    imul ebx
    idiv ecx
    lea edx, [edi + eax]
    mov dword ptr [_yb1 + 8188], edx
engine_at_a06b:
    mov eax, dword ptr [esp + 0x1c]
    cmp esi, eax
    jg engine_at_a0d3
    neg eax
    cmp esi, eax
    {disp32} jl engine_at_be53
    cmp dword ptr [esp + 0x1c], 0
    {disp32} je engine_at_be53
    mov ecx, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [_halfxdimen]
    mov eax, esi
    imul ebx
    idiv ecx
    add eax, dword ptr [_halfxdimen]
    dec eax
    mov dword ptr [_xb2 + 8188], eax
    test esi, esi
    jl engine_at_a0b1
    lea edi, [eax + 1]
    mov dword ptr [_xb2 + 8188], edi
engine_at_a0b1:
    mov eax, dword ptr [_xb2 + 8188]
    mov ebp, dword ptr [_xdimen]
    cmp eax, ebp
    jl engine_at_a0c8
    lea eax, [ebp - 1]
    mov dword ptr [_xb2 + 8188], eax
engine_at_a0c8:
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [_yb2 + 8188], eax
    jmp engine_at_a121
engine_at_a0d3:
    mov eax, dword ptr [esp + 0x24]
    mov edx, dword ptr [esp + 0x20]
    cmp eax, edx
    {disp32} jg engine_at_be53
    mov eax, dword ptr [_xdimen]
    dec eax
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [_xb2 + 8188], eax
    mov eax, esi
    sub eax, ebx
    mov edi, dword ptr [esp + 0x1c]
    lea ecx, [edx + eax]
    sub ecx, edi
    {disp32} je engine_at_be53
    mov ebp, dword ptr [esp + 0x24]
    mov ebx, edx
    mov eax, edi
    sub ebx, ebp
    sub eax, edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x20]
    add edx, eax
    mov dword ptr [_yb2 + 8188], edx
engine_at_a121:
    cmp dword ptr [_yb1 + 8188], 0
    {disp32} jle engine_at_be53
    cmp dword ptr [_yb2 + 8188], 0
    {disp32} jle engine_at_be53
    mov eax, dword ptr [_xb1 + 8188]
    cmp eax, dword ptr [_xb2 + 8188]
    {disp32} jg engine_at_be53
    mov eax, dword ptr [esp + 0x20]
    imul eax, dword ptr [esp + 0x94]
    sar eax, 3
    mov ebx, dword ptr [_xdimen]
    mov dword ptr [esp + 0x90], eax
    mov edi, eax
    mov eax, dword ptr [esp + 0x24]
    neg edi
    imul ebx
    shrd eax, edx, 2
    mov ebx, dword ptr [esp + 0x20]
    mov ebp, dword ptr [_halfxdimen]
    mov ecx, eax
    mov eax, dword ptr [_xb1 + 8188]
    mov dword ptr [esp + 0x90], edi
    sub eax, ebp
    mov edi, ecx
    imul ebx
    shrd eax, edx, 1
    sub edi, eax
    imul edi, dword ptr [esp + 0x94]
    mov ebp, dword ptr [esp + 0x1c]
    sub ebp, ebx
    mov eax, dword ptr [esp + 0x24]
    mov ebx, dword ptr [_xdimen]
    sub eax, esi
    imul ebx
    shrd eax, edx, 3
    mov ebx, dword ptr [_halfxdimen]
    mov ecx, eax
    mov eax, dword ptr [_xb1 + 8188]
    sar ebp, 1
    sub eax, ebx
    mov ebx, ebp
    imul ebx
    shrd eax, edx, 1
    add ecx, eax
    mov eax, dword ptr [_xb1 + 8188]
    sar edi, 3
    jmp engine_at_a212
engine_at_a1df:
    test ecx, ecx
    je engine_at_a200
    mov ebx, ecx
    mov eax, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, dword ptr [esp + 0x3c]
    mov dword ptr [edx*4 + _lwall], eax
engine_at_a200:
    mov ebx, dword ptr [esp + 0x90]
    mov eax, dword ptr [esp + 0x3c]
    add ecx, ebp
    add eax, 2
    add edi, ebx
engine_at_a212:
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [_xb2 + 8188]
    mov edx, dword ptr [esp + 0x3c]
    inc eax
    cmp eax, edx
    jge engine_at_a1df
    mov eax, dword ptr [_xb1 + 8188]
    inc eax
    mov dword ptr [esp + 0x3c], eax
    jmp engine_at_a24e
engine_at_a230:
    mov edx, dword ptr [eax*4 + _xdimenscale]
    add edx, dword ptr [eax*4 + _lwall + 4]
    add eax, 2
    sar edx, 1
    mov dword ptr [esp + 0x3c], eax
    mov dword ptr [eax*4 + _ydimen], edx
engine_at_a24e:
    mov eax, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [_xb2 + 8188]
    jle engine_at_a230
    mov eax, dword ptr [_xb1 + 8188]
    shl eax, 2
    cmp dword ptr [eax + _lwall], 0
    jge engine_at_a273
    xor ecx, ecx
    mov dword ptr [eax + _lwall], ecx
engine_at_a273:
    mov eax, dword ptr [_xb2 + 8188]
    mov edx, dword ptr [esp + 0x94]
    shl eax, 2
    shl edx, 6
    cmp edx, dword ptr [eax + _lwall]
    jg engine_at_a294
    dec edx
    mov dword ptr [eax + _lwall], edx
engine_at_a294:
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    {noimm8s} and eax, 0xff
    test eax, eax
    setg al
    mov edx, eax
    xor eax, eax
    {noimm8s} and edx, 0xff
    mov al, byte ptr [esp + 0xc4]
    xor eax, edx
    test eax, eax
    jle engine_at_a2ff
    mov eax, dword ptr [esp + 0x94]
    shl eax, 6
    dec eax
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [_xb1 + 8188]
    mov dword ptr [esp + 0x3c], eax
    jmp engine_at_a2f3
engine_at_a2d8:
    mov edx, dword ptr [esp + 0x40]
    mov ebx, dword ptr [eax*4 + _lwall]
    lea ecx, [eax + 1]
    sub edx, ebx
    mov dword ptr [esp + 0x3c], ecx
    mov dword ptr [eax*4 + _lwall], edx
engine_at_a2f3:
    mov eax, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [_xb2 + 8188]
    jle engine_at_a2d8
engine_at_a2ff:
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [_rx1 + 8188], eax
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [_ry1 + 8188], eax
    mov eax, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [_yb1 + 8188]
    mov dword ptr [_ry2 + 8188], eax
    mov eax, dword ptr [_xdimenscale]
    mov dword ptr [_rx2 + 8188], esi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov ebx, dword ptr [_yb2 + 8188]
    mov ecx, eax
    mov edi, eax
    mov eax, dword ptr [_xdimenscale]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xb
    shl eax, 0xb
    idiv ebx
    mov ebx, dword ptr [_xb2 + 8188]
    mov esi, dword ptr [_xb1 + 8188]
    mov edx, eax
    sub ebx, esi
    sub edx, ecx
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov esi, eax
    mov eax, dword ptr [esp + 0x74]
    xor ebx, ebx
    mov bl, byte ptr [eax + 0x12]
    mov eax, dword ptr [esp + 0xa4]
    imul eax, ebx
    mov edx, dword ptr [esp + 0x74]
    mov edx, dword ptr [edx + 8]
    shl eax, 2
    sub edx, eax
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [esp + 0x28], edx
    and al, 0x80
    {noimm8s} and eax, 0xff
    je engine_at_a3c8
    mov eax, dword ptr [esp + 0x64]
    imul eax, ebx
    add eax, eax
    lea ebp, [edx + eax]
    mov cl, byte ptr [esp + 0x64]
    mov dword ptr [esp + 0x28], ebp
    test cl, 1
    je engine_at_a3c8
    lea eax, [ebx + ebx]
    lea edx, [eax + ebp]
    mov dword ptr [esp + 0x28], edx
engine_at_a3c8:
    mov edx, dword ptr [esp + 0x74]
    xor eax, eax
    mov ebx, dword ptr [esp + 0x64]
    mov al, byte ptr [edx + 0x12]
    imul eax, ebx
    mov edx, dword ptr [esp + 0x28]
    shl eax, 2
    sub edx, eax
    xor eax, eax
    mov al, byte ptr [esp + 0xc8]
    xor ecx, ecx
    mov dword ptr [_globalpal], eax
    mov eax, dword ptr [esp + 0xc0]
    mov dword ptr [_globalorientation], ecx
    mov word ptr [_globalpicnum], ax
    cwde
    mov dword ptr [esp + 0x2c], edx
    {noimm8s} test eax, 0xfffff000
    je engine_at_a418
    xor eax, eax
    mov word ptr [_globalpicnum], ax
engine_at_a418:
    movsx eax, byte ptr [esp + 0xcc]
    add eax, 6
    xor ebp, ebp
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [esp + 0x70]
    mov dword ptr [_globalxpanning], ebp
    mov dword ptr [_globalypanning], ebp
    mov al, byte ptr [eax + 0x1a]
    and al, 1
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_a460
    mov eax, dword ptr [esp + 0x70]
    mov ebx, dword ptr [_globalshade]
    movsx eax, byte ptr [eax + 0x14]
    add ebx, eax
    mov dword ptr [_globalshade], ebx
    jmp engine_at_a476
engine_at_a460:
    mov eax, dword ptr [esp + 0x70]
    mov edx, dword ptr [_globalshade]
    movsx eax, byte ptr [eax + 0x15]
    add edx, eax
    mov dword ptr [_globalshade], edx
engine_at_a476:
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x70]
    mov ch, byte ptr [eax + 0x1e]
    test ch, ch
    je engine_at_a4a3
    mov al, ch
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_a4a3:
    movsx eax, word ptr [_globalpicnum]
    xor edx, edx
    mov dl, byte ptr [eax + _picsiz]
    sar edx, 4
    mov word ptr [_globalshiftval], dx
    movsx ecx, dx
    {noimm8s} mov edx, 1
    movsx eax, word ptr [eax*2 + _tilesizy]
    shl edx, cl
    cmp edx, eax
    je engine_at_a4d9
    inc word ptr [_globalshiftval]
engine_at_a4d9:
    {noimm8s} mov eax, 0x20
    mov bx, word ptr [_globalshiftval]
    sub eax, ebx
    mov word ptr [_globalshiftval], ax
    movsx ecx, ax
    mov eax, dword ptr [esp + 0x74]
    xor ebx, ebx
    mov al, byte ptr [eax + 0x12]
    sub ecx, 0x13
    mov bl, al
    {noimm8s} mov eax, 0x200
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, cl
    shl eax, cl
    idiv ebx
    mov ecx, dword ptr [esp + 0x2c]
    mov edx, eax
    mov dword ptr [_globalyscale], eax
    mov eax, dword ptr [_globalposz]
    sub eax, ecx
    imul eax, edx
    shl eax, 8
    mov dword ptr [_globalzd], eax
    mov al, byte ptr [esp + 0xd4]
    and al, 8
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_a55e
    mov eax, dword ptr [_globalposz]
    mov ebp, edx
    mov edx, dword ptr [esp + 0x28]
    neg ebp
    sub eax, edx
    imul eax, ebp
    shl eax, 8
    mov dword ptr [_globalyscale], ebp
    mov dword ptr [_globalzd], eax
engine_at_a55e:
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1a]
    and al, 1
    {noimm8s} and eax, 0xff
    jne engine_at_a581
    mov edx, dword ptr [esp + 0x70]
    mov eax, dword ptr [esp + 0x2c]
    mov ecx, dword ptr [edx + 0xc]
    cmp eax, ecx
    jge engine_at_a581
    mov dword ptr [esp + 0x2c], ecx
engine_at_a581:
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1b]
    and al, 1
    {noimm8s} and eax, 0xff
    jne engine_at_a5a4
    mov edx, dword ptr [esp + 0x70]
    mov eax, dword ptr [esp + 0x28]
    mov ebp, dword ptr [edx + 0x10]
    cmp eax, ebp
    jle engine_at_a5a4
    mov dword ptr [esp + 0x28], ebp
engine_at_a5a4:
    mov ebx, dword ptr [esp + 0x2c]
    mov eax, dword ptr [_globalposz]
    {noimm8s} mov edx, 0x7ff
    sub ebx, eax
    {noimm8s} mov eax, OFFSET FLAT:_uwall
    call owallmost_
    mov ebx, dword ptr [esp + 0x28]
    mov edx, dword ptr [_globalposz]
    {noimm8s} mov eax, OFFSET FLAT:_dwall
    sub ebx, edx
    {noimm8s} mov edx, 0x7ff
    call owallmost_
    mov ebx, dword ptr [_xb1 + 8188]
    mov ecx, dword ptr [_xb2 + 8188]
    mov eax, ebx
    mov edx, edi
    shl eax, 2
    sub ecx, ebx
    {noimm8s} add eax, OFFSET FLAT:_swall
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_a613
engine_at_a5fc:
    mov dword ptr [eax], edx
    add edx, esi
    mov dword ptr [eax + 4], edx
    add edx, esi
    add eax, 8
    dec ecx
    jne engine_at_a5fc
    {noimm8s} test ebx, 1
    je engine_at_a615
engine_at_a613:
    mov dword ptr [eax], edx
engine_at_a615:
    xor ecx, ecx
    mov dword ptr [esp + 0x44], ecx
    {disp32} jmp engine_at_aa63
engine_at_a620:
    mov ax, word ptr [esi*2 + _smostwall]
    and ah, 0x3f
    cwde
    mov dword ptr [esp + 0x40], eax
    shl eax, 2
    mov esi, dword ptr [_xb2 + 8188]
    mov edx, dword ptr [eax + _xb1]
    mov ebp, dword ptr [eax + _xb2]
    mov dword ptr [esp + 0x48], edx
    cmp edx, esi
    {disp32} jg engine_at_aa5f
    cmp ebp, dword ptr [_xb1 + 8188]
    {disp32} jl engine_at_aa5f
    mov edx, dword ptr [eax + _yb1]
    mov ebx, dword ptr [eax + _yb2]
    cmp edx, ebx
    jge engine_at_a671
    mov eax, edx
    jmp engine_at_a673
engine_at_a671:
    mov eax, ebx
engine_at_a673:
    mov edx, dword ptr [_yb1 + 8188]
    mov ecx, dword ptr [_yb2 + 8188]
    cmp edx, ecx
    jg engine_at_a685
    mov edx, ecx
engine_at_a685:
    cmp edx, eax
    {disp32} jle engine_at_aa5f
    mov eax, dword ptr [esp + 0x40]
    shl eax, 2
    mov edx, dword ptr [eax + _yb1]
    mov esi, dword ptr [eax + _yb2]
    cmp edx, esi
    jle engine_at_a6a8
    mov eax, edx
    jmp engine_at_a6aa
engine_at_a6a8:
    mov eax, esi
engine_at_a6aa:
    mov edx, dword ptr [_yb1 + 8188]
    mov edi, dword ptr [_yb2 + 8188]
    cmp edx, edi
    jl engine_at_a6bc
    mov edx, edi
engine_at_a6bc:
    cmp edx, eax
    jle engine_at_a6cd
engine_at_a6c0:
    {noimm8s} mov dword ptr [esp + 0x3c], 0x80000000
    {disp32} jmp engine_at_a938
engine_at_a6cd:
    mov eax, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _thewall]
    shl eax, 5
    mov edx, dword ptr [eax + _wall]
    mov dword ptr [esp + 0x24], edx
    mov edx, dword ptr [eax + _wall + 4]
    mov dword ptr [esp + 0x20], edx
    movsx edx, word ptr [eax + _wall + 8]
    mov dword ptr [esp + 0x3c], edx
    shl edx, 5
    mov esi, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0x1c], edx
    mov edx, esi
    mov ecx, dword ptr [esp + 0x20]
    sub edx, ebx
    mov ebx, dword ptr [esp + 0x5c]
    sub ebx, ecx
    imul ebx, edx
    mov edi, dword ptr [esp + 0x1c]
    sub edi, ecx
    mov ecx, dword ptr [esp + 0x60]
    sub ecx, dword ptr [esp + 0x24]
    imul ecx, edi
    sub ebx, ecx
    mov ecx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x2c], ebx
    mov ebx, dword ptr [esp + 0x54]
    sub ebx, ecx
    mov ecx, edx
    imul ecx, ebx
    mov ebx, dword ptr [esp + 0x58]
    mov dword ptr [esp + 0x78], ecx
    sub ebx, dword ptr [esp + 0x24]
    imul ebx, edi
    mov ecx, dword ptr [esp + 0x78]
    sub ecx, ebx
    mov ebx, dword ptr [esp + 0x2c]
    xor ebx, ecx
    mov dword ptr [esp + 0x28], ecx
    test ebx, ebx
    jl engine_at_a77b
    mov eax, dword ptr [esp + 0x2c]
    add eax, ecx
engine_at_a772:
    mov dword ptr [esp + 0x3c], eax
    {disp32} jmp engine_at_a938
engine_at_a77b:
    mov ebx, dword ptr [esp + 0x58]
    sub ebx, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x20]
    sub ecx, dword ptr [esp + 0x5c]
    imul ecx, ebx
    mov dword ptr [esp + 0x7c], ecx
    mov ecx, dword ptr [esp + 0x54]
    sub ecx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x80], ecx
    mov ecx, dword ptr [esp + 0x24]
    sub ecx, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x78], ecx
    mov ecx, dword ptr [esp + 0x80]
    imul ecx, dword ptr [esp + 0x78]
    mov dword ptr [esp + 0x78], ecx
    mov ecx, dword ptr [esp + 0x7c]
    sub ecx, dword ptr [esp + 0x78]
    mov dword ptr [esp + 0x2c], ecx
    mov ecx, dword ptr [esp + 0x1c]
    sub ecx, dword ptr [esp + 0x5c]
    imul ebx, ecx
    sub esi, dword ptr [esp + 0x60]
    imul esi, dword ptr [esp + 0x80]
    sub ebx, esi
    mov dword ptr [esp + 0x28], ebx
    mov ebx, dword ptr [esp + 0x2c]
    mov esi, dword ptr [esp + 0x28]
    xor ebx, esi
    test ebx, ebx
    jl engine_at_a805
    mov eax, dword ptr [esp + 0x2c]
    add eax, esi
    mov dword ptr [esp + 0x3c], eax
    neg eax
    {disp32} jmp engine_at_a772
engine_at_a805:
    mov ebx, dword ptr [esp + 0x74]
    mov ecx, dword ptr [esp + 0x20]
    mov ebx, dword ptr [ebx + 4]
    sub ebx, ecx
    mov ecx, edx
    imul ecx, ebx
    mov ebx, dword ptr [esp + 0x74]
    mov esi, dword ptr [esp + 0x24]
    mov ebx, dword ptr [ebx]
    sub ebx, esi
    imul ebx, edi
    cmp ecx, ebx
    jne engine_at_a844
    mov edx, dword ptr [esp + 0x74]
    mov ax, word ptr [eax + _wall + 10]
    cmp ax, word ptr [edx + 0x21]
    {disp32} je engine_at_a6c0
    {disp32} jmp engine_at_a930
engine_at_a844:
    mov ecx, dword ptr [esp + 0x28]
    mov ebx, dword ptr [_globalposx]
    mov eax, esi
    mov esi, dword ptr [esp + 0x2c]
    sub eax, ebx
    mov ebx, dword ptr [esp + 0x2c]
    sub esi, ecx
    mov dword ptr [esp + 0x78], eax
    mov ecx, esi
    mov eax, edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x78]
    add edx, eax
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x3c], edx
    mov edx, dword ptr [_globalposy]
    sub eax, edx
    mov dword ptr [esp + 0x78], eax
    mov eax, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x78]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    add edx, eax
    mov eax, dword ptr [esp + 0x3c]
    mov esi, edx
    mov dword ptr [esp], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov ecx, eax
    test eax, eax
    {disp32} jle engine_at_a930
    mov esi, dword ptr [esp + 0x3c]
    mov eax, dword ptr [esp]
    mov edi, dword ptr [_singlobalang]
    mov ebx, dword ptr [_cosglobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_halfxdimen]
    mov esi, eax
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add edx, eax
    mov dword ptr [esp + 0x3c], edx
    test esi, esi
    jl engine_at_a903
    lea ecx, [edx + 1]
    mov dword ptr [esp + 0x3c], ecx
engine_at_a903:
    cmp dword ptr [esp + 0x2c], 0
    jge engine_at_a91c
    mov eax, dword ptr [esp + 0x48]
    mov edx, dword ptr [esp + 0x3c]
    cmp eax, edx
    jge engine_at_a926
    mov dword ptr [esp + 0x48], edx
    jmp engine_at_a926
engine_at_a91c:
    mov edi, dword ptr [esp + 0x3c]
    cmp ebp, edi
    jle engine_at_a926
    mov ebp, edi
engine_at_a926:
    {noimm8s} mov dword ptr [esp + 0x3c], 0x80000001
    jmp engine_at_a938
engine_at_a930:
    {noimm8s} mov dword ptr [esp + 0x3c], 0x7fffffff
engine_at_a938:
    cmp dword ptr [esp + 0x3c], 0
    {disp32} jge engine_at_aa5f
    mov eax, dword ptr [esp + 0x48]
    mov esi, dword ptr [_xb1 + 8188]
    cmp eax, esi
    jge engine_at_a955
    mov dword ptr [esp + 0x48], esi
engine_at_a955:
    mov edi, dword ptr [_xb2 + 8188]
    cmp ebp, edi
    jle engine_at_a961
    mov ebp, edi
engine_at_a961:
    mov eax, dword ptr [esp + 0x44]
    add eax, eax
    movsx edx, word ptr [eax + _smostwall]
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x4000
    jb engine_at_a99c
    mov ebx, dword ptr [esp + 0x40]
    shl ebx, 2
    {noimm8s} cmp edx, 0x4000
    jbe engine_at_a9d8
    {noimm8s} cmp edx, 0x8000
    {disp32} je engine_at_aa1e
    {disp32} jmp engine_at_aa5f
engine_at_a99c:
    test edx, edx
    {disp32} jne engine_at_aa5f
    mov esi, dword ptr [esp + 0x48]
    cmp ebp, esi
    {disp32} jl engine_at_aa5f
    mov ecx, ebp
    sub ecx, esi
    xor eax, eax
    add ecx, ecx
    lea edi, [esi + esi]
    add ecx, 2
    {noimm8s} add edi, OFFSET FLAT:_dwall
    test cl, 1
    je engine_at_a9ca
    stosb byte ptr es:[edi], al
engine_at_a9ca:
    shr ecx, 2
    jae engine_at_a9d1
    stosw word ptr es:[edi], ax
engine_at_a9d1:
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_aa5f
engine_at_a9d8:
    mov edx, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax + _smoststart]
    mov ecx, dword ptr [ebx + _xb1]
    mov dword ptr [esp + 0x3c], edx
    sub eax, ecx
    jmp engine_at_aa14
engine_at_a9f1:
    lea edx, [ecx + eax]
    add edx, edx
    lea ebx, [ecx + ecx]
    mov cx, word ptr [edx + _smost]
    cmp cx, word ptr [ebx + _uwall]
    jle engine_at_aa10
    mov word ptr [ebx + _uwall], cx
engine_at_aa10:
    inc dword ptr [esp + 0x3c]
engine_at_aa14:
    mov ecx, dword ptr [esp + 0x3c]
    cmp ebp, ecx
    jge engine_at_a9f1
    jmp engine_at_aa5f
engine_at_aa1e:
    movsx eax, word ptr [eax + _smoststart]
    sub eax, dword ptr [ebx + _xb1]
    mov edx, dword ptr [esp + 0x48]
    mov dword ptr [esp + 0x3c], edx
    jmp engine_at_aa57
engine_at_aa35:
    lea ebx, [edx + eax]
    add ebx, ebx
    add edx, edx
    mov cx, word ptr [ebx + _smost]
    cmp cx, word ptr [edx + _dwall]
    jge engine_at_aa53
    mov word ptr [edx + _dwall], cx
engine_at_aa53:
    inc dword ptr [esp + 0x3c]
engine_at_aa57:
    mov edx, dword ptr [esp + 0x3c]
    cmp ebp, edx
    jge engine_at_aa35
engine_at_aa5f:
    inc dword ptr [esp + 0x44]
engine_at_aa63:
    mov esi, dword ptr [esp + 0x44]
    movsx eax, word ptr [_smostwallcnt]
    cmp eax, esi
    {disp32} jg engine_at_a620
    movsx eax, word ptr [_searchit]
    cmp eax, 1
    jl engine_at_aae7
    mov eax, dword ptr [_searchx]
    cmp eax, dword ptr [_xb1 + 8188]
    jl engine_at_aae7
    cmp eax, dword ptr [_xb2 + 8188]
    jg engine_at_aae7
    lea edx, [eax + eax]
    mov ebx, dword ptr [_searchy]
    movsx eax, word ptr [edx + _uwall]
    cmp eax, ebx
    jg engine_at_aae7
    movsx eax, word ptr [edx + _dwall]
    cmp eax, ebx
    jl engine_at_aae7
    mov eax, dword ptr [esp + 0x84]
    mov word ptr [_searchsector], ax
    mov eax, dword ptr [esp + 0xbc]
    {noimm8s} mov edi, 3
    mov word ptr [_searchwall], ax
    {noimm8s} mov eax, 1
    mov word ptr [_searchstat], di
    mov word ptr [_searchit], ax
engine_at_aae7:
    mov al, byte ptr [esp + 0xd4]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_ab20
    {noimm8s} push OFFSET FLAT:_lwall
    {noimm8s} mov ecx, OFFSET FLAT:_dwall
    {noimm8s} mov ebx, OFFSET FLAT:_uwall
    {noimm8s} push OFFSET FLAT:_swall
    mov edx, dword ptr [_xb2 + 8188]
    mov eax, dword ptr [_xb1 + 8188]
    call maskwallscan_
    {disp32} jmp engine_at_be53
engine_at_ab20:
    mov edx, dword ptr [_xb2 + 8188]
    mov eax, dword ptr [_xb1 + 8188]
    call transmaskwallscan_
    {disp32} jmp engine_at_be53
engine_at_ab35:
    cmp eax, 0x20
    {disp32} jne engine_at_be53
    mov al, byte ptr [esp + 0xd4]
    and al, 0x40
    {noimm8s} and eax, 0xff
    je engine_at_ab83
    mov edx, dword ptr [esp + 0x74]
    mov eax, dword ptr [_globalposz]
    cmp eax, dword ptr [edx + 8]
    setg al
    mov edx, eax
    mov al, byte ptr [esp + 0xd4]
    {noimm8s} and edx, 0xff
    and al, 8
    {noimm8s} and eax, 0xff
    sete al
    {noimm8s} and eax, 0xff
    cmp edx, eax
    {disp32} je engine_at_be53
engine_at_ab83:
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_ab9c
    neg dword ptr [esp + 0xac]
engine_at_ab9c:
    mov al, byte ptr [esp + 0xd4]
    and al, 8
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_abb5
    neg dword ptr [esp + 0xa4]
engine_at_abb5:
    movsx eax, word ptr [esp + 0xc0]
    mov ecx, dword ptr [esp + 0x74]
    mov ebp, dword ptr [esp + 0x74]
    mov edi, dword ptr [_globalposx]
    mov esi, dword ptr [_singlobalang]
    movsx edx, word ptr [eax*2 + _tilesizx]
    mov ecx, dword ptr [ecx]
    mov ebp, dword ptr [ebp + 4]
    movsx eax, word ptr [eax*2 + _tilesizy]
    sub ecx, edi
    mov dword ptr [esp + 0x64], eax
    mov eax, dword ptr [_globalposy]
    mov ebx, ecx
    sub ebp, eax
    mov eax, dword ptr [_cosglobalang]
    mov edi, ebp
    mov dword ptr [esp + 0x94], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov esi, dword ptr [_singlobalang]
    mov dword ptr [_rzi], eax
    mov edi, ecx
    mov ebx, ebp
    mov eax, dword ptr [_cosglobalang]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov edx, dword ptr [esp + 0x74]
    mov dword ptr [_rxi], eax
    movsx edx, word ptr [edx + 0x17]
    movsx eax, word ptr [_globalang]
    {noimm8s} add edx, 0x800
    sub edx, eax
    {noimm8s} and edx, 0x7ff
    mov dword ptr [esp + 0x44], edx
    lea eax, [edx + 0x200]
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0x8c], eax
    movsx eax, word ptr [edx*2 + _sintable]
    mov dword ptr [esp + 0xa0], eax
    mov eax, dword ptr [esp + 0x94]
    mov edx, dword ptr [esp + 0xac]
    sar eax, 1
    add eax, edx
    mov edx, dword ptr [esp + 0x74]
    xor ecx, ecx
    mov cl, byte ptr [edx + 0x11]
    imul ecx, eax
    mov eax, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0xa4]
    sar eax, 1
    movzx ebp, byte ptr [edx + 0x12]
    add eax, ebx
    imul ebp, eax
    mov esi, dword ptr [esp + 0x8c]
    mov ebx, ecx
    mov eax, dword ptr [esp + 0xa0]
    mov edi, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov esi, dword ptr [_rzi]
    mov edi, ecx
    add esi, eax
    mov ebx, ebp
    mov dword ptr [_rzi], esi
    mov esi, dword ptr [esp + 0x8c]
    mov eax, dword ptr [esp + 0xa0]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov edi, dword ptr [_rxi]
    xor ecx, ecx
    add edi, eax
    mov eax, dword ptr [esp + 0x74]
    mov dword ptr [_rxi], edi
    mov ebp, dword ptr [esp + 0x94]
    mov cl, byte ptr [eax + 0x11]
    imul ecx, ebp
    movzx ebp, byte ptr [eax + 0x12]
    imul ebp, dword ptr [esp + 0x64]
    mov ebx, ecx
    mov eax, dword ptr [esp + 0xa0]
    imul ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_rzi]
    sub edx, eax
    mov dword ptr [_rzi + 4], edx
    mov eax, dword ptr [esp + 0x8c]
    imul ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_rxi]
    add eax, edx
    mov ebx, ebp
    mov dword ptr [_rxi + 4], eax
    mov eax, dword ptr [esp + 0x8c]
    imul ebx
    shrd eax, edx, 0xc
    mov ecx, eax
    mov eax, dword ptr [esp + 0xa0]
    neg ecx
    imul ebx
    shrd eax, edx, 0xc
    mov ebp, eax
    mov eax, dword ptr [_rzi + 4]
    add eax, ecx
    neg ebp
    mov dword ptr [_rzi + 8], eax
    mov eax, dword ptr [_rxi + 4]
    add eax, ebp
    mov dword ptr [_rxi + 8], eax
    mov eax, dword ptr [_rzi]
    mov ebx, dword ptr [_yxaspect]
    add ecx, eax
    mov eax, dword ptr [_rxi]
    mov dword ptr [_rzi + 12], ecx
    add ebp, eax
    mov eax, dword ptr [esp + 0x74]
    mov dword ptr [_rxi + 12], ebp
    mov edx, dword ptr [_globalposz]
    mov eax, dword ptr [eax + 8]
    {noimm8s} mov ecx, 0x14000
    sub eax, edx
    imul ebx
    idiv ecx
    mov dword ptr [_ryi], eax
    test eax, eax
    {disp32} je engine_at_be53
    mov dword ptr [_ryi + 4], eax
    mov dword ptr [_ryi + 8], eax
    mov dword ptr [_ryi + 12], eax
    mov al, byte ptr [esp + 0xd4]
    and al, 4
    {noimm8s} and eax, 0xff
    jne engine_at_ae23
    {noimm8s} mov edi, 1
    {noimm8s} mov ebp, 3
    xor esi, esi
    mov dword ptr [esp + 0x2c], edi
    mov dword ptr [esp + 0x28], ebp
    jmp engine_at_ae37
engine_at_ae23:
    {noimm8s} mov esi, 1
    xor ebx, ebx
    {noimm8s} mov ecx, 2
    mov dword ptr [esp + 0x2c], ebx
    mov dword ptr [esp + 0x28], ecx
engine_at_ae37:
    shl esi, 2
    mov eax, dword ptr [esi + _rxi]
    shl eax, 0xc
    mov dword ptr [_globalxpanning], eax
    mov eax, dword ptr [esi + _rzi]
    shl eax, 0xc
    mov dword ptr [_globalypanning], eax
    mov eax, dword ptr [esi + _ryi]
    shl eax, 0xc
    mov dword ptr [esp + 0xa8], esi
    mov dword ptr [_globalzd], eax
    mov eax, dword ptr [esp + 0x2c]
    mov ebx, dword ptr [esi + _rzi]
    mov esi, dword ptr [esi + _rxi]
    mov ebp, dword ptr [eax*4 + _rxi]
    mov ecx, dword ptr [eax*4 + _rzi]
    sub ebp, esi
    sub ecx, ebx
    mov edi, ebp
    mov esi, ebp
    mov ebx, ecx
    mov eax, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 8
    mov esi, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_aeae
    neg eax
engine_at_aeae:
    sar eax, 0xe
    cmp eax, esi
    {disp32} jge engine_at_be53
    mov eax, ebp
    test eax, eax
    jns engine_at_aec1
    neg eax
engine_at_aec1:
    sar eax, 0xe
    cmp eax, esi
    {disp32} jge engine_at_be53
    mov ebx, esi
    mov eax, ecx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x12
    shl eax, 0x12
    idiv ebx
    mov dword ptr [_globalx1], eax
    mov eax, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x12
    shl eax, 0x12
    idiv ebx
    mov edx, dword ptr [esp + 0xa8]
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [esp + 0x28]
    mov edi, dword ptr [edx + _rzi]
    mov ebp, dword ptr [eax*4 + _rxi]
    mov edx, dword ptr [edx + _rxi]
    mov ecx, dword ptr [eax*4 + _rzi]
    sub ebp, edx
    sub ecx, edi
    mov edi, ebp
    mov esi, ebp
    mov ebx, ecx
    mov eax, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 8
    mov esi, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_af42
    neg eax
engine_at_af42:
    sar eax, 0xe
    cmp eax, esi
    {disp32} jge engine_at_be53
    mov eax, ebp
    test eax, eax
    jns engine_at_af55
    neg eax
engine_at_af55:
    sar eax, 0xe
    cmp eax, esi
    {disp32} jge engine_at_be53
    mov ebx, esi
    mov eax, ecx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x12
    shl eax, 0x12
    idiv ebx
    mov dword ptr [_globaly1], eax
    mov eax, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x12
    shl eax, 0x12
    idiv ebx
    mov ebx, dword ptr [_ryi]
    mov dword ptr [_globaly2], eax
    test ebx, ebx
    jge engine_at_afc2
    mov eax, dword ptr [_rxi + 12]
    mov ebx, dword ptr [_rxi + 4]
    mov dword ptr [_rxi + 4], eax
    mov dword ptr [_rxi + 12], ebx
    mov eax, dword ptr [_rzi + 12]
    mov ebx, dword ptr [_rzi + 4]
    mov dword ptr [_rzi + 4], eax
    mov dword ptr [_rzi + 12], ebx
engine_at_afc2:
    {noimm8s} mov edi, 4
    mov ebp, dword ptr [_rxi]
    xor ecx, ecx
    mov esi, dword ptr [_rzi]
    mov dword ptr [esp + 0x18], ecx
    add ebp, esi
    xor esi, esi
    {disp32} jmp engine_at_b132
engine_at_afe2:
    lea ecx, [esi + 1]
    cmp ecx, edi
    jne engine_at_afeb
    xor ecx, edi
engine_at_afeb:
    mov eax, ebp
    mov ebx, dword ptr [ecx*4 + _rzi]
    mov ebp, dword ptr [ecx*4 + _rxi]
    add ebp, ebx
    test eax, eax
    jl engine_at_b04d
    mov edx, esi
    shl edx, 2
    mov dword ptr [esp + 0x7c], edx
    mov edx, dword ptr [esp + 0x18]
    shl edx, 2
    mov dword ptr [esp + 0x78], edx
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [esp + 0x78]
    mov edx, dword ptr [edx + _rxi]
    mov dword ptr [ebx + _rxi2], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _ryi]
    mov dword ptr [ebx + _ryi2], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _rzi]
    mov dword ptr [ebx + _rzi2], edx
    inc dword ptr [esp + 0x18]
engine_at_b04d:
    mov edx, eax
    xor edx, ebp
    test edx, edx
    {disp32} jge engine_at_b131
    mov ebx, eax
    sub ebx, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov dword ptr [esp + 0x80], eax
    mov eax, esi
    shl eax, 2
    mov dword ptr [esp + 0x7c], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _rxi]
    mov ebx, dword ptr [edx + _rxi]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rxi]
    mov edx, dword ptr [esp + 0x18]
    shl edx, 2
    add eax, ebx
    mov dword ptr [esp + 0x78], edx
    mov dword ptr [edx + _rxi2], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _ryi]
    mov ebx, dword ptr [edx + _ryi]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _ryi]
    mov edx, dword ptr [esp + 0x78]
    add eax, ebx
    mov dword ptr [edx + _ryi2], eax
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [ecx*4 + _rzi]
    mov ecx, dword ptr [edx + _rzi]
    mov eax, dword ptr [esp + 0x80]
    sub ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov ecx, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 0x7c]
    inc ecx
    mov ebx, dword ptr [edx + _rzi]
    mov edx, dword ptr [esp + 0x78]
    add eax, ebx
    mov dword ptr [esp + 0x18], ecx
    mov dword ptr [edx + _rzi2], eax
engine_at_b131:
    inc esi
engine_at_b132:
    cmp esi, edi
    {disp32} jl engine_at_afe2
    cmp dword ptr [esp + 0x18], 2
    {disp32} jle engine_at_be53
    mov ebp, dword ptr [_rxi2]
    mov esi, dword ptr [_rzi2]
    xor edi, edi
    sub ebp, esi
    xor esi, esi
    {disp32} jmp engine_at_b28f
engine_at_b15c:
    lea ecx, [esi + 1]
    cmp ecx, eax
    jne engine_at_b165
    xor ecx, eax
engine_at_b165:
    mov eax, ebp
    mov ebx, dword ptr [ecx*4 + _rzi2]
    mov ebp, dword ptr [ecx*4 + _rxi2]
    sub ebp, ebx
    test eax, eax
    jg engine_at_b1c2
    mov edx, esi
    shl edx, 2
    mov dword ptr [esp + 0x7c], edx
    mov edx, edi
    shl edx, 2
    mov dword ptr [esp + 0x78], edx
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [esp + 0x78]
    mov edx, dword ptr [edx + _rxi2]
    mov dword ptr [ebx + _rxi], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _ryi2]
    mov dword ptr [ebx + _ryi], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _rzi2]
    inc edi
    mov dword ptr [ebx + _rzi], edx
engine_at_b1c2:
    mov edx, eax
    xor edx, ebp
    test edx, edx
    {disp32} jge engine_at_b28e
    mov ebx, eax
    sub ebx, ebp
    shl ecx, 2
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov dword ptr [esp + 0x80], eax
    mov eax, esi
    mov dword ptr [esp + 0x78], ecx
    shl eax, 2
    mov ebx, dword ptr [ecx + _rxi2]
    mov dword ptr [esp + 0x7c], eax
    mov ecx, dword ptr [eax + _rxi2]
    mov eax, dword ptr [esp + 0x80]
    sub ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rxi2]
    add eax, ebx
    mov dword ptr [edi*4 + _rxi], eax
    mov eax, dword ptr [esp + 0x78]
    mov ebx, dword ptr [edx + _ryi2]
    mov eax, dword ptr [eax + _ryi2]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _ryi2]
    add eax, ebx
    mov dword ptr [edi*4 + _ryi], eax
    mov eax, dword ptr [esp + 0x78]
    mov ebx, dword ptr [edx + _rzi2]
    mov eax, dword ptr [eax + _rzi2]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rzi2]
    inc edi
    add eax, ebx
    mov dword ptr [edi*4 + _ryi + 28], eax
engine_at_b28e:
    inc esi
engine_at_b28f:
    mov eax, dword ptr [esp + 0x18]
    cmp esi, eax
    {disp32} jl engine_at_b15c
    cmp edi, 2
    {disp32} jle engine_at_be53
    mov ebp, dword ptr [_ryi]
    imul ebp, dword ptr [_halfxdimen]
    mov eax, dword ptr [_rzi]
    imul eax, dword ptr [_globalhoriz]
    xor edx, edx
    xor esi, esi
    mov dword ptr [esp + 0x18], edx
    add ebp, eax
    {disp32} jmp engine_at_b42b
engine_at_b2cc:
    lea ecx, [esi + 1]
    cmp ecx, edi
    jne engine_at_b2d5
    xor ecx, edi
engine_at_b2d5:
    mov eax, ebp
    mov ebx, dword ptr [ecx*4 + _ryi]
    imul ebx, dword ptr [_halfxdimen]
    mov edx, dword ptr [ecx*4 + _rzi]
    imul edx, dword ptr [_globalhoriz]
    lea ebp, [ebx + edx]
    test eax, eax
    jl engine_at_b346
    mov edx, esi
    shl edx, 2
    mov dword ptr [esp + 0x7c], edx
    mov edx, dword ptr [esp + 0x18]
    shl edx, 2
    mov dword ptr [esp + 0x78], edx
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [esp + 0x78]
    mov edx, dword ptr [edx + _rxi]
    mov dword ptr [ebx + _rxi2], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _ryi]
    mov dword ptr [ebx + _ryi2], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _rzi]
    mov dword ptr [ebx + _rzi2], edx
    inc dword ptr [esp + 0x18]
engine_at_b346:
    mov edx, eax
    xor edx, ebp
    test edx, edx
    {disp32} jge engine_at_b42a
    mov ebx, eax
    sub ebx, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov dword ptr [esp + 0x80], eax
    mov eax, esi
    shl eax, 2
    mov dword ptr [esp + 0x7c], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _rxi]
    mov ebx, dword ptr [edx + _rxi]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rxi]
    mov edx, dword ptr [esp + 0x18]
    shl edx, 2
    add eax, ebx
    mov dword ptr [esp + 0x78], edx
    mov dword ptr [edx + _rxi2], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _ryi]
    mov ebx, dword ptr [edx + _ryi]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x80]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _ryi]
    mov edx, dword ptr [esp + 0x78]
    add eax, ebx
    mov dword ptr [edx + _ryi2], eax
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [ecx*4 + _rzi]
    mov ecx, dword ptr [edx + _rzi]
    mov eax, dword ptr [esp + 0x80]
    sub ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov ecx, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 0x7c]
    inc ecx
    mov ebx, dword ptr [edx + _rzi]
    mov edx, dword ptr [esp + 0x78]
    add eax, ebx
    mov dword ptr [esp + 0x18], ecx
    mov dword ptr [edx + _rzi2], eax
engine_at_b42a:
    inc esi
engine_at_b42b:
    cmp esi, edi
    {disp32} jl engine_at_b2cc
    cmp dword ptr [esp + 0x18], 2
    {disp32} jle engine_at_be53
    mov eax, dword ptr [_globalhoriz]
    mov esi, dword ptr [_ydimen]
    mov ebp, dword ptr [_rzi2]
    sub eax, esi
    imul ebp, eax
    mov edx, dword ptr [_halfxdimen]
    mov eax, dword ptr [_ryi2]
    imul eax, edx
    xor edi, edi
    xor esi, esi
    add ebp, eax
    {disp32} jmp engine_at_b5c0
engine_at_b46d:
    lea ecx, [esi + 1]
    cmp ecx, eax
    jne engine_at_b476
    xor ecx, eax
engine_at_b476:
    mov ebx, dword ptr [_globalhoriz]
    mov eax, ebp
    sub ebx, dword ptr [_ydimen]
    imul ebx, dword ptr [ecx*4 + _rzi2]
    mov edx, dword ptr [ecx*4 + _ryi2]
    imul edx, dword ptr [_halfxdimen]
    lea ebp, [edx + ebx]
    test eax, eax
    jg engine_at_b4e8
    mov edx, esi
    shl edx, 2
    mov dword ptr [esp + 0x7c], edx
    mov edx, edi
    shl edx, 2
    mov dword ptr [esp + 0x78], edx
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [esp + 0x78]
    mov edx, dword ptr [edx + _rxi2]
    mov dword ptr [ebx + _rxi], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _ryi2]
    mov dword ptr [ebx + _ryi], edx
    mov edx, dword ptr [esp + 0x7c]
    mov edx, dword ptr [edx + _rzi2]
    inc edi
    mov dword ptr [ebx + _rzi], edx
engine_at_b4e8:
    mov edx, eax
    xor edx, ebp
    test edx, edx
    {disp32} jge engine_at_b5bf
    mov ebx, eax
    sub ebx, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov dword ptr [esp + 0x78], eax
    mov eax, esi
    shl eax, 2
    mov dword ptr [esp + 0x7c], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _rxi2]
    mov ebx, dword ptr [edx + _rxi2]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x78]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rxi2]
    mov edx, edi
    shl edx, 2
    add eax, ebx
    mov dword ptr [esp + 0x80], edx
    mov dword ptr [edx + _rxi], eax
    mov edx, dword ptr [esp + 0x7c]
    mov eax, dword ptr [ecx*4 + _ryi2]
    mov ebx, dword ptr [edx + _ryi2]
    sub eax, ebx
    mov ebx, eax
    mov eax, dword ptr [esp + 0x78]
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _ryi2]
    mov edx, dword ptr [esp + 0x80]
    add eax, ebx
    mov dword ptr [edx + _ryi], eax
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [ecx*4 + _rzi2]
    mov ecx, dword ptr [edx + _rzi2]
    mov eax, dword ptr [esp + 0x78]
    sub ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x7c]
    mov ebx, dword ptr [edx + _rzi2]
    mov edx, dword ptr [esp + 0x80]
    add eax, ebx
    inc edi
    mov dword ptr [edx + _rzi], eax
engine_at_b5bf:
    inc esi
engine_at_b5c0:
    mov eax, dword ptr [esp + 0x18]
    cmp esi, eax
    {disp32} jl engine_at_b46d
    cmp edi, 2
    {disp32} jle engine_at_be53
    {noimm8s} mov edx, 0xffffffff
    {noimm8s} mov ebx, 0x7fffffff
    {noimm8s} mov esi, 0x80000000
    mov dword ptr [esp + 0x14], edx
    mov dword ptr [esp + 0x10], ebx
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [esp + 8], esi
    xor esi, esi
    {disp32} jmp engine_at_b6e2
engine_at_b5fb:
    mov ebp, esi
    mov ebx, dword ptr [_xdimen]
    shl ebp, 2
    shl ebx, 0xf
    mov ecx, dword ptr [ebp + _rzi]
    mov eax, dword ptr [ebp + _rxi]
    imul ebx
    idiv ecx
    mov ebx, dword ptr [_xdimen]
    shl ebx, 0xf
    add eax, ebx
    mov ecx, dword ptr [ebp + _rzi]
    mov dword ptr [ebp + _xsi], eax
    mov eax, dword ptr [ebp + _ryi]
    imul ebx
    idiv ecx
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    add eax, edx
    mov ecx, dword ptr [ebp + _xsi]
    mov dword ptr [ebp + _ysi], eax
    test ecx, ecx
    jge engine_at_b65d
    xor eax, eax
    mov dword ptr [ebp + _xsi], eax
engine_at_b65d:
    mov eax, esi
    mov edx, dword ptr [_xdimen]
    shl eax, 2
    shl edx, 0x10
    cmp edx, dword ptr [eax + _xsi]
    jge engine_at_b679
    mov dword ptr [eax + _xsi], edx
engine_at_b679:
    mov eax, esi
    shl eax, 2
    cmp dword ptr [eax + _ysi], 0
    jge engine_at_b68f
    xor ebp, ebp
    mov dword ptr [eax + _ysi], ebp
engine_at_b68f:
    mov eax, esi
    mov edx, dword ptr [_ydimen]
    shl eax, 2
    shl edx, 0x10
    cmp edx, dword ptr [eax + _ysi]
    jge engine_at_b6ab
    mov dword ptr [eax + _ysi], edx
engine_at_b6ab:
    mov eax, esi
    shl eax, 2
    mov ecx, dword ptr [esp + 0x10]
    mov edx, dword ptr [eax + _xsi]
    cmp edx, ecx
    jge engine_at_b6c6
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x14], esi
engine_at_b6c6:
    mov eax, esi
    shl eax, 2
    mov ebp, dword ptr [esp + 8]
    mov edx, dword ptr [eax + _xsi]
    cmp edx, ebp
    jle engine_at_b6e1
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 0xc], esi
engine_at_b6e1:
    inc esi
engine_at_b6e2:
    cmp esi, edi
    {disp32} jl engine_at_b5fb
    mov esi, dword ptr [esp + 0x14]
engine_at_b6ee:
    cmp esi, dword ptr [esp + 0xc]
    {disp32} je engine_at_b7f0
    lea ecx, [esi + 1]
    cmp ecx, edi
    jne engine_at_b701
    xor ecx, edi
engine_at_b701:
    mov ebp, esi
    shl ebp, 2
    mov eax, dword ptr [ebp + _xsi]
    {noimm8s} add eax, 0xffff
    sar eax, 0x10
    mov dword ptr [esp + 4], eax
    mov eax, ecx
    shl eax, 2
    mov esi, dword ptr [eax + _xsi]
    {noimm8s} add esi, 0xffff
    mov ebx, dword ptr [esp + 4]
    sar esi, 0x10
    cmp esi, ebx
    {disp32} jle engine_at_b7be
    mov edx, dword ptr [eax + _xsi]
    mov ebx, dword ptr [ebp + _xsi]
    mov eax, dword ptr [eax + _ysi]
    sub edx, ebx
    sub eax, dword ptr [ebp + _ysi]
    mov ebx, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [ebp + _xsi]
    shl edx, 0x10
    mov dword ptr [esp + 0x34], eax
    sub edx, ebx
    mov ebx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [ebp + _ysi]
    add edx, eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 0x3c], eax
    jmp engine_at_b7b6
engine_at_b794:
    mov eax, dword ptr [esp]
    sar eax, 0x10
    dec eax
    mov edx, dword ptr [esp]
    mov word ptr [ebp*2 + _umost], ax
    mov eax, dword ptr [esp + 0x34]
    lea ebx, [ebp + 1]
    add edx, eax
    mov dword ptr [esp + 0x3c], ebx
    mov dword ptr [esp], edx
engine_at_b7b6:
    mov ebp, dword ptr [esp + 0x3c]
    cmp esi, ebp
    jg engine_at_b794
engine_at_b7be:
    mov esi, ecx
    {disp32} jmp engine_at_b6ee
engine_at_b7c5:
    mov eax, dword ptr [esp]
    sar eax, 0x10
    mov edx, dword ptr [esp]
    mov word ptr [ebp*2 + _dmost], ax
    mov eax, dword ptr [esp + 0x34]
    lea ebx, [ebp + 1]
    add edx, eax
    mov dword ptr [esp + 0x3c], ebx
    mov dword ptr [esp], edx
engine_at_b7e6:
    mov ebp, dword ptr [esp + 0x3c]
    cmp esi, ebp
    jg engine_at_b7c5
engine_at_b7ee:
    mov esi, ecx
engine_at_b7f0:
    cmp esi, dword ptr [esp + 0x14]
    {disp32} je engine_at_b897
    lea ecx, [esi + 1]
    cmp ecx, edi
    jne engine_at_b803
    xor ecx, edi
engine_at_b803:
    mov ebp, ecx
    shl ebp, 2
    mov eax, dword ptr [ebp + _xsi]
    {noimm8s} add eax, 0xffff
    sar eax, 0x10
    mov dword ptr [esp + 4], eax
    mov eax, esi
    shl eax, 2
    mov esi, dword ptr [eax + _xsi]
    {noimm8s} add esi, 0xffff
    mov edx, dword ptr [esp + 4]
    sar esi, 0x10
    cmp esi, edx
    jle engine_at_b7ee
    mov edx, dword ptr [ebp + _xsi]
    mov ebx, dword ptr [eax + _xsi]
    sub edx, ebx
    mov ebx, edx
    mov edx, dword ptr [ebp + _ysi]
    sub edx, dword ptr [eax + _ysi]
    mov eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [ebp + _xsi]
    shl edx, 0x10
    mov dword ptr [esp + 0x34], eax
    sub edx, ebx
    mov ebx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [ebp + _ysi]
    add edx, eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 0x3c], eax
    {disp32} jmp engine_at_b7e6
engine_at_b897:
    mov eax, dword ptr [esp + 0x10]
    {noimm8s} add eax, 0xffff
    sar eax, 0x10
    mov dword ptr [esp + 0x50], eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} add eax, 0xffff
    mov ebx, dword ptr [_windowx1]
    sar eax, 0x10
    mov edi, dword ptr [_windowx1]
    mov dword ptr [esp + 0x4c], eax
    mov eax, dword ptr [esp + 0x50]
    mov ebp, dword ptr [_windowy1]
    mov dword ptr [esp + 0x3c], eax
    jmp engine_at_b936
engine_at_b8d3:
    add eax, edi
    movsx eax, word ptr [eax*2 + _startumost]
    mov edx, dword ptr [esp + 0x3c]
    sub eax, ebp
    movsx edx, word ptr [edx*2 + _umost]
    dec eax
    cmp edx, eax
    jle engine_at_b8f2
    mov eax, edx
engine_at_b8f2:
    mov edx, eax
    mov eax, dword ptr [esp + 0x3c]
    mov word ptr [eax*2 + _umost], dx
    lea edx, [eax + ebx]
    mov ecx, dword ptr [_windowy1]
    movsx edx, word ptr [edx*2 + _startdmost]
    movsx eax, word ptr [eax*2 + _dmost]
    sub edx, ecx
    cmp eax, edx
    jl engine_at_b921
    mov eax, edx
engine_at_b921:
    mov edx, eax
    mov eax, dword ptr [esp + 0x3c]
    lea esi, [eax + 1]
    mov word ptr [eax*2 + _dmost], dx
    mov dword ptr [esp + 0x3c], esi
engine_at_b936:
    mov eax, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [esp + 0x4c]
    jle engine_at_b8d3
    xor esi, esi
    mov dword ptr [esp + 0x44], esi
    {disp32} jmp engine_at_bb9e
engine_at_b94b:
    mov ax, word ptr [ecx*2 + _smostwall]
    and ah, 0x3f
    cwde
    mov dword ptr [esp + 0x40], eax
    shl eax, 2
    mov edi, dword ptr [esp + 0x4c]
    mov edx, dword ptr [eax + _xb1]
    mov ebp, dword ptr [eax + _xb2]
    mov dword ptr [esp + 0x48], edx
    cmp edx, edi
    {disp32} jg engine_at_bb9a
    cmp ebp, dword ptr [esp + 0x50]
    {disp32} jl engine_at_bb9a
    mov edx, dword ptr [eax + _yb1]
    mov ebx, dword ptr [esp + 0x68]
    shl edx, 8
    cmp edx, ebx
    jl engine_at_b9a6
    mov eax, dword ptr [eax + _yb2]
    shl eax, 8
    cmp eax, ebx
    {disp32} jge engine_at_bb9a
engine_at_b9a6:
    mov eax, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _thewall]
    mov dword ptr [esp + 0x3c], eax
    shl eax, 5
    mov edx, dword ptr [eax + _wall]
    mov dword ptr [esp + 0x24], edx
    mov edx, dword ptr [eax + _wall + 4]
    movsx eax, word ptr [eax + _wall + 8]
    mov dword ptr [esp + 0x3c], eax
    shl eax, 5
    mov esi, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0x74]
    mov dword ptr [esp + 0x20], edx
    mov eax, dword ptr [eax + 4]
    mov ecx, edx
    sub eax, edx
    sub esi, dword ptr [esp + 0x24]
    imul esi, eax
    mov edx, dword ptr [esp + 0x74]
    mov ebx, dword ptr [esp + 0x24]
    mov edx, dword ptr [edx]
    mov eax, dword ptr [esp + 0x1c]
    sub edx, ebx
    sub eax, ecx
    imul eax, edx
    sub esi, eax
    mov eax, dword ptr [esp + 0x40]
    shl eax, 2
    mov dword ptr [esp + 0x3c], esi
    mov edx, dword ptr [eax + _yb1]
    mov esi, dword ptr [esp + 0x68]
    shl edx, 8
    cmp edx, esi
    jge engine_at_ba45
    mov eax, dword ptr [eax + _yb2]
    shl eax, 8
    cmp eax, esi
    jge engine_at_ba45
    {noimm8s} mov dword ptr [esp + 0x3c], 0xffffffff
engine_at_ba45:
    mov edx, dword ptr [esp + 0x3c]
    test edx, edx
    jl engine_at_ba77
    {disp32} jne engine_at_bb9a
    mov eax, dword ptr [esp + 0x40]
    movsx eax, word ptr [eax*2 + _thewall]
    mov edx, dword ptr [esp + 0x74]
    shl eax, 5
    mov bx, word ptr [edx + 0x21]
    cmp bx, word ptr [eax + _wall + 10]
    {disp32} jne engine_at_bb9a
engine_at_ba77:
    mov eax, dword ptr [esp + 0x48]
    mov ecx, dword ptr [esp + 0x50]
    cmp eax, ecx
    jge engine_at_ba87
    mov dword ptr [esp + 0x48], ecx
engine_at_ba87:
    mov esi, dword ptr [esp + 0x4c]
    cmp ebp, esi
    jle engine_at_ba91
    mov ebp, esi
engine_at_ba91:
    mov eax, dword ptr [esp + 0x44]
    add eax, eax
    movsx edx, word ptr [eax + _smostwall]
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x4000
    jb engine_at_bacc
    mov ebx, dword ptr [esp + 0x40]
    shl ebx, 2
    {noimm8s} cmp edx, 0x4000
    jbe engine_at_bb08
    {noimm8s} cmp edx, 0x8000
    {disp32} je engine_at_bb56
    {disp32} jmp engine_at_bb9a
engine_at_bacc:
    test edx, edx
    {disp32} jne engine_at_bb9a
    mov ebx, dword ptr [esp + 0x48]
    cmp ebp, ebx
    {disp32} jl engine_at_bb9a
    sub ebp, ebx
    xor eax, eax
    {disp8} lea ecx, [ebp + ebp]
    lea edi, [ebx + ebx]
    add ecx, 2
    {noimm8s} add edi, OFFSET FLAT:_dmost
    test cl, 1
    je engine_at_bafa
    stosb byte ptr es:[edi], al
engine_at_bafa:
    shr ecx, 2
    jae engine_at_bb01
    stosw word ptr es:[edi], ax
engine_at_bb01:
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_bb9a
engine_at_bb08:
    movsx eax, word ptr [eax + _smoststart]
    sub eax, dword ptr [ebx + _xb1]
    mov edx, dword ptr [esp + 0x48]
    mov dword ptr [esp + 0x3c], edx
    jmp engine_at_bb4c
engine_at_bb1f:
    lea ebx, [edx + eax]
    add ebx, ebx
    add edx, edx
    movsx ecx, word ptr [ebx + _smost]
    movsx esi, word ptr [edx + _umost]
    dec ecx
    cmp ecx, esi
    jle engine_at_bb48
    mov bx, word ptr [ebx + _smost]
    dec ebx
    mov word ptr [edx + _umost], bx
engine_at_bb48:
    inc dword ptr [esp + 0x3c]
engine_at_bb4c:
    mov edx, dword ptr [esp + 0x3c]
    cmp ebp, edx
    jge engine_at_bb1f
    jmp engine_at_bb9a
engine_at_bb56:
    mov edx, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax + _smoststart]
    mov edi, dword ptr [ebx + _xb1]
    mov dword ptr [esp + 0x3c], edx
    sub eax, edi
    jmp engine_at_bb92
engine_at_bb6f:
    lea edx, [esi + eax]
    add edx, edx
    lea ebx, [esi + esi]
    mov cx, word ptr [edx + _smost]
    cmp cx, word ptr [ebx + _dmost]
    jge engine_at_bb8e
    mov word ptr [ebx + _dmost], cx
engine_at_bb8e:
    inc dword ptr [esp + 0x3c]
engine_at_bb92:
    mov esi, dword ptr [esp + 0x3c]
    cmp ebp, esi
    jge engine_at_bb6f
engine_at_bb9a:
    inc dword ptr [esp + 0x44]
engine_at_bb9e:
    mov ecx, dword ptr [esp + 0x44]
    movsx eax, word ptr [_smostwallcnt]
    cmp eax, ecx
    {disp32} jg engine_at_b94b
    movsx eax, word ptr [_searchit]
    cmp eax, 1
    jl engine_at_bc21
    mov esi, dword ptr [esp + 0x50]
    mov eax, dword ptr [_searchx]
    cmp eax, esi
    jl engine_at_bc21
    cmp eax, dword ptr [esp + 0x4c]
    jg engine_at_bc21
    lea edx, [eax + eax]
    mov ebp, dword ptr [_searchy]
    movsx eax, word ptr [edx + _umost]
    cmp eax, ebp
    jg engine_at_bc21
    movsx eax, word ptr [edx + _dmost]
    cmp eax, ebp
    jl engine_at_bc21
    mov eax, dword ptr [esp + 0x84]
    {noimm8s} mov ecx, 3
    {noimm8s} mov esi, 1
    mov word ptr [_searchsector], ax
    mov word ptr [_searchstat], cx
    mov eax, dword ptr [esp + 0xbc]
    mov word ptr [_searchit], si
    mov word ptr [_searchwall], ax
engine_at_bc21:
    xor eax, eax
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [_globalorientation], eax
    mov eax, dword ptr [esp + 0xc0]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_bc4d
    xor edi, edi
    mov word ptr [_globalpicnum], di
engine_at_bc4d:
    movsx edx, word ptr [_globalpicnum]
    cmp dword ptr [edx*4 + _waloff], 0
    jne engine_at_bc65
    mov eax, edx
    call loadtile_
engine_at_bc65:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    mov eax, dword ptr [eax*4 + _waloff]
    mov dword ptr [_globalbufplc], eax
    xor eax, eax
    mov al, byte ptr [esp + 0xc8]
    mov dword ptr [_globalpal], eax
    movsx eax, byte ptr [esp + 0xcc]
    add eax, 6
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [esp + 0x70]
    mov al, byte ptr [eax + 0x1a]
    and al, 1
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_bcd9
    mov eax, dword ptr [esp + 0x70]
    mov esi, dword ptr [_globalshade]
    movsx eax, byte ptr [eax + 0x14]
    add esi, eax
    mov dword ptr [_globalshade], esi
    jmp engine_at_bcef
engine_at_bcd9:
    mov eax, dword ptr [esp + 0x70]
    mov ecx, dword ptr [_globalshade]
    movsx eax, byte ptr [eax + 0x15]
    add ecx, eax
    mov dword ptr [_globalshade], ecx
engine_at_bcef:
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x70]
    mov dl, byte ptr [eax + 0x1e]
    test dl, dl
    je engine_at_bd1c
    mov al, dl
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_bd1c:
    movsx eax, word ptr [_globalpicnum]
    mov al, byte ptr [eax + _picsiz]
    {noimm8s} and eax, 0xff
    mov dword ptr [esp + 0x3c], eax
    mov edi, dword ptr [esp + 0x3c]
    sar eax, 4
    and edi, 0xf
    and eax, 0xf
    mov dword ptr [esp + 0x3c], edi
    mov dword ptr [esp], eax
    mov cl, byte ptr [esp + 0x3c]
    {noimm8s} mov eax, 1
    mov ebp, dword ptr [esp + 0x94]
    shl eax, cl
    cmp eax, ebp
    je engine_at_bd87
    lea eax, [edi + 1]
    mov dword ptr [esp + 0x3c], eax
    mov ebx, ebp
    mov ecx, dword ptr [esp + 0x3c]
    mov eax, dword ptr [_globalx1]
    imul ebx
    shrd eax, edx, cl
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [_globalx2]
    imul ebx
    shrd eax, edx, cl
    mov dword ptr [_globalx2], eax
engine_at_bd87:
    mov edi, dword ptr [_globalxpanning]
    mov ebp, dword ptr [_globalypanning]
    mov esi, dword ptr [_globalx2]
    mov eax, dword ptr [_globalx1]
    mov ebx, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 6
    mov esi, dword ptr [_globaly2]
    mov dword ptr [_globalxpanning], eax
    mov edx, eax
    mov ebx, ebp
    neg edx
    mov eax, dword ptr [_globaly1]
    mov dword ptr [_globalxpanning], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 6
    mov edx, dword ptr [_globalx1]
    mov ecx, dword ptr [_globalx2]
    mov dword ptr [_globalypanning], eax
    mov ebx, eax
    mov eax, dword ptr [_halfxdimen]
    sub edx, ecx
    imul edx, eax
    mov esi, dword ptr [_globaly2]
    mov dword ptr [_globalx1], edx
    mov edx, dword ptr [_globaly1]
    sub edx, esi
    imul edx, eax
    neg ebx
    mov dword ptr [_globalypanning], ebx
    mov al, byte ptr [esp + 0xd4]
    mov dword ptr [_globaly1], edx
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_be3a
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [esp + 0x3c]
    call msethlineshift_
    jmp engine_at_be46
engine_at_be3a:
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [esp + 0x3c]
    call tsethlineshift_
engine_at_be46:
    mov edx, dword ptr [esp + 0x4c]
    mov eax, dword ptr [esp + 0x50]
    call ceilspritescan_
engine_at_be53:
    {noimm8s} add esp, 0xd8
    {disp32} jmp engine_at_6309
ceilspritescan_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    push edx
    movsx ebx, word ptr [eax*2 + _umost]
    mov ecx, ebx
    cmp ebx, -1
    jge engine_at_be78
    {noimm8s} mov ebx, 0xffffffff
engine_at_be78:
    mov esi, dword ptr [_ydimen]
    dec esi
    cmp ebx, esi
    jle engine_at_be85
    mov ebx, esi
engine_at_be85:
    test ecx, ecx
    jge engine_at_be8b
    xor ecx, ecx
engine_at_be8b:
    mov edx, dword ptr [_ydimen]
    cmp ecx, edx
    jle engine_at_be97
    mov ecx, edx
engine_at_be97:
    mov esi, eax
    {disp32} jmp engine_at_bf81
engine_at_be9e:
    movsx ebp, word ptr [esi*2 + _dmost]
    movsx edi, word ptr [esi*2 + _umost]
    lea eax, [ebp - 1]
    cmp edi, eax
    {disp32} jge engine_at_bf3a
    cmp edi, -1
    jge engine_at_bec3
    {noimm8s} mov edi, 0xffffffff
engine_at_bec3:
    mov eax, dword ptr [_ydimen]
    dec eax
    cmp edi, eax
    jle engine_at_becf
    mov edi, eax
engine_at_becf:
    test ebp, ebp
    jge engine_at_bed5
    xor ebp, ebp
engine_at_bed5:
    mov eax, dword ptr [_ydimen]
    cmp ebp, eax
    jle engine_at_bee0
    mov ebp, eax
engine_at_bee0:
    cmp edi, ecx
    jl engine_at_befc
engine_at_bee4:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_bef8
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call ceilspritehline_
    jmp engine_at_bee4
engine_at_bef8:
    mov ebx, edi
    jmp engine_at_bf1b
engine_at_befc:
    cmp ebx, edi
    jge engine_at_bf0d
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call ceilspritehline_
    jmp engine_at_befc
engine_at_bf0d:
    cmp ebx, edi
    jle engine_at_bf1b
    dec ebx
    mov dword ptr [ebx*4 + _lastx + 4], esi
    jmp engine_at_bf0d
engine_at_bf1b:
    cmp ecx, ebp
    jle engine_at_bf2c
    dec ecx
    lea eax, [esi - 1]
    mov edx, ecx
    call ceilspritehline_
    jmp engine_at_bf1b
engine_at_bf2c:
    cmp ecx, ebp
    jge engine_at_bf80
    inc ecx
    mov dword ptr [ecx*4 + _sectorborder + 508], esi
    jmp engine_at_bf2c
engine_at_bf3a:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_bf4e
    inc ebx
    lea eax, [esi - 1]
    mov edx, ebx
    call ceilspritehline_
    jmp engine_at_bf3a
engine_at_bf4e:
    movsx ebx, word ptr [esi*2 + _umost + 2]
    mov ecx, ebx
    cmp ebx, -1
    jge engine_at_bf62
    {noimm8s} mov ebx, 0xffffffff
engine_at_bf62:
    mov eax, dword ptr [_ydimen]
    dec eax
    cmp ebx, eax
    jle engine_at_bf6e
    mov ebx, eax
engine_at_bf6e:
    test ecx, ecx
    jge engine_at_bf74
    xor ecx, ecx
engine_at_bf74:
    mov edx, dword ptr [_ydimen]
    cmp ecx, edx
    jle engine_at_bf80
    mov ecx, edx
engine_at_bf80:
    inc esi
engine_at_bf81:
    cmp esi, dword ptr [esp]
    {disp32} jl engine_at_be9e
engine_at_bf8a:
    lea eax, [ecx - 1]
    cmp ebx, eax
    jge engine_at_bf9f
    mov eax, dword ptr [esp]
    inc ebx
    dec eax
    mov edx, ebx
    call ceilspritehline_
    jmp engine_at_bf8a
engine_at_bf9f:
    call faketimerhandler_
    add esp, 4
    {disp32} jmp engine_at_0d15
ceilspritehline_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    push eax
    mov ebp, edx
    mov edi, dword ptr [edx*4 + _lastx]
    cmp edi, eax
    {disp32} jg engine_at_c346
    mov ebx, dword ptr [_globalhoriz]
    mov eax, edx
    mov ecx, dword ptr [_horizycent]
    sub eax, ebx
    mov edx, dword ptr [_horizlookup]
    add eax, ecx
    mov ebx, dword ptr [edx + eax*4]
    mov eax, dword ptr [_globalzd]
    imul ebx
    shrd eax, edx, 0x14
    mov ecx, eax
    mov eax, dword ptr [_globalx2]
    imul eax, edi
    mov esi, dword ptr [_globalx1]
    mov ebx, ecx
    add eax, esi
    imul ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [_globalxpanning]
    add edx, eax
    mov eax, dword ptr [_globaly2]
    imul eax, edi
    mov dword ptr [esp + 0x24], edx
    add eax, dword ptr [_globaly1]
    imul ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [_globalypanning]
    add edx, eax
    mov eax, dword ptr [_globalx2]
    mov dword ptr [esp + 0x28], edx
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [_globaly2]
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [_asm2], eax
    mov eax, ecx
    mov ebx, dword ptr [_globvis]
    test eax, eax
    jns engine_at_c060
    neg eax
engine_at_c060:
    sar eax, 4
    imul ebx
    mov eax, dword ptr [_globalshade]
    add edx, eax
    mov dword ptr [_asm3], edx
    test edx, edx
    jge engine_at_c07e
    xor ecx, ecx
    mov dword ptr [_asm3], ecx
engine_at_c07e:
    movsx eax, word ptr [_numpalookups]
    cmp eax, dword ptr [_asm3]
    jg engine_at_c093
    dec eax
    mov dword ptr [_asm3], eax
engine_at_c093:
    mov edx, dword ptr [_asm3]
    mov eax, dword ptr [_globalpal]
    shl edx, 8
    mov eax, dword ptr [eax*4 + _palookup]
    add eax, edx
    mov dword ptr [_asm3], eax
    mov eax, ebp
    mov ebp, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ebp, 2
    {disp32} jl engine_at_c2e9
    mov ecx, dword ptr [esp]
    mov edx, dword ptr [_asm1]
    mov ebx, dword ptr [_viewoffset]
    mov esi, dword ptr [_chainplace]
    mov eax, dword ptr [eax + _ylookup]
    mov dword ptr [esp + 0x14], edx
    add edi, ebx
    add ecx, ebx
    add eax, esi
    shl edx, 2
    mov dword ptr [esp], ecx
    mov dword ptr [esp + 0x1c], eax
    mov dword ptr [_asm1], edx
    mov edx, dword ptr [_asm2]
    lea eax, [edi + 3]
    mov dword ptr [esp + 0x18], edx
    shl edx, 2
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [_asm2], edx
    cmp ecx, eax
    jge engine_at_c11a
    mov dword ptr [esp + 0x20], ecx
engine_at_c11a:
    mov edx, dword ptr [esp + 0x18]
    lea eax, [edi + 1]
    mov ebx, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x28]
    mov ecx, dword ptr [esp + 0x1c]
    add eax, edx
    {noimm8s} mov esi, 1
    mov dword ptr [esp + 4], eax
    mov edx, edi
    mov eax, dword ptr [esp + 0x24]
    sar edx, 2
    add eax, ebx
    add ecx, edx
    mov dword ptr [esp + 8], eax
    mov ebx, edi
    mov dword ptr [esp + 0x10], ecx
    mov eax, dword ptr [esp]
    and ebx, 3
    sub eax, edi
    mov cl, bl
    sar eax, 2
    shl esi, cl
    mov ecx, eax
    mov dl, byte ptr [_globalorientation]
    shl ecx, 0x10
    test dl, 2
    {disp32} jne engine_at_c221
    mov edx, dword ptr [esp + 0x20]
    mov ebp, edi
    cmp edi, edx
    jg engine_at_c1b8
    {noimm8s} mov eax, 0x3c5
    mov edi, dword ptr [esp + 0x10]
    mov edx, esi
    mov ebx, dword ptr [esp + 0x24]
    call outp_
    mov esi, dword ptr [esp + 0x28]
    mov eax, dword ptr [_globalbufplc]
    xor edx, edx
    call mhline_
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x28], eax
engine_at_c1b8:
    cmp ebp, dword ptr [esp + 0x20]
    {disp32} jg engine_at_c346
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, 0x3c5
    mov esi, dword ptr [esp + 0x28]
    mov ecx, ebp
    mov ebx, dword ptr [esp + 0x24]
    and ecx, 3
    mov edi, ebp
    shl edx, cl
    sar edi, 2
    call outp_
    mov edx, dword ptr [esp + 0x1c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [_globalbufplc]
    sub ecx, ebp
    add edi, edx
    sar ecx, 2
    xor edx, edx
    shl ecx, 0x10
    call mhlineskipmodify_
    mov eax, dword ptr [esp + 0x14]
    mov ebx, dword ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 0x28]
    add ebx, eax
    mov eax, dword ptr [esp + 0x18]
    inc ebp
    add ecx, eax
    mov dword ptr [esp + 0x24], ebx
    mov dword ptr [esp + 0x28], ecx
    jmp engine_at_c1b8
engine_at_c221:
    {noimm8s} mov eax, 4
    {noimm8s} mov edx, 0x3ce
    out dx, al
    mov eax, dword ptr [esp + 0x20]
    mov ebp, edi
    cmp edi, eax
    jg engine_at_c276
    {noimm8s} mov eax, 0x3c5
    mov edx, esi
    mov edi, dword ptr [esp + 0x10]
    call outp_
    {noimm8s} mov edx, 0x3cf
    mov eax, ebx
    mov esi, dword ptr [esp + 0x28]
    out dx, al
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_globalbufplc]
    xor edx, edx
    call thline_
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x28], eax
engine_at_c276:
    cmp ebp, dword ptr [esp + 0x20]
    {disp32} jg engine_at_c346
    {noimm8s} mov edx, 1
    mov ebx, ebp
    {noimm8s} mov eax, 0x3c5
    and ebx, 3
    mov esi, dword ptr [esp + 0x28]
    mov cl, bl
    mov edi, ebp
    shl edx, cl
    sar edi, 2
    call outp_
    {noimm8s} mov edx, 0x3cf
    mov eax, ebx
    mov ecx, dword ptr [esp + 0x1c]
    out dx, al
    add edi, ecx
    mov ecx, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x24]
    sub ecx, ebp
    mov eax, dword ptr [_globalbufplc]
    sar ecx, 2
    xor edx, edx
    shl ecx, 0x10
    call thlineskipmodify_
    mov eax, dword ptr [esp + 0x14]
    mov esi, dword ptr [esp + 0x24]
    mov edi, dword ptr [esp + 0x28]
    add esi, eax
    mov eax, dword ptr [esp + 0x18]
    inc ebp
    add edi, eax
    mov dword ptr [esp + 0x24], esi
    mov dword ptr [esp + 0x28], edi
    jmp engine_at_c276
engine_at_c2e9:
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [eax + _ylookup]
    mov edx, dword ptr [_frameplace]
    add eax, edi
    sub ecx, edi
    add eax, edx
    mov edx, dword ptr [_viewoffset]
    shl ecx, 0x10
    add edx, eax
    mov ah, byte ptr [_globalorientation]
    mov dword ptr [esp + 0x1c], edx
    test ah, 2
    jne engine_at_c330
    mov esi, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_globalbufplc]
    mov edi, edx
    xor edx, edx
    call mhline_
    jmp engine_at_c346
engine_at_c330:
    mov esi, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_globalbufplc]
    mov edi, edx
    xor edx, edx
    call thline_
engine_at_c346:
    add esp, 0x2c
    {disp32} jmp engine_at_0d15
overwritesprite_:
    push esi
    push edi
    push ebp
    sub esp, 0x38
    mov edi, eax
    mov ebp, edx
    mov esi, ebx
    mov dl, cl
    movsx eax, bx
    movsx ebx, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0x20], eax
    movsx eax, si
    mov dword ptr [esp + 0xc], ebx
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    cmp dword ptr [esp + 0xc], 0
    {disp32} jle engine_at_c819
    cmp dword ptr [esp + 0x20], 0
    {disp32} jle engine_at_c819
    test dl, dl
    jge engine_at_c3a8
    xor dl, dl
engine_at_c3a8:
    mov bx, word ptr [_numpalookups]
    movsx ax, dl
    cmp ax, bx
    jl engine_at_c3c0
    mov dl, byte ptr [_numpalookups]
    dec dl
engine_at_c3c0:
    xor eax, eax
    movsx ebx, dl
    mov al, byte ptr [esp + 0x4c]
    shl ebx, 8
    mov eax, dword ptr [eax*4 + _palookup]
    add eax, ebx
    mov dword ptr [esp + 0x14], eax
    movsx eax, si
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_c3eb
    call loadtile_
engine_at_c3eb:
    movsx eax, si
    mov eax, dword ptr [eax*4 + _waloff]
    mov ebx, dword ptr [_stereofps]
    mov dword ptr [esp + 0x1c], eax
    test ebx, ebx
    je engine_at_c412
    cmp dword ptr [_stereopage], 0
    jne engine_at_c412
    add edi, dword ptr [_stereopixelwidth]
engine_at_c412:
    mov al, byte ptr [esp + 0x48]
    mov dword ptr [esp + 0x18], edi
    mov dword ptr [esp + 0x2c], ebp
    and al, 1
    {noimm8s} and eax, 0xff
    test eax, eax
    {disp32} jle engine_at_c4ac
    mov eax, dword ptr [esp + 0xc]
    sar eax, 1
    sub edi, eax
    mov eax, dword ptr [esp + 0x20]
    sar eax, 1
    mov dword ptr [esp + 0x18], edi
    sub ebp, eax
    mov al, byte ptr [esp + 0x48]
    mov dword ptr [esp + 0x2c], ebp
    and al, 8
    {noimm8s} and eax, 0xff
    jne engine_at_c471
    movsx eax, si
    mov eax, dword ptr [eax*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    mov ebx, edi
    movsx eax, al
    sub ebx, eax
    mov dword ptr [esp + 0x18], ebx
    jmp engine_at_c48d
engine_at_c471:
    movsx eax, si
    mov eax, dword ptr [eax*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    movsx eax, al
    lea edx, [edi + eax]
    mov dword ptr [esp + 0x18], edx
engine_at_c48d:
    movsx eax, si
    mov eax, dword ptr [eax*4 + _picanm]
    sar eax, 0x10
    {noimm8s} and eax, 0xff
    mov ecx, dword ptr [esp + 0x2c]
    movsx eax, al
    sub ecx, eax
    mov dword ptr [esp + 0x2c], ecx
engine_at_c4ac:
    mov al, byte ptr [esp + 0x48]
    and al, 2
    {noimm8s} and eax, 0xff
    test eax, eax
    {disp32} jle engine_at_c54c
    mov ebx, dword ptr [_xyaspect]
    mov eax, dword ptr [_xdimenscale]
    imul ebx
    shrd eax, edx, 0x10
    mov esi, dword ptr [_windowx1]
    mov ebp, dword ptr [_windowx2]
    mov ebx, eax
    add esi, ebp
    mov eax, dword ptr [esp + 0x18]
    inc esi
    {noimm8s} sub eax, 0xa0
    sar esi, 1
    imul ebx
    shrd eax, edx, 0x10
    add esi, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x18], esi
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, dword ptr [_windowy1]
    mov edx, dword ptr [_windowy2]
    lea ebx, [esi + eax]
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 8], ebx
    add ecx, edx
    mov ebx, dword ptr [_xdimenscale]
    sub eax, 0x64
    inc ecx
    imul ebx
    shrd eax, edx, 0x10
    sar ecx, 1
    mov ebx, dword ptr [_xdimenscale]
    add ecx, eax
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x2c], ecx
    imul ebx
    shrd eax, edx, 0x10
    lea ebx, [ecx + eax]
    mov dword ptr [esp + 0x24], ebx
    jmp engine_at_c566
engine_at_c54c:
    mov eax, dword ptr [esp + 0x18]
    add eax, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x20]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x2c]
    add eax, edi
    mov dword ptr [esp + 0x24], eax
engine_at_c566:
    mov eax, dword ptr [esp + 8]
    dec eax
    mov dword ptr [esp + 0x10], eax
    mov al, byte ptr [esp + 0x48]
    mov ebp, dword ptr [esp + 0x18]
    and al, 2
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_c5d2
    mov ebx, dword ptr [_windowx1]
    cmp ebp, ebx
    jge engine_at_c58e
    mov ebp, ebx
engine_at_c58e:
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [_windowx2]
    cmp eax, ecx
    jle engine_at_c5a0
    mov dword ptr [esp + 0x10], ecx
engine_at_c5a0:
    mov esi, dword ptr [esp + 0x10]
    cmp ebp, esi
    {disp32} jg engine_at_c819
    cmp esi, dword ptr [_windowx1]
    {disp32} jl engine_at_c819
    cmp ebp, dword ptr [_windowx2]
    {disp32} jg engine_at_c819
    mov eax, dword ptr [_xdimscale]
    shl eax, 8
    mov dword ptr [esp + 0x28], eax
    jmp engine_at_c615
engine_at_c5d2:
    test ebp, ebp
    jge engine_at_c5d8
    xor ebp, ebp
engine_at_c5d8:
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [_xdim]
    cmp eax, ecx
    jl engine_at_c5ed
    lea eax, [ecx - 1]
    mov dword ptr [esp + 0x10], eax
engine_at_c5ed:
    mov esi, dword ptr [esp + 0x10]
    cmp ebp, esi
    {disp32} jg engine_at_c819
    test esi, esi
    {disp32} jl engine_at_c819
    cmp ebp, dword ptr [_xdim]
    {disp32} jg engine_at_c819
    {noimm8s} mov dword ptr [esp + 0x28], 0x1000000
engine_at_c615:
    mov al, byte ptr [esp + 0x48]
    and al, 0x10
    {noimm8s} and eax, 0xff
    test eax, eax
    {disp32} jle engine_at_c80a
    neg dword ptr [esp + 0x28]
    {disp32} jmp engine_at_c80a
engine_at_c631:
    xor ecx, ecx
    mov al, byte ptr [esp + 0x48]
    mov dword ptr [esp + 0x30], ecx
    and al, 0x10
    {noimm8s} and eax, 0xff
    test eax, eax
    jle engine_at_c65c
    mov eax, dword ptr [esp + 0x2c]
    mov esi, dword ptr [esp + 0x24]
    mov edi, dword ptr [esp + 0x28]
    sub eax, esi
    imul eax, edi
    dec eax
    mov dword ptr [esp + 0x30], eax
engine_at_c65c:
    mov al, byte ptr [esp + 0x48]
    and al, 2
    mov edi, dword ptr [esp + 8]
    mov edx, dword ptr [esp + 0x18]
    mov ecx, ebp
    {noimm8s} and eax, 0xff
    sub ecx, edx
    mov dl, byte ptr [esp + 0x48]
    dec edi
    and dl, 8
    sub edi, ebp
    mov byte ptr [esp + 0x34], dl
    test eax, eax
    {disp32} jle engine_at_c706
    mov ebx, dword ptr [_yxaspect]
    mov eax, dword ptr [_xdimscale]
    imul ebx
    shrd eax, edx, 0x10
    xor ebx, ebx
    mov bl, byte ptr [esp + 0x34]
    test ebx, ebx
    jne engine_at_c6aa
    mov ebx, eax
    mov eax, ecx
    jmp engine_at_c6ae
engine_at_c6aa:
    mov ebx, eax
    mov eax, edi
engine_at_c6ae:
    imul ebx
    shrd eax, edx, 0x10
    cmp eax, dword ptr [esp + 0xc]
    {disp32} jge engine_at_c819
    imul eax, dword ptr [esp + 0x20]
    mov esi, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [esp + 0x2c]
    add esi, eax
    movsx eax, word ptr [ebp*2 + _startumost]
    sub eax, ebx
    test eax, eax
    jle engine_at_c6f2
    mov ebx, dword ptr [esp + 0x28]
    imul ebx, eax
    mov ecx, dword ptr [esp + 0x30]
    add ecx, ebx
    mov ebx, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 0x30], ecx
    add ebx, eax
engine_at_c6f2:
    mov edi, dword ptr [esp + 0x24]
    movsx eax, word ptr [ebp*2 + _startdmost]
    cmp eax, edi
    jge engine_at_c74f
    mov edi, eax
    jmp engine_at_c74f
engine_at_c706:
    xor eax, eax
    mov al, dl
    test eax, eax
    jne engine_at_c71b
    imul ecx, dword ptr [esp + 0x20]
    mov esi, dword ptr [esp + 0x1c]
    add esi, ecx
    jmp engine_at_c726
engine_at_c71b:
    mov esi, dword ptr [esp + 0x20]
    imul esi, edi
    add esi, dword ptr [esp + 0x1c]
engine_at_c726:
    mov ebx, dword ptr [esp + 0x2c]
    test ebx, ebx
    jge engine_at_c73f
    mov eax, ebx
    mov edx, dword ptr [esp + 0x28]
    neg eax
    imul eax, edx
    add dword ptr [esp + 0x30], eax
    xor ebx, ebx
engine_at_c73f:
    mov edi, dword ptr [esp + 0x24]
    mov ecx, dword ptr [_ydim]
    cmp edi, ecx
    jle engine_at_c74f
    mov edi, ecx
engine_at_c74f:
    cmp edi, ebx
    {disp32} jle engine_at_c809
    mov eax, ebx
    mov ecx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp ecx, 2
    jl engine_at_c7b0
    mov ecx, ebp
    mov eax, dword ptr [eax + _ylookup]
    sar ecx, 2
    add eax, ecx
    mov ecx, dword ptr [_chainplace]
    add ecx, eax
    mov eax, ebp
    and eax, 3
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp], ecx
    mov cl, byte ptr [esp + 4]
    {noimm8s} mov eax, 0x100
    shl eax, cl
    {noimm8s} mov edx, 0x3c4
    add eax, 2
    out dx, ax
    mov eax, dword ptr [esp + 4]
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    out dx, ax
    jmp engine_at_c7c3
engine_at_c7b0:
    mov eax, dword ptr [eax + _ylookup]
    mov ecx, dword ptr [_frameplace]
    add eax, ebp
    add ecx, eax
    mov dword ptr [esp], ecx
engine_at_c7c3:
    mov al, byte ptr [esp + 0x48]
    and al, 4
    mov ecx, edi
    sub ecx, ebx
    shl ecx, 8
    {noimm8s} and eax, 0xff
    {noimm8s} sub ecx, 0xe8
    test eax, eax
    jle engine_at_c7f5
    mov edi, dword ptr [esp]
    mov edx, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x28]
    call tvlineasm1_
    jmp engine_at_c809
engine_at_c7f5:
    mov edi, dword ptr [esp]
    mov edx, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x28]
    call mvlineasm1_
engine_at_c809:
    inc ebp
engine_at_c80a:
    cmp ebp, dword ptr [esp + 0x10]
    {disp32} jle engine_at_c631
    call faketimerhandler_
engine_at_c819:
    add esp, 0x38
    {disp32} jmp engine_at_1225a
permanentwritesprite_:
    push esi
    push edi
    push ebp
    sub esp, 0x7c
    mov esi, eax
    mov ebp, edx
    mov byte ptr [esp + 0x78], cl
    mov edx, ebx
    movsx eax, bx
    movsx edi, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0x6c], eax
    movsx eax, bx
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    test edi, edi
    {disp32} jle engine_at_cc0b
    cmp dword ptr [esp + 0x6c], 0
    {disp32} jle engine_at_cc0b
    cmp byte ptr [esp + 0x78], 0
    jge engine_at_c87d
    xor bl, bl
    mov byte ptr [esp + 0x78], bl
engine_at_c87d:
    movsx ax, byte ptr [esp + 0x78]
    cmp ax, word ptr [_numpalookups]
    jl engine_at_c897
    mov al, byte ptr [_numpalookups]
    dec al
    mov byte ptr [esp + 0x78], al
engine_at_c897:
    xor eax, eax
    movsx ebx, byte ptr [esp + 0x78]
    mov al, byte ptr [esp + 0x9c]
    shl ebx, 8
    mov eax, dword ptr [eax*4 + _palookup]
    add eax, ebx
    mov dword ptr [esp + 0x5c], eax
    movsx eax, dx
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_c8c7
    call loadtile_
engine_at_c8c7:
    movsx eax, dx
    mov dword ptr [esp + 0x48], esi
    mov dword ptr [esp + 0x4c], ebp
    mov eax, dword ptr [eax*4 + _waloff]
    mov edx, dword ptr [esp + 0x6c]
    mov dword ptr [esp + 0x44], eax
    lea eax, [esi + edi]
    add edx, ebp
    test esi, esi
    jg engine_at_c8ec
    xor esi, esi
engine_at_c8ec:
    mov edi, dword ptr [esp + 0x8c]
    cmp esi, edi
    jle engine_at_c907
    mov ebp, dword ptr [esp + 0x48]
    test ebp, ebp
    jle engine_at_c903
    mov ebx, ebp
    jmp engine_at_c909
engine_at_c903:
    xor ebx, ebx
    jmp engine_at_c909
engine_at_c907:
    mov ebx, edi
engine_at_c909:
    mov dword ptr [esp + 0x54], ebx
    mov ebx, dword ptr [_xdim]
    cmp eax, ebx
    jge engine_at_c91b
    mov ecx, eax
    jmp engine_at_c91d
engine_at_c91b:
    mov ecx, ebx
engine_at_c91d:
    mov ebx, dword ptr [esp + 0x94]
    inc ebx
    cmp ecx, ebx
    jge engine_at_c937
    mov ecx, dword ptr [_xdim]
    cmp eax, ecx
    jl engine_at_c939
    mov eax, ecx
    jmp engine_at_c939
engine_at_c937:
    mov eax, ebx
engine_at_c939:
    mov dword ptr [esp + 0x60], eax
    test eax, eax
    {disp32} jl engine_at_cc0b
    mov ebx, dword ptr [esp + 0x54]
    cmp ebx, dword ptr [_xdim]
    {disp32} jge engine_at_cc0b
    cmp eax, ebx
    {disp32} jle engine_at_cc0b
    mov ebp, dword ptr [esp + 0x4c]
    test ebp, ebp
    jle engine_at_c969
    mov eax, ebp
    jmp engine_at_c96b
engine_at_c969:
    xor eax, eax
engine_at_c96b:
    mov ebx, dword ptr [esp + 0x90]
    cmp eax, ebx
    jle engine_at_c986
    mov ecx, dword ptr [esp + 0x4c]
    test ecx, ecx
    jle engine_at_c982
    mov eax, ecx
    jmp engine_at_c988
engine_at_c982:
    xor eax, eax
    jmp engine_at_c988
engine_at_c986:
    mov eax, ebx
engine_at_c988:
    mov esi, dword ptr [_ydim]
    mov dword ptr [esp + 0x68], eax
    cmp edx, esi
    jge engine_at_c99a
    mov eax, edx
    jmp engine_at_c99c
engine_at_c99a:
    mov eax, esi
engine_at_c99c:
    mov ebx, dword ptr [esp + 0x98]
    inc ebx
    cmp eax, ebx
    jge engine_at_c9ba
    mov edi, dword ptr [_ydim]
    cmp edx, edi
    jge engine_at_c9b6
    mov eax, edx
    jmp engine_at_c9bc
engine_at_c9b6:
    mov eax, edi
    jmp engine_at_c9bc
engine_at_c9ba:
    mov eax, ebx
engine_at_c9bc:
    mov dword ptr [esp + 0x64], eax
    test eax, eax
    {disp32} jl engine_at_cc0b
    mov edx, dword ptr [esp + 0x68]
    cmp edx, dword ptr [_ydim]
    {disp32} jge engine_at_cc0b
    cmp eax, edx
    {disp32} jle engine_at_cc0b
    {noimm8s} mov edx, 3
    mov ebx, dword ptr [esp + 0x5c]
    {noimm8s} mov edi, 0x1000000
    jmp engine_at_c9f9
engine_at_c9f0:
    dec edx
    mov dword ptr [esp + edx*4 + 4], ebx
    mov dword ptr [esp + edx*4 + 0x14], edi
engine_at_c9f9:
    test edx, edx
    jge engine_at_c9f0
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_ca0e
    {noimm8s} mov dword ptr [esp + 0x50], 0xa0000
engine_at_ca0e:
    xor esi, esi
    mov dword ptr [esp + 0x40], esi
    {disp32} jmp engine_at_cb98
engine_at_ca19:
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_cc14
    xor ebx, ebx
    mov dword ptr [esp + 0x58], ebx
    {disp32} jmp engine_at_cb6f
engine_at_ca31:
    mov eax, dword ptr [esp + 0x54]
    add eax, edx
    mov dword ptr [esp + 0x74], eax
    mov ecx, eax
    {noimm8s} mov eax, 0x100
    and ecx, 3
    shl eax, cl
    {noimm8s} mov edx, 0x3c4
    add eax, 2
    out dx, ax
    mov eax, dword ptr [esp + 0x68]
    mov edi, dword ptr [esp + 0x48]
    mov ecx, dword ptr [eax*4 + _ylookup]
    mov eax, dword ptr [esp + 0x74]
    mov edx, dword ptr [esp + 0x6c]
    sub eax, edi
    imul eax, edx
    mov esi, dword ptr [esp + 0x50]
    mov ebx, dword ptr [esp + 0x4c]
    mov edx, dword ptr [esp + 0x44]
    mov ebp, dword ptr [esp + 0x74]
    add edx, eax
    mov eax, dword ptr [esp + 0x68]
    sar ebp, 2
    sub eax, ebx
    add ebp, ecx
    add edx, eax
    add ebp, esi
    mov dword ptr [esp + 0x70], edx
engine_at_ca92:
    mov eax, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x74]
    sub eax, 0xc
    cmp eax, ecx
    jle engine_at_cb19
    mov eax, dword ptr [esp + 0x70]
    mov edx, dword ptr [esp + 0x70]
    mov ecx, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0x68]
    mov edi, ebp
    xor esi, esi
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [esp + 0x30], esi
    mov dword ptr [esp + 0x34], esi
    mov dword ptr [esp + 0x38], esi
    mov dword ptr [esp + 0x3c], esi
    mov eax, dword ptr [esp + 0x6c]
    sub ecx, ebx
    shl eax, 2
    mov esi, esp
    add edx, eax
    lea ebx, [esp + 0x10]
    mov dword ptr [esp + 0x24], edx
    add edx, eax
    shl ecx, 8
    mov dword ptr [esp + 0x28], edx
    add edx, eax
    {noimm8s} sub ecx, 0xe8
    mov dword ptr [esp + 0x2c], edx
    add edx, eax
    lea eax, [esp + 0x30]
    mov dword ptr [esp + 0x70], edx
    lea edx, [esp + 0x20]
    call mvlineasm4_
    mov ecx, dword ptr [esp + 0x74]
    add ecx, 0x10
    add ebp, 4
    mov dword ptr [esp + 0x74], ecx
    {disp32} jmp engine_at_ca92
engine_at_cb19:
    mov eax, dword ptr [esp + 0x74]
    cmp eax, dword ptr [esp + 0x60]
    jge engine_at_cb6b
    mov eax, dword ptr [esp + 0x64]
    mov edx, dword ptr [esp + 0x68]
    mov esi, dword ptr [esp + 0x70]
    sub eax, edx
    mov ebx, dword ptr [esp + 0x5c]
    shl eax, 8
    mov edi, ebp
    lea ecx, [eax - 0xe8]
    xor edx, edx
    {noimm8s} mov eax, 0x1000000
    inc ebp
    call mvlineasm1_
    mov eax, dword ptr [esp + 0x6c]
    mov ebx, dword ptr [esp + 0x70]
    mov ecx, dword ptr [esp + 0x74]
    shl eax, 2
    add ecx, 4
    add ebx, eax
    mov dword ptr [esp + 0x74], ecx
    mov dword ptr [esp + 0x70], ebx
    jmp engine_at_cb19
engine_at_cb6b:
    inc dword ptr [esp + 0x58]
engine_at_cb6f:
    mov edx, dword ptr [esp + 0x58]
    cmp edx, 4
    {disp32} jl engine_at_ca31
engine_at_cb7c:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_cb94
    mov edi, dword ptr [esp + 0x50]
    mov eax, dword ptr [_chainsiz]
    add edi, eax
    mov dword ptr [esp + 0x50], edi
engine_at_cb94:
    inc dword ptr [esp + 0x40]
engine_at_cb98:
    mov eax, dword ptr [esp + 0x40]
    cmp eax, dword ptr [_numpages]
    {disp32} jl engine_at_ca19
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jne engine_at_cbca
    mov eax, dword ptr [_page]
    mov edx, dword ptr [_page]
    shl eax, 4
    add eax, edx
    {noimm8s} mov edx, 0x3cd
    out dx, al
engine_at_cbca:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_cbe8
    mov eax, dword ptr [_page]
    shl eax, 0xc
    {noimm8s} mov edx, 0x3ce
    add eax, 9
    out dx, ax
engine_at_cbe8:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_cc06
    mov eax, dword ptr [_page]
    shl eax, 8
    {noimm8s} mov edx, 0x3d4
    add eax, 0x35
    out dx, ax
engine_at_cc06:
    call faketimerhandler_
engine_at_cc0b:
    add esp, 0x7c
engine_at_cc0e:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x14
engine_at_cc14:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jne engine_at_cc33
    mov eax, dword ptr [esp + 0x40]
    mov ecx, dword ptr [esp + 0x40]
    shl eax, 4
    {noimm8s} mov edx, 0x3cd
    add eax, ecx
    out dx, al
engine_at_cc33:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_cc50
    mov eax, dword ptr [esp + 0x40]
    shl eax, 0xc
    {noimm8s} mov edx, 0x3ce
    add eax, 9
    out dx, ax
engine_at_cc50:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_cc6d
    mov eax, dword ptr [esp + 0x40]
    shl eax, 8
    {noimm8s} mov edx, 0x3d4
    add eax, 0x35
    out dx, ax
engine_at_cc6d:
    mov eax, dword ptr [esp + 0x54]
    mov esi, dword ptr [esp + 0x48]
    mov edi, dword ptr [esp + 0x6c]
    mov dword ptr [esp + 0x74], eax
    sub eax, esi
    imul eax, edi
    mov edx, dword ptr [esp + 0x44]
    mov ebp, dword ptr [esp + 0x4c]
    add edx, eax
    mov eax, dword ptr [esp + 0x68]
    sub eax, ebp
    add edx, eax
    mov eax, dword ptr [esp + 0x68]
    mov dword ptr [esp + 0x70], edx
    mov ebp, dword ptr [eax*4 + _ylookup]
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [_frameplace]
    add ebp, eax
    add ebp, edx
engine_at_ccb1:
    mov eax, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x74]
    sub eax, 3
    cmp eax, ecx
    jle engine_at_cd2e
    mov eax, dword ptr [esp + 0x70]
    mov esi, dword ptr [esp + 0x6c]
    mov edx, dword ptr [esp + 0x68]
    lea ebx, [esp + 0x10]
    mov edi, ebp
    xor ecx, ecx
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [esp + 0x30], ecx
    mov dword ptr [esp + 0x34], ecx
    mov dword ptr [esp + 0x38], ecx
    mov dword ptr [esp + 0x3c], ecx
    add eax, esi
    mov ecx, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x24], eax
    sub ecx, edx
    lea edx, [esp + 0x20]
    add eax, esi
    shl ecx, 8
    mov dword ptr [esp + 0x28], eax
    add eax, esi
    {noimm8s} sub ecx, 0xe8
    mov dword ptr [esp + 0x2c], eax
    add eax, esi
    mov esi, esp
    mov dword ptr [esp + 0x70], eax
    lea eax, [esp + 0x30]
    call mvlineasm4_
    mov ebx, dword ptr [esp + 0x74]
    add ebx, 4
    add ebp, 4
    mov dword ptr [esp + 0x74], ebx
    jmp engine_at_ccb1
engine_at_cd2e:
    mov eax, dword ptr [esp + 0x74]
    cmp eax, dword ptr [esp + 0x60]
    {disp32} jge engine_at_cb7c
    mov eax, dword ptr [esp + 0x64]
    mov esi, dword ptr [esp + 0x68]
    mov ebx, dword ptr [esp + 0x5c]
    sub eax, esi
    mov edi, ebp
    shl eax, 8
    xor edx, edx
    lea ecx, [eax - 0xe8]
    mov esi, dword ptr [esp + 0x70]
    {noimm8s} mov eax, 0x1000000
    call mvlineasm1_
    mov eax, dword ptr [esp + 0x6c]
    mov edi, dword ptr [esp + 0x70]
    add edi, eax
    mov eax, dword ptr [esp + 0x74]
    inc ebp
    inc eax
    mov dword ptr [esp + 0x70], edi
    mov dword ptr [esp + 0x74], eax
    jmp engine_at_cd2e
setsprite_:
    push esi
    push edi
    sub esp, 4
    mov edi, eax
    mov esi, edx
    mov edx, ebx
    mov eax, ecx
    movsx edi, di
    imul ecx, edi, 0x2b
    mov dword ptr [ecx + _sprite + 4], ebx
    mov dword ptr [ecx + _sprite + 8], eax
    mov ax, word ptr [ecx + _sprite + 33]
    mov ebx, esp
    mov dword ptr [esp], eax
    mov eax, esi
    mov dword ptr [ecx + _sprite], esi
    call updatesector_
    mov edx, dword ptr [esp]
    test dx, dx
    jge engine_at_cdc6
    {noimm8s} mov eax, 0xffffffff
    jmp engine_at_cddb
engine_at_cdc6:
    cmp dx, word ptr [ecx + _sprite + 33]
    je engine_at_cdd9
    movsx edx, dx
    mov eax, edi
    call changespritesect_
engine_at_cdd9:
    xor eax, eax
engine_at_cddb:
    add esp, 4
    pop edi
    pop esi
    ret
animateoffs_:
    push ebx
    push ecx
    mov ebx, eax
    movsx ebx, bx
    shl ebx, 2
    mov ecx, dword ptr [ebx + _picanm]
    sar ecx, 0x18
    mov edx, dword ptr [_totalclocklock]
    and ecx, 0xf
    sar edx, cl
    mov ecx, dword ptr [ebx + _picanm]
    and ecx, 0x3f
    xor eax, eax
    test ecx, ecx
    jle engine_at_ce69
    mov ebx, dword ptr [ebx + _picanm]
    {noimm8s} and ebx, 0xc0
    {noimm8s} cmp ebx, 0x80
    jb engine_at_ce36
    inc ecx
    {noimm8s} cmp ebx, 0x80
    jbe engine_at_ce52
    {noimm8s} cmp ebx, 0xc0
    je engine_at_ce5e
    pop ecx
    pop ebx
    ret
engine_at_ce36:
    cmp ebx, 0x40
    jne engine_at_ce69
    mov eax, edx
    lea ebx, [ecx + ecx]
    sar edx, 0x1f
    idiv ebx
    mov eax, edx
    cmp edx, ecx
    jl engine_at_ce69
    mov eax, ebx
    sub eax, edx
    pop ecx
    pop ebx
    ret
engine_at_ce52:
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov eax, edx
    pop ecx
    pop ebx
    ret
engine_at_ce5e:
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov eax, edx
    neg eax
engine_at_ce69:
    pop ecx
    pop ebx
    ret
initspritelists_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov ebx, 0xffffffff
    xor eax, eax
    jmp engine_at_ce83
engine_at_ce7a:
    inc eax
    mov word ptr [eax*2 + _headspritestat + 2048], bx
engine_at_ce83:
    {noimm8s} cmp eax, 0x400
    jl engine_at_ce7a
    {noimm8s} mov edi, 0x400
    xor edx, edx
    xor eax, eax
    mov word ptr [_headspritesect + 2048], dx
    jmp engine_at_cebd
engine_at_ce9c:
    mov ebx, eax
    dec ebx
    mov word ptr [eax*2 + _prevspritesect], bx
    mov ebx, eax
    imul edx, eax, 0x2b
    inc ebx
    mov word ptr [eax*2 + _nextspritesect], bx
    inc eax
    mov word ptr [edx + _sprite + 33], di
engine_at_cebd:
    {noimm8s} cmp eax, 0x1000
    jl engine_at_ce9c
    {noimm8s} mov ecx, 0xffffffff
    {noimm8s} mov ebx, 0xffffffff
    xor eax, eax
    mov word ptr [_prevspritesect], cx
    mov word ptr [_nextspritesect + 8190], cx
    jmp engine_at_cee9
engine_at_cee0:
    inc eax
    mov word ptr [eax*2 + _radarang + 640], bx
engine_at_cee9:
    {noimm8s} cmp eax, 0x400
    jl engine_at_cee0
    xor eax, eax
    {noimm8s} mov ecx, 0x400
    mov word ptr [_headspritestat + 2048], ax
    xor eax, eax
    jmp engine_at_cf22
engine_at_cf01:
    mov ebx, eax
    dec ebx
    mov word ptr [eax*2 + _prevspritestat], bx
    mov ebx, eax
    imul edx, eax, 0x2b
    inc ebx
    mov word ptr [eax*2 + _nextspritestat], bx
    inc eax
    mov word ptr [edx + _sprite + 35], cx
engine_at_cf22:
    {noimm8s} cmp eax, 0x1000
    jl engine_at_cf01
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [_prevspritestat], si
    mov word ptr [_nextspritestat + 8190], si
    {disp32} jmp engine_at_630a
insertsprite_:
    push ebx
    mov ebx, eax
    movsx eax, dx
    call insertspritestat_
    movsx eax, bx
    call insertspritesect_
    pop ebx
    ret
insertspritesect_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, eax
    cwde
    {noimm8s} cmp eax, 0x400
    jge engine_at_cf71
    movsx eax, word ptr [_headspritesect + 2048]
    cmp eax, -1
    jne engine_at_cf7b
engine_at_cf71:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_630a
engine_at_cf7b:
    mov bx, word ptr [_headspritesect + 2048]
    movsx eax, bx
    mov ax, word ptr [eax*2 + _nextspritesect]
    mov word ptr [_headspritesect + 2048], ax
    test ax, ax
    jl engine_at_cfa3
    cwde
    {noimm8s} mov word ptr [eax*2 + _prevspritesect], 0xffff
engine_at_cfa3:
    movsx eax, dx
    {noimm8s} mov edi, 0xffffffff
    add eax, eax
    movsx ecx, bx
    mov si, word ptr [eax + _headspritesect]
    mov word ptr [ecx*2 + _prevspritesect], di
    mov word ptr [ecx*2 + _nextspritesect], si
    test si, si
    jl engine_at_cfd7
    movsx eax, si
    mov word ptr [eax*2 + _prevspritesect], bx
engine_at_cfd7:
    movsx eax, dx
    mov word ptr [eax*2 + _headspritesect], bx
    movsx eax, bx
    imul ecx, eax, 0x2b
    mov word ptr [ecx + _sprite + 33], dx
    {disp32} jmp engine_at_630a
insertspritestat_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, eax
    cwde
    {noimm8s} cmp eax, 0x400
    jge engine_at_d00f
    movsx eax, word ptr [_headspritestat + 2048]
    cmp eax, -1
    jne engine_at_d019
engine_at_d00f:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_630a
engine_at_d019:
    mov bx, word ptr [_headspritestat + 2048]
    movsx eax, bx
    mov ax, word ptr [eax*2 + _nextspritestat]
    mov word ptr [_headspritestat + 2048], ax
    test ax, ax
    jl engine_at_d041
    cwde
    {noimm8s} mov word ptr [eax*2 + _prevspritestat], 0xffff
engine_at_d041:
    movsx eax, dx
    {noimm8s} mov edi, 0xffffffff
    add eax, eax
    movsx ecx, bx
    mov si, word ptr [eax + _headspritestat]
    mov word ptr [ecx*2 + _prevspritestat], di
    mov word ptr [ecx*2 + _nextspritestat], si
    test si, si
    jl engine_at_d075
    movsx eax, si
    mov word ptr [eax*2 + _prevspritestat], bx
engine_at_d075:
    movsx eax, dx
    mov word ptr [eax*2 + _headspritestat], bx
    movsx eax, bx
    imul ecx, eax, 0x2b
    mov word ptr [ecx + _sprite + 35], dx
    {disp32} jmp engine_at_630a
deletesprite_:
    push edx
    movsx edx, ax
    mov eax, edx
    call deletespritestat_
    mov eax, edx
    call deletespritesect_
    pop edx
    ret
deletespritesect_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    movsx ebx, ax
    imul edx, ebx, 0x2b
    movsx edx, word ptr [edx + _sprite + 33]
    {noimm8s} cmp edx, 0x400
    jne engine_at_d0ca
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_630a
engine_at_d0ca:
    add edx, edx
    cmp ax, word ptr [edx + _headspritesect]
    jne engine_at_d0e4
    mov bx, word ptr [ebx*2 + _nextspritesect]
    mov word ptr [edx + _headspritesect], bx
engine_at_d0e4:
    movsx edx, ax
    add edx, edx
    mov si, word ptr [edx + _prevspritesect]
    test si, si
    jl engine_at_d107
    movsx ebx, si
    mov dx, word ptr [edx + _nextspritesect]
    mov word ptr [ebx*2 + _nextspritesect], dx
engine_at_d107:
    movsx edx, ax
    add edx, edx
    mov di, word ptr [edx + _nextspritesect]
    test di, di
    jl engine_at_d12a
    movsx ebx, di
    mov dx, word ptr [edx + _prevspritesect]
    mov word ptr [ebx*2 + _prevspritesect], dx
engine_at_d12a:
    mov dx, word ptr [_headspritesect + 2048]
    test dx, dx
    jl engine_at_d141
    movsx edx, dx
    mov word ptr [edx*2 + _prevspritesect], ax
engine_at_d141:
    movsx ebx, ax
    {noimm8s} mov word ptr [ebx*2 + _prevspritesect], 0xffff
    mov cx, word ptr [_headspritesect + 2048]
    mov word ptr [ebx*2 + _nextspritesect], cx
    imul ebx, ebx, 0x2b
    {noimm8s} mov esi, 0x400
    mov word ptr [_headspritesect + 2048], ax
    xor eax, eax
    mov word ptr [ebx + _sprite + 33], si
    {disp32} jmp engine_at_630a
deletespritestat_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    movsx ebx, ax
    imul edx, ebx, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    {noimm8s} cmp edx, 0x400
    jne engine_at_d19d
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_630a
engine_at_d19d:
    add edx, edx
    cmp ax, word ptr [edx + _headspritestat]
    jne engine_at_d1b7
    mov bx, word ptr [ebx*2 + _nextspritestat]
    mov word ptr [edx + _headspritestat], bx
engine_at_d1b7:
    movsx edx, ax
    add edx, edx
    mov si, word ptr [edx + _prevspritestat]
    test si, si
    jl engine_at_d1da
    movsx ebx, si
    mov dx, word ptr [edx + _nextspritestat]
    mov word ptr [ebx*2 + _nextspritestat], dx
engine_at_d1da:
    movsx edx, ax
    add edx, edx
    mov di, word ptr [edx + _nextspritestat]
    test di, di
    jl engine_at_d1fd
    movsx ebx, di
    mov dx, word ptr [edx + _prevspritestat]
    mov word ptr [ebx*2 + _prevspritestat], dx
engine_at_d1fd:
    mov dx, word ptr [_headspritestat + 2048]
    test dx, dx
    jl engine_at_d214
    movsx edx, dx
    mov word ptr [edx*2 + _prevspritestat], ax
engine_at_d214:
    movsx ebx, ax
    {noimm8s} mov word ptr [ebx*2 + _prevspritestat], 0xffff
    mov cx, word ptr [_headspritestat + 2048]
    mov word ptr [ebx*2 + _nextspritestat], cx
    imul ebx, ebx, 0x2b
    {noimm8s} mov esi, 0x400
    mov word ptr [_headspritestat + 2048], ax
    xor eax, eax
    mov word ptr [ebx + _sprite + 35], si
    {disp32} jmp engine_at_630a
changespritesect_:
    push ebx
    push ecx
    push esi
    test dx, dx
    jl engine_at_d25f
    movsx ecx, dx
    {noimm8s} cmp ecx, 0x400
    jle engine_at_d268
engine_at_d25f:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop ecx
    pop ebx
    ret
engine_at_d268:
    movsx ebx, ax
    imul eax, ebx, 0x2b
    mov si, word ptr [eax + _sprite + 33]
    cmp dx, si
    je engine_at_d296
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    je engine_at_d25f
    mov eax, ebx
    call deletespritesect_
    test eax, eax
    jl engine_at_d25f
    mov eax, ecx
    call insertspritesect_
engine_at_d296:
    xor eax, eax
    pop esi
    pop ecx
    pop ebx
    ret
changespritestat_:
    push ebx
    push ecx
    push esi
    test dx, dx
    jl engine_at_d2af
    movsx ecx, dx
    {noimm8s} cmp ecx, 0x400
    jle engine_at_d2b8
engine_at_d2af:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop ecx
    pop ebx
    ret
engine_at_d2b8:
    movsx ebx, ax
    imul eax, ebx, 0x2b
    mov si, word ptr [eax + _sprite + 35]
    cmp dx, si
    je engine_at_d2e6
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    je engine_at_d2af
    mov eax, ebx
    call deletespritestat_
    test eax, eax
    jl engine_at_d2af
    mov eax, ecx
    call insertspritestat_
engine_at_d2e6:
    xor eax, eax
    pop esi
    pop ecx
    pop ebx
    ret
nextsectorneighborz_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, edx
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp], ecx
    movsx edx, cx
    xor ebx, ebx
    cmp edx, 1
    setne dl
    mov bl, dl
    movsx edx, ax
    mov ebp, edx
    shl ebp, 3
    add ebp, edx
    shl ebp, 2
    add ebp, edx
    xor eax, eax
    {noimm8s} mov ecx, 0xffffffff
    mov ax, word ptr [ebp + _sector]
    {noimm8s} add ebx, 0x7fffffff
    shl eax, 5
    movzx ebp, word ptr [ebp + _sector + 2]
    {noimm8s} add eax, OFFSET FLAT:_wall
    {disp32} jmp engine_at_d3b0
engine_at_d33f:
    cmp word ptr [eax + 0xa], 0
    {disp32} jl engine_at_d3ac
    movsx edx, word ptr [esp + 4]
    cmp edx, 1
    jne engine_at_d383
    movsx edi, word ptr [eax + 0xa]
    mov edx, edi
    shl edx, 3
    add edx, edi
    mov edx, dword ptr [edi + edx*4 + _sector + 16]
    movsx edi, word ptr [esp]
    cmp edi, 1
    jne engine_at_d379
engine_at_d36f:
    cmp edx, esi
    jle engine_at_d3ac
    cmp edx, ebx
    jge engine_at_d3ac
    jmp engine_at_d3a6
engine_at_d379:
    cmp edx, esi
    jge engine_at_d3ac
    cmp edx, ebx
    jle engine_at_d3ac
    jmp engine_at_d3a6
engine_at_d383:
    movsx edi, word ptr [eax + 0xa]
    mov edx, edi
    shl edx, 3
    add edx, edi
    mov edx, dword ptr [edi + edx*4 + _sector + 12]
    movsx edi, word ptr [esp]
    cmp edi, 1
    je engine_at_d36f
    cmp edx, esi
    jge engine_at_d3ac
    cmp edx, ebx
    jle engine_at_d3ac
engine_at_d3a6:
    mov ebx, edx
    mov cx, word ptr [eax + 0xa]
engine_at_d3ac:
    add eax, 0x20
    dec ebp
engine_at_d3b0:
    test ebp, ebp
    jg engine_at_d33f
    movsx eax, cx
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
cansee_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    push edx
    push ebx
    cmp eax, dword ptr [esp + 0x30]
    jne engine_at_d3e8
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [esp + 0x34]
    jne engine_at_d3e8
    cmp cx, word ptr [esp + 0x3c]
    jne engine_at_d3e8
engine_at_d3de:
    {noimm8s} mov eax, 1
    {disp32} jmp engine_at_d529
engine_at_d3e8:
    mov word ptr [_clipsectorlist], cx
    xor ecx, ecx
    {noimm8s} mov ebp, 1
    mov dword ptr [esp + 0x18], ecx
    {disp32} jmp engine_at_d51b
engine_at_d3ff:
    movsx edx, word ptr [esi*2 + _clipsectorlist]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov edi, OFFSET FLAT:_sector
    add eax, edx
    add edi, eax
    xor eax, eax
    mov ax, word ptr [edi + 2]
    mov dword ptr [esp + 0x1c], eax
    xor eax, eax
    mov ax, word ptr [edi]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    shl eax, 5
    add esi, eax
    {disp32} jmp engine_at_d4f6
engine_at_d438:
    lea edx, [esp + 0xc]
    movsx eax, word ptr [esi + 8]
    push edx
    lea edx, [esp + 0x14]
    shl eax, 5
    push edx
    lea edx, [esp + 0x1c]
    {noimm8s} add eax, OFFSET FLAT:_wall
    push edx
    mov ebx, dword ptr [eax + 4]
    push ebx
    mov ecx, dword ptr [eax]
    push ecx
    mov eax, dword ptr [esi + 4]
    push eax
    mov edx, dword ptr [esi]
    push edx
    mov ebx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [esp + 0x50]
    push ebx
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x24]
    push ecx
    mov ebx, dword ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 0x54]
    call lintersect_
    test eax, eax
    je engine_at_d4ea
    movsx ebx, word ptr [esi + 0xa]
    test ebx, ebx
    {disp32} jl engine_at_d527
    mov eax, dword ptr [esp + 0xc]
    cmp eax, dword ptr [edi + 0xc]
    {disp32} jle engine_at_d527
    cmp eax, dword ptr [edi + 0x10]
    {disp32} jge engine_at_d527
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add eax, ebx
    add edx, eax
    mov eax, dword ptr [esp + 0xc]
    cmp eax, dword ptr [edx + 0xc]
    jle engine_at_d527
    cmp eax, dword ptr [edx + 0x10]
    jge engine_at_d527
    lea eax, [ebp - 1]
    jmp engine_at_d4d9
engine_at_d4cc:
    movsx edx, word ptr [eax*2 + _clipsectorlist]
    cmp edx, ebx
    je engine_at_d4dd
    dec eax
engine_at_d4d9:
    test eax, eax
    jge engine_at_d4cc
engine_at_d4dd:
    test eax, eax
    jge engine_at_d4ea
    inc ebp
    mov word ptr [ebp*2 + _hitwalls + 6], bx
engine_at_d4ea:
    mov eax, dword ptr [esp + 0x1c]
    dec eax
    add esi, 0x20
    mov dword ptr [esp + 0x1c], eax
engine_at_d4f6:
    cmp dword ptr [esp + 0x1c], 0
    {disp32} jg engine_at_d438
    mov eax, dword ptr [esp + 0x18]
    mov ebx, dword ptr [esp + 0x3c]
    cmp bx, word ptr [eax*2 + _clipsectorlist]
    {disp32} je engine_at_d3de
    inc dword ptr [esp + 0x18]
engine_at_d51b:
    mov esi, dword ptr [esp + 0x18]
    cmp ebp, esi
    {disp32} jg engine_at_d3ff
engine_at_d527:
    xor eax, eax
engine_at_d529:
    add esp, 0x20
    {disp32} jmp engine_at_8458
hitscan_:
    push esi
    push edi
    push ebp
    sub esp, 0x70
    push eax
    mov ebp, edx
    mov dword ptr [esp + 0x4c], ebx
    mov eax, dword ptr [esp + 0x90]
    {noimm8s} mov word ptr [eax], 0xffff
    test cx, cx
    jge engine_at_d559
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp engine_at_e154
engine_at_d559:
    mov eax, dword ptr [esp + 0x9c]
    xor edx, edx
    {noimm8s} mov dword ptr [eax], 0x1fffffff
    mov eax, dword ptr [esp + 0xa0]
    {noimm8s} mov ebx, 1
    mov dword ptr [esp + 0x68], edx
    {noimm8s} mov dword ptr [eax], 0x1fffffff
    mov dword ptr [esp + 0x70], ebx
    mov word ptr [_clipsectorlist], cx
engine_at_d589:
    movsx eax, word ptr [esp + 0x68]
    mov ax, word ptr [eax*2 + _clipsectorlist]
    movsx edx, ax
    mov dword ptr [esp + 0x64], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov dword ptr [esp + 0x30], edx
    mov ax, word ptr [edx]
    mov dx, word ptr [edx + 2]
    add edx, eax
    mov dword ptr [esp + 0x6c], edx
    cwde
    {noimm8s} mov edx, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x54], eax
    shl eax, 5
    add edx, eax
    {disp32} jmp engine_at_d915
engine_at_d5d5:
    mov eax, dword ptr [esp + 0x48]
    movsx eax, word ptr [eax + 8]
    {noimm8s} mov edi, OFFSET FLAT:_wall
    shl eax, 5
    add edi, eax
    mov eax, dword ptr [esp + 0x48]
    mov eax, dword ptr [eax]
    mov dword ptr [esp + 0x5c], eax
    mov eax, dword ptr [esp + 0x48]
    mov ebx, dword ptr [esp]
    mov edx, dword ptr [esp + 0x5c]
    mov eax, dword ptr [eax + 4]
    sub edx, ebx
    mov dword ptr [esp + 0x60], eax
    mov eax, dword ptr [edi]
    mov edi, dword ptr [edi + 4]
    mov dword ptr [esp + 0x58], eax
    mov eax, edi
    mov ebx, edx
    sub eax, ebp
    imul ebx, eax
    mov ecx, dword ptr [esp]
    mov edx, dword ptr [esp + 0x58]
    mov eax, dword ptr [esp + 0x60]
    sub edx, ecx
    sub eax, ebp
    imul eax, edx
    cmp ebx, eax
    {disp32} jl engine_at_d905
    lea eax, [esp + 0x20]
    push eax
    lea eax, [esp + 0x28]
    push eax
    lea eax, [esp + 0x30]
    push eax
    push edi
    mov esi, dword ptr [esp + 0x68]
    push esi
    mov edi, dword ptr [esp + 0x74]
    push edi
    mov eax, dword ptr [esp + 0x74]
    push eax
    mov edx, dword ptr [esp + 0xa8]
    mov ebx, dword ptr [esp + 0xa4]
    push edx
    mov ecx, dword ptr [esp + 0xa4]
    mov eax, dword ptr [esp + 0x20]
    push ebx
    mov edx, ebp
    mov ebx, dword ptr [esp + 0x70]
    call rintersect_
    test eax, eax
    {disp32} je engine_at_d905
    cmp dword ptr [esp + 0x8c], 0
    {disp32} je engine_at_d7a4
    mov edx, dword ptr [esp + 0x30]
    mov eax, dword ptr [esp + 0x20]
    cmp eax, dword ptr [edx + 0xc]
    jle engine_at_d6a2
    cmp eax, dword ptr [edx + 0x10]
    {disp32} jl engine_at_d7a4
engine_at_d6a2:
    mov eax, dword ptr [esp + 0x28]
    sub eax, dword ptr [esp]
    test eax, eax
    jns engine_at_d6af
    neg eax
engine_at_d6af:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_d6bd
    neg eax
engine_at_d6bd:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [eax]
    sub eax, ecx
    test eax, eax
    jns engine_at_d6d4
    neg eax
engine_at_d6d4:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_d6e7
    neg eax
engine_at_d6e7:
    add eax, edx
    cmp ebx, eax
    {disp32} jge engine_at_d7a4
    cmp dword ptr [esp + 0x8c], 0
    jle engine_at_d704
    mov edi, dword ptr [esp + 0x30]
    mov edi, dword ptr [edi + 0x10]
    jmp engine_at_d70b
engine_at_d704:
    mov edi, dword ptr [esp + 0x30]
    mov edi, dword ptr [edi + 0xc]
engine_at_d70b:
    mov eax, dword ptr [esp + 0x4c]
    mov esi, edi
    mov ecx, dword ptr [esp + 0x8c]
    sub esi, eax
    mov ebx, dword ptr [esp + 0x84]
    mov eax, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x88]
    add edx, eax
    mov eax, esi
    mov dword ptr [esp + 0x5c], edx
    imul ebx
    idiv ecx
    movsx ebx, word ptr [esp + 0x64]
    lea edx, [eax + ebp]
    mov eax, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x60], edx
    call inside_
    test eax, eax
    je engine_at_d7a4
    mov edx, dword ptr [esp + 0x90]
    mov eax, dword ptr [esp + 0x64]
    mov word ptr [edx], ax
    mov eax, dword ptr [esp + 0x94]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x98]
    mov edx, dword ptr [esp + 0x9c]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x5c]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0xa0]
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0xa4]
    mov dword ptr [eax], edi
    {disp32} jmp engine_at_d905
engine_at_d7a4:
    mov ebx, dword ptr [esp + 0x48]
    mov bx, word ptr [ebx + 0xa]
    test bx, bx
    jl engine_at_d7c6
    mov eax, dword ptr [esp + 0x48]
    mov ax, word ptr [eax + 0x14]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    {disp32} je engine_at_d869
engine_at_d7c6:
    mov eax, dword ptr [esp + 0x28]
    sub eax, dword ptr [esp]
    test eax, eax
    jns engine_at_d7d3
    neg eax
engine_at_d7d3:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_d7e1
    neg eax
engine_at_d7e1:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [eax]
    sub eax, ecx
    test eax, eax
    jns engine_at_d7f8
    neg eax
engine_at_d7f8:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_d80b
    neg eax
engine_at_d80b:
    add eax, edx
    cmp ebx, eax
    {disp32} jge engine_at_d905
engine_at_d815:
    mov edx, dword ptr [esp + 0x90]
    mov eax, dword ptr [esp + 0x64]
    mov word ptr [edx], ax
    mov edx, dword ptr [esp + 0x94]
    mov eax, dword ptr [esp + 0x54]
    mov word ptr [edx], ax
    mov eax, dword ptr [esp + 0x98]
    {noimm8s} mov word ptr [eax], 0xffff
    mov edx, dword ptr [esp + 0x9c]
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0xa0]
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0xa4]
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [edx], eax
    {disp32} jmp engine_at_d905
engine_at_d869:
    movsx edx, bx
    mov ecx, edx
    shl ecx, 3
    add ecx, edx
    shl ecx, 2
    add ecx, edx
    mov eax, dword ptr [esp + 0x20]
    cmp eax, dword ptr [ecx + _sector + 12]
    jle engine_at_d88c
    cmp eax, dword ptr [ecx + _sector + 16]
    jl engine_at_d8da
engine_at_d88c:
    mov eax, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp]
    sub eax, edi
    test eax, eax
    jns engine_at_d89b
    neg eax
engine_at_d89b:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_d8a9
    neg eax
engine_at_d8a9:
    lea ecx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov eax, dword ptr [eax]
    sub eax, edi
    test eax, eax
    jns engine_at_d8bd
    neg eax
engine_at_d8bd:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_d8d0
    neg eax
engine_at_d8d0:
    add eax, edx
    cmp ecx, eax
    {disp32} jl engine_at_d815
engine_at_d8da:
    movsx eax, word ptr [esp + 0x70]
    jmp engine_at_d8eb
engine_at_d8e1:
    cmp bx, word ptr [eax*2 + _clipsectorlist]
    je engine_at_d8f0
engine_at_d8eb:
    dec eax
    test eax, eax
    jge engine_at_d8e1
engine_at_d8f0:
    test eax, eax
    jge engine_at_d905
    movsx eax, word ptr [esp + 0x70]
    mov word ptr [eax*2 + _clipsectorlist], bx
    inc dword ptr [esp + 0x70]
engine_at_d905:
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [esp + 0x48]
    inc eax
    add edx, 0x20
    mov dword ptr [esp + 0x54], eax
engine_at_d915:
    mov dword ptr [esp + 0x48], edx
    movsx eax, word ptr [esp + 0x6c]
    cmp eax, dword ptr [esp + 0x54]
    {disp32} jg engine_at_d5d5
    movsx eax, word ptr [esp + 0x64]
    movsx eax, word ptr [eax*2 + _headspritesect]
    {disp32} jmp engine_at_e12c
engine_at_d93a:
    imul esi, esi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    movsx eax, word ptr [esi + 0xc]
    mov dword ptr [esp + 0x50], eax
    test byte ptr [esp + 0x51], 1
    {disp32} je engine_at_e120
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0x5c], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0x60], eax
    mov eax, dword ptr [esp + 0x50]
    and eax, 0x30
    mov edi, dword ptr [esi + 8]
    cmp eax, 0x10
    jb engine_at_d986
    {disp32} jbe engine_at_db51
    cmp eax, 0x20
    {disp32} je engine_at_dd61
    {disp32} jmp engine_at_e120
engine_at_d986:
    test eax, eax
    {disp32} jne engine_at_e120
    mov edx, dword ptr [esp + 0x5c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [esp + 0x84]
    sub edx, ecx
    imul edx, eax
    mov eax, dword ptr [esp + 0x60]
    mov ebx, dword ptr [esp + 0x88]
    sub eax, ebp
    imul eax, ebx
    add edx, eax
    mov dword ptr [esp + 0x34], edx
    test edx, edx
    {disp32} jle engine_at_e120
    mov edx, dword ptr [esp + 0x84]
    imul edx, edx
    mov eax, ebx
    imul eax, ebx
    add edx, eax
    mov dword ptr [esp + 0x44], edx
    {disp32} je engine_at_e120
    mov ebx, dword ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x8c]
    mov ecx, edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x4c]
    add edx, eax
    mov dword ptr [esp + 0x20], edx
    movsx eax, word ptr [esi + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizy]
    xor eax, eax
    mov al, byte ptr [esi + 0x12]
    imul eax, edx
    mov dh, byte ptr [esp + 0x50]
    shl eax, 2
    test dh, 0x80
    je engine_at_da1b
    mov edx, eax
    sar edx, 1
    add edi, edx
engine_at_da1b:
    movsx ecx, word ptr [esi + 0x15]
    shl ecx, 2
    test byte ptr [ecx + _picanm + 2], 0xff
    je engine_at_da4a
    mov edx, dword ptr [ecx + _picanm]
    sar edx, 0x10
    xor ebx, ebx
    {noimm8s} and edx, 0xff
    mov bl, byte ptr [esi + 0x12]
    movsx edx, dl
    imul edx, ebx
    shl edx, 2
    sub edi, edx
engine_at_da4a:
    mov edx, dword ptr [esp + 0x20]
    cmp edi, edx
    {disp32} jl engine_at_e120
    sub edi, eax
    cmp edi, edx
    {disp32} jg engine_at_e120
    mov eax, dword ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x84]
    sub eax, ebp
    imul eax, ecx
    mov edi, dword ptr [esp + 0x5c]
    mov edx, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x88]
    sub edi, edx
    imul edi, ebx
    mov ecx, dword ptr [esp + 0x44]
    mov ebx, eax
    mov eax, dword ptr [esp + 0x84]
    sub ebx, edi
    imul ebx
    idiv ecx
    mov dword ptr [esp + 0x2c], eax
    mov eax, dword ptr [esp + 0x88]
    imul ebx
    idiv ecx
    imul eax, eax
    mov edx, dword ptr [esp + 0x2c]
    imul edx, edx
    lea ebx, [edx + eax]
    movsx eax, word ptr [esi + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizx]
    xor eax, eax
    mov al, byte ptr [esi + 0x11]
    imul eax, edx
    imul eax, eax
    sar eax, 7
    cmp ebx, eax
    {disp32} jg engine_at_e120
    mov ebx, dword ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x84]
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp]
    mov esi, dword ptr [esp]
    add edx, eax
    mov eax, dword ptr [esp + 0x88]
    mov dword ptr [esp + 0x28], edx
    imul ebx
    idiv ecx
    lea edx, [eax + ebp]
    mov eax, dword ptr [esp + 0x28]
    sub eax, esi
    mov dword ptr [esp + 0x24], edx
    test eax, eax
    jns engine_at_db0d
    neg eax
engine_at_db0d:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_db1b
    neg eax
engine_at_db1b:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov eax, dword ptr [eax]
    sub eax, esi
    test eax, eax
    jns engine_at_db2f
    neg eax
engine_at_db2f:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_db42
    neg eax
engine_at_db42:
    add eax, edx
    cmp ebx, eax
    {disp32} jg engine_at_e120
    {disp32} jmp engine_at_e0d1
engine_at_db51:
    movsx eax, word ptr [esi + 0x15]
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [eax*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    movsx edx, al
    movsx eax, byte ptr [esi + 0x13]
    add eax, edx
    mov edx, dword ptr [esp + 0x50]
    and edx, 4
    test edx, edx
    jle engine_at_db7e
    neg eax
engine_at_db7e:
    movsx ecx, word ptr [esi + 0x17]
    mov edx, ecx
    {noimm8s} and edx, 0x7ff
    movzx edi, byte ptr [esi + 0x11]
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, edi
    mov dword ptr [esp + 0x1c], edx
    lea edx, [ecx + 0x600]
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, edi
    mov edi, dword ptr [esp + 0x3c]
    movsx edi, word ptr [edi*2 + _tilesizx]
    mov ecx, edi
    sar ecx, 1
    add ecx, eax
    mov eax, dword ptr [esp + 0x1c]
    mov ebx, ecx
    mov dword ptr [esp + 0x18], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x5c]
    mov ebx, edi
    sub edx, eax
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 0x5c], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x5c]
    mov ebx, ecx
    add edx, eax
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [esp + 0x58], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x60]
    sub ebx, eax
    mov eax, dword ptr [esp + 0x18]
    mov dword ptr [esp + 0x60], ebx
    mov ebx, edi
    imul ebx
    shrd eax, edx, 0x10
    mov edi, dword ptr [esp + 0x60]
    mov bh, byte ptr [esp + 0x50]
    add edi, eax
    test bh, 0x40
    je engine_at_dc4e
    mov ebx, dword ptr [esp + 0x5c]
    mov ecx, dword ptr [esp]
    mov eax, edi
    sub ebx, ecx
    sub eax, ebp
    imul ebx, eax
    mov edx, dword ptr [esp + 0x58]
    mov eax, dword ptr [esp + 0x60]
    sub edx, ecx
    sub eax, ebp
    imul eax, edx
    cmp ebx, eax
    {disp32} jl engine_at_e120
engine_at_dc4e:
    lea eax, [esp + 0x20]
    push eax
    lea eax, [esp + 0x28]
    push eax
    lea eax, [esp + 0x30]
    push eax
    push edi
    mov edx, dword ptr [esp + 0x68]
    push edx
    mov ebx, dword ptr [esp + 0x74]
    push ebx
    mov ecx, dword ptr [esp + 0x74]
    push ecx
    mov edi, dword ptr [esp + 0xa8]
    mov eax, dword ptr [esp + 0xa4]
    push edi
    mov edx, ebp
    mov ebx, dword ptr [esp + 0x6c]
    push eax
    mov ecx, dword ptr [esp + 0xa8]
    mov eax, dword ptr [esp + 0x24]
    call rintersect_
    test eax, eax
    {disp32} je engine_at_e120
    mov eax, dword ptr [esp + 0x28]
    sub eax, dword ptr [esp]
    test eax, eax
    jns engine_at_dca8
    neg eax
engine_at_dca8:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_dcb6
    neg eax
engine_at_dcb6:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [eax]
    sub eax, ecx
    test eax, eax
    jns engine_at_dccd
    neg eax
engine_at_dccd:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_dce0
    neg eax
engine_at_dce0:
    add eax, edx
    cmp ebx, eax
    {disp32} jg engine_at_e120
    movsx eax, word ptr [esi + 0x15]
    xor ecx, ecx
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov cl, byte ptr [esi + 0x12]
    imul ecx, eax
    mov al, byte ptr [esp + 0x50]
    shl ecx, 2
    test al, 0x80
    je engine_at_dd14
    mov eax, ecx
    mov edi, dword ptr [esi + 8]
    sar eax, 1
    add eax, edi
    jmp engine_at_dd17
engine_at_dd14:
    mov eax, dword ptr [esi + 8]
engine_at_dd17:
    movsx edi, word ptr [esi + 0x15]
    shl edi, 2
    test byte ptr [edi + _picanm + 2], 0xff
    je engine_at_dd46
    mov edx, dword ptr [edi + _picanm]
    sar edx, 0x10
    {noimm8s} and edx, 0xff
    movsx ebx, dl
    xor edx, edx
    mov dl, byte ptr [esi + 0x12]
    imul edx, ebx
    shl edx, 2
    sub eax, edx
engine_at_dd46:
    mov edx, dword ptr [esp + 0x20]
    cmp eax, edx
    {disp32} jle engine_at_e120
    sub eax, ecx
    cmp eax, edx
    {disp32} jge engine_at_e120
    {disp32} jmp engine_at_e0d1
engine_at_dd61:
    cmp dword ptr [esp + 0x8c], 0
    {disp32} je engine_at_e120
    mov edx, dword ptr [esp + 0x4c]
    mov eax, edi
    mov ebx, dword ptr [esp + 0x8c]
    sub eax, edx
    xor eax, ebx
    mov dword ptr [esp + 0x20], edi
    test eax, eax
    {disp32} jl engine_at_e120
    test byte ptr [esp + 0x50], 0x40
    je engine_at_ddb9
    cmp edi, dword ptr [esp + 0x4c]
    setl al
    mov edx, eax
    mov bl, byte ptr [esp + 0x50]
    {noimm8s} and edx, 0xff
    test bl, 8
    sete al
    {noimm8s} and eax, 0xff
    cmp edx, eax
    {disp32} je engine_at_e120
engine_at_ddb9:
    mov eax, dword ptr [esp + 0x20]
    mov edi, dword ptr [esp + 0x4c]
    mov ecx, dword ptr [esp + 0x8c]
    mov ebx, dword ptr [esp + 0x84]
    sub eax, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp]
    add edx, eax
    mov eax, dword ptr [esp + 0x20]
    mov ebx, dword ptr [esp + 0x88]
    sub eax, edi
    mov dword ptr [esp + 0x28], edx
    imul ebx
    idiv ecx
    mov ebx, dword ptr [esp]
    lea edx, [eax + ebp]
    mov eax, dword ptr [esp + 0x28]
    sub eax, ebx
    mov dword ptr [esp + 0x24], edx
    test eax, eax
    jns engine_at_de05
    neg eax
engine_at_de05:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ebp
    test eax, eax
    jns engine_at_de13
    neg eax
engine_at_de13:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x9c]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [eax]
    sub eax, ecx
    test eax, eax
    jns engine_at_de2a
    neg eax
engine_at_de2a:
    mov edx, eax
    mov eax, dword ptr [esp + 0xa0]
    mov eax, dword ptr [eax]
    sub eax, ebp
    test eax, eax
    jns engine_at_de3d
    neg eax
engine_at_de3d:
    add eax, edx
    cmp ebx, eax
    {disp32} jg engine_at_e120
    movsx eax, word ptr [esi + 0x15]
    mov dword ptr [esp + 0x3c], eax
    mov ecx, eax
    mov eax, dword ptr [eax*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    movsx edx, al
    movsx eax, byte ptr [esi + 0x13]
    add eax, edx
    mov edx, dword ptr [ecx*4 + _picanm]
    sar edx, 0x10
    {noimm8s} and edx, 0xff
    movsx ebx, dl
    movsx edx, byte ptr [esi + 0x14]
    add edx, ebx
    mov ebx, dword ptr [esp + 0x50]
    and ebx, 4
    test ebx, ebx
    jle engine_at_de8f
    neg eax
engine_at_de8f:
    mov ebx, dword ptr [esp + 0x50]
    and ebx, 8
    test ebx, ebx
    jle engine_at_de9c
    neg edx
engine_at_de9c:
    movsx ebx, word ptr [esi + 0x17]
    lea ecx, [ebx + 0x200]
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov edi, dword ptr [esp + 0x3c]
    mov dword ptr [esp + 0x14], ebx
    movsx ebx, word ptr [edi*2 + _tilesizx]
    mov dword ptr [esp + 0x10], ebx
    xor ebx, ebx
    mov bl, byte ptr [esi + 0x11]
    mov dword ptr [esp + 8], ebx
    movsx ebx, word ptr [edi*2 + _tilesizy]
    mov dword ptr [esp + 0xc], ebx
    xor ebx, ebx
    mov bl, byte ptr [esi + 0x12]
    mov dword ptr [esp + 4], ebx
    mov ebx, dword ptr [esp + 0x10]
    sar ebx, 1
    add eax, ebx
    mov ebx, dword ptr [esp + 8]
    imul ebx, eax
    mov eax, dword ptr [esp + 0xc]
    sar eax, 1
    add eax, edx
    mov edx, dword ptr [esp + 4]
    imul edx, eax
    {noimm8s} and ecx, 0x7ff
    movsx ecx, word ptr [ecx*2 + _sintable]
    mov esi, ecx
    mov dword ptr [esp + 0x1c], ebx
    mov eax, dword ptr [esp + 0x14]
    mov edi, edx
    mov dword ptr [esp + 0x18], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov esi, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x5c]
    mov ebx, dword ptr [esp + 0x18]
    sub eax, esi
    mov esi, ecx
    add edi, eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x5c], edi
    neg esi
    mov edi, dword ptr [esp + 0x1c]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x24]
    mov ebx, dword ptr [esp + 0x60]
    sub eax, edx
    add ebx, eax
    mov edi, dword ptr [esp + 8]
    mov dword ptr [esp + 0x60], ebx
    mov ebx, dword ptr [esp + 0x10]
    imul ebx, edi
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x5c]
    mov edi, dword ptr [esp + 0x60]
    sub edx, eax
    mov eax, ecx
    mov dword ptr [esp + 0x58], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0xc]
    add edi, eax
    imul ebx, dword ptr [esp + 4]
    mov eax, ecx
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    mov eax, dword ptr [esp + 0x58]
    neg ecx
    add eax, ecx
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [esp + 0x5c]
    add eax, ecx
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    neg ecx
    mov edx, dword ptr [esp + 0x60]
    lea esi, [edi + ecx]
    add ecx, edx
    xor edx, edi
    xor al, al
    test edx, edx
    jge engine_at_e014
    mov edx, dword ptr [esp + 0x5c]
    xor edx, dword ptr [esp + 0x58]
    test edx, edx
    jge engine_at_e00b
    mov edx, dword ptr [esp + 0x58]
    imul edx, dword ptr [esp + 0x60]
    mov ebx, dword ptr [esp + 0x5c]
    imul ebx, edi
    cmp ebx, edx
    setl ah
    cmp edi, dword ptr [esp + 0x60]
    setg al
    xor al, ah
    jmp engine_at_e014
engine_at_e00b:
    cmp dword ptr [esp + 0x5c], 0
    jl engine_at_e014
    mov al, 1
engine_at_e014:
    mov edx, edi
    xor edx, esi
    test edx, edx
    jge engine_at_e04f
    mov edx, dword ptr [esp + 0x58]
    xor edx, dword ptr [esp + 0x38]
    test edx, edx
    jge engine_at_e046
    mov ebx, dword ptr [esp + 0x58]
    imul ebx, esi
    mov edx, dword ptr [esp + 0x38]
    imul edx, edi
    cmp ebx, edx
    setl ah
    cmp edi, esi
    setl dl
    xor ah, dl
    xor al, ah
    jmp engine_at_e04f
engine_at_e046:
    cmp dword ptr [esp + 0x58], 0
    jl engine_at_e04f
    xor al, 1
engine_at_e04f:
    mov edx, esi
    xor edx, ecx
    test edx, edx
    jge engine_at_e08a
    mov edx, dword ptr [esp + 0x38]
    mov ebx, dword ptr [esp + 0x40]
    xor edx, ebx
    test edx, edx
    jge engine_at_e081
    imul ebx, esi
    mov edx, dword ptr [esp + 0x38]
    imul edx, ecx
    cmp edx, ebx
    setl ah
    mov dl, ah
    cmp esi, ecx
    setl ah
    xor ah, dl
    xor al, ah
    jmp engine_at_e08a
engine_at_e081:
    cmp dword ptr [esp + 0x38], 0
    jl engine_at_e08a
    xor al, 1
engine_at_e08a:
    mov edx, dword ptr [esp + 0x60]
    xor edx, ecx
    test edx, edx
    jge engine_at_e0cd
    mov edx, dword ptr [esp + 0x40]
    mov edi, dword ptr [esp + 0x5c]
    xor edx, edi
    test edx, edx
    jge engine_at_e0c4
    mov ebx, dword ptr [esp + 0x40]
    mov esi, dword ptr [esp + 0x60]
    imul ebx, esi
    mov edx, edi
    imul edx, ecx
    cmp ebx, edx
    setl ah
    mov dl, ah
    cmp ecx, esi
    setl ah
    xor ah, dl
    xor al, ah
    jmp engine_at_e0cd
engine_at_e0c4:
    cmp dword ptr [esp + 0x40], 0
    jl engine_at_e0cd
    xor al, 1
engine_at_e0cd:
    test al, al
    je engine_at_e120
engine_at_e0d1:
    mov edx, dword ptr [esp + 0x90]
    mov eax, dword ptr [esp + 0x64]
    mov word ptr [edx], ax
    mov eax, dword ptr [esp + 0x94]
    mov edx, dword ptr [esp + 0x98]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x54]
    mov word ptr [edx], ax
    mov edx, dword ptr [esp + 0x9c]
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0xa0]
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0xa4]
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [edx], eax
engine_at_e120:
    mov eax, dword ptr [esp + 0x54]
    movsx eax, word ptr [eax*2 + _nextspritesect]
engine_at_e12c:
    mov dword ptr [esp + 0x54], eax
    mov esi, dword ptr [esp + 0x54]
    test esi, esi
    {disp32} jge engine_at_d93a
    mov ecx, dword ptr [esp + 0x68]
    inc ecx
    mov esi, dword ptr [esp + 0x70]
    mov dword ptr [esp + 0x68], ecx
    cmp cx, si
    {disp32} jl engine_at_d589
    xor eax, eax
engine_at_e154:
    add esp, 0x74
engine_at_e157:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x24
neartag_:
    push esi
    push edi
    push ebp
    sub esp, 0x5c
    mov edi, dword ptr [esp + 0x80]
    mov dword ptr [esp + 0x40], eax
    mov dword ptr [esp + 0x28], edx
    mov dword ptr [esp + 0x20], ebx
    mov eax, dword ptr [esp + 0x70]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x74]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x78]
    {noimm8s} mov word ptr [eax], 0xffff
    mov eax, dword ptr [esp + 0x7c]
    {noimm8s} mov dword ptr [eax], 0
    test cx, cx
    {disp32} jl engine_at_e7b3
    xor eax, eax
    mov al, byte ptr [esp + 0x84]
    cmp eax, 1
    {disp32} jl engine_at_e7b3
    cmp eax, 3
    {disp32} jg engine_at_e7b3
    movsx esi, word ptr [esp + 0x6c]
    lea eax, [esi + 0xa00]
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, edi
    cwde
    imul ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x3c], eax
    add edx, eax
    lea eax, [esi + 0x800]
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    cwde
    mov dword ptr [esp + 0x34], edx
    imul ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0xc], eax
    mov word ptr [_clipsectorlist], cx
    xor ebx, edi
    add edx, eax
    mov dword ptr [esp + 0x2c], ebx
    mov dword ptr [esp + 0x30], edx
    xor edx, edx
    {noimm8s} mov ebx, 1
    mov dword ptr [esp + 0x1c], edx
    xor edx, edx
    mov dword ptr [esp + 0x44], ebx
    mov dword ptr [esp + 0x4c], edx
engine_at_e238:
    movsx eax, word ptr [esp + 0x4c]
    mov ax, word ptr [eax*2 + _clipsectorlist]
    movsx edx, ax
    mov dword ptr [esp + 0x54], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov dx, word ptr [eax + _sector]
    mov ax, word ptr [eax + _sector + 2]
    add eax, edx
    dec eax
    mov dword ptr [esp + 0x48], eax
    movsx eax, dx
    mov ebp, eax
    shl ebp, 5
    mov dword ptr [esp + 0x24], eax
    {noimm8s} add ebp, OFFSET FLAT:_wall
    {disp32} jmp engine_at_e4c8
engine_at_e284:
    movsx eax, word ptr [ebp + 8]
    {disp8} mov edx, dword ptr [ebp]
    xor ecx, ecx
    shl eax, 5
    mov dword ptr [esp + 0x10], edx
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov word ptr [esp + 0x50], cx
    mov edx, dword ptr [ebp + 4]
    mov edi, dword ptr [eax]
    mov esi, dword ptr [eax + 4]
    mov ax, word ptr [ebp + 0xa]
    mov dword ptr [esp + 0x38], edx
    mov dword ptr [esp + 0x58], eax
    test ax, ax
    jl engine_at_e311
    mov al, byte ptr [esp + 0x84]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_e2e5
    movsx edx, word ptr [esp + 0x58]
    mov eax, edx
    shl eax, 3
    add eax, edx
    cmp word ptr [edx + eax*4 + _sector + 31], 0
    je engine_at_e2e5
    {noimm8s} mov word ptr [esp + 0x50], 1
engine_at_e2e5:
    mov al, byte ptr [esp + 0x84]
    and al, 2
    {noimm8s} and eax, 0xff
    je engine_at_e311
    movsx edx, word ptr [esp + 0x58]
    mov eax, edx
    shl eax, 3
    add eax, edx
    cmp word ptr [edx + eax*4 + _sector + 33], 0
    je engine_at_e311
    or byte ptr [esp + 0x50], 1
engine_at_e311:
    mov al, byte ptr [esp + 0x84]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_e32d
    cmp word ptr [ebp + 0x1a], 0
    je engine_at_e32d
    or byte ptr [esp + 0x50], 2
engine_at_e32d:
    mov al, byte ptr [esp + 0x84]
    and al, 2
    {noimm8s} and eax, 0xff
    je engine_at_e349
    cmp word ptr [ebp + 0x1c], 0
    je engine_at_e349
    or byte ptr [esp + 0x50], 2
engine_at_e349:
    cmp word ptr [esp + 0x50], 0
    jne engine_at_e35d
    cmp word ptr [esp + 0x58], 0
    {disp32} jl engine_at_e4bc
engine_at_e35d:
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x40]
    mov ebx, dword ptr [esp + 0x28]
    sub eax, edx
    mov edx, esi
    sub edx, ebx
    mov ebx, eax
    imul ebx, edx
    mov ecx, dword ptr [esp + 0x40]
    mov edx, edi
    mov eax, dword ptr [esp + 0x38]
    sub edx, ecx
    sub eax, dword ptr [esp + 0x28]
    imul eax, edx
    cmp ebx, eax
    {disp32} jl engine_at_e4bc
    mov eax, esp
    push eax
    lea eax, [esp + 8]
    push eax
    lea eax, [esp + 0x10]
    push eax
    push esi
    push edi
    mov esi, dword ptr [esp + 0x4c]
    push esi
    mov edi, dword ptr [esp + 0x28]
    push edi
    mov eax, dword ptr [esp + 0x48]
    mov edx, dword ptr [esp + 0x4c]
    push eax
    mov ecx, dword ptr [esp + 0x54]
    mov ebx, dword ptr [esp + 0x40]
    push edx
    mov eax, dword ptr [esp + 0x64]
    mov edx, dword ptr [esp + 0x4c]
    call lintersect_
    cmp eax, 1
    {disp32} jne engine_at_e4bc
    mov ecx, dword ptr [esp + 0x50]
    test cx, cx
    {disp32} je engine_at_e47c
    mov eax, ecx
    xor ah, ch
    and al, 1
    cwde
    test eax, eax
    je engine_at_e3f3
    mov edx, dword ptr [esp + 0x70]
    mov eax, dword ptr [esp + 0x58]
    mov word ptr [edx], ax
engine_at_e3f3:
    mov eax, dword ptr [esp + 0x50]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    je engine_at_e40b
    mov edx, dword ptr [esp + 0x74]
    mov eax, dword ptr [esp + 0x24]
    mov word ptr [edx], ax
engine_at_e40b:
    movsx edx, word ptr [esp + 0x6c]
    lea eax, [edx + 0x800]
    mov esi, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7ff
    mov ebx, dword ptr [esp + 0x28]
    mov ecx, dword ptr [esp + 0x40]
    mov di, word ptr [eax*2 + _sintable]
    lea eax, [edx + 0xa00]
    sub esi, ebx
    {noimm8s} and eax, 0x7ff
    movsx edi, di
    mov dx, word ptr [eax*2 + _sintable]
    mov eax, dword ptr [esp + 8]
    movsx ebx, dx
    sub eax, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [esp + 0x7c]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp]
    mov dword ptr [esp + 0x2c], eax
engine_at_e47c:
    cmp word ptr [esp + 0x58], 0
    jl engine_at_e4bc
    movsx eax, word ptr [esp + 0x44]
    mov ebx, dword ptr [esp + 0x58]
    jmp engine_at_e499
engine_at_e48f:
    cmp bx, word ptr [eax*2 + _clipsectorlist]
    je engine_at_e49e
engine_at_e499:
    dec eax
    test eax, eax
    jge engine_at_e48f
engine_at_e49e:
    test eax, eax
    jge engine_at_e4bc
    movsx eax, word ptr [esp + 0x44]
    mov ecx, dword ptr [esp + 0x44]
    mov edx, dword ptr [esp + 0x58]
    inc ecx
    mov word ptr [eax*2 + _clipsectorlist], dx
    mov dword ptr [esp + 0x44], ecx
engine_at_e4bc:
    mov ecx, dword ptr [esp + 0x24]
    inc ecx
    add ebp, 0x20
    mov dword ptr [esp + 0x24], ecx
engine_at_e4c8:
    movsx eax, word ptr [esp + 0x48]
    cmp eax, dword ptr [esp + 0x24]
    {disp32} jge engine_at_e284
    movsx eax, word ptr [esp + 0x54]
    movsx eax, word ptr [eax*2 + _headspritesect]
    {disp32} jmp engine_at_e78d
engine_at_e4e9:
    imul esi, esi, 0x2b
    xor ebx, ebx
    mov al, byte ptr [esp + 0x84]
    mov word ptr [esp + 0x50], bx
    and al, 1
    {noimm8s} add esi, OFFSET FLAT:_sprite
    {noimm8s} and eax, 0xff
    je engine_at_e517
    cmp word ptr [esi + 0x25], 0
    je engine_at_e517
    {noimm8s} mov word ptr [esp + 0x50], 1
engine_at_e517:
    mov al, byte ptr [esp + 0x84]
    and al, 2
    {noimm8s} and eax, 0xff
    je engine_at_e533
    cmp word ptr [esi + 0x27], 0
    je engine_at_e533
    or byte ptr [esp + 0x50], 1
engine_at_e533:
    cmp word ptr [esp + 0x50], 0
    {disp32} je engine_at_e781
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [esi + 8]
    mov ebp, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x3c]
    sub eax, ebp
    imul eax, edx
    mov ebx, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x38]
    mov ecx, dword ptr [esp + 0xc]
    sub edx, ebx
    imul edx, ecx
    lea edi, [eax + edx]
    test edi, edi
    {disp32} jle engine_at_e781
    mov eax, dword ptr [esp + 0x3c]
    imul eax, eax
    mov ebp, ecx
    imul ebp, ecx
    add ebp, eax
    {disp32} je engine_at_e781
    mov eax, dword ptr [esp + 0x1c]
    mov ecx, ebp
    mov ebx, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x20]
    add edx, eax
    mov dword ptr [esp], edx
    movsx eax, word ptr [esi + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizy]
    xor eax, eax
    mov al, byte ptr [esi + 0x12]
    imul eax, edx
    mov dx, word ptr [esi + 0xc]
    xor dh, dh
    and dl, 0x80
    movsx edx, dx
    test edx, edx
    je engine_at_e5da
    mov ebx, dword ptr [esp + 0x18]
    lea edx, [eax + eax]
    add ebx, edx
    mov dword ptr [esp + 0x18], ebx
engine_at_e5da:
    movsx edx, word ptr [esi + 0x15]
    shl edx, 2
    test byte ptr [edx + _picanm + 2], 0xff
    je engine_at_e611
    mov edx, dword ptr [edx + _picanm]
    sar edx, 0x10
    xor ebx, ebx
    {noimm8s} and edx, 0xff
    mov bl, byte ptr [esi + 0x12]
    movsx edx, dl
    imul edx, ebx
    mov ecx, dword ptr [esp + 0x18]
    shl edx, 2
    sub ecx, edx
    mov dword ptr [esp + 0x18], ecx
engine_at_e611:
    mov edx, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x18]
    cmp edx, ebx
    {disp32} jg engine_at_e781
    shl eax, 2
    mov edx, ebx
    mov ecx, dword ptr [esp]
    sub edx, eax
    cmp edx, ecx
    {disp32} jg engine_at_e781
    mov eax, dword ptr [esp + 0x38]
    mov edx, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x3c]
    sub eax, edx
    imul eax, ebx
    mov ecx, dword ptr [esp + 0x40]
    mov edx, dword ptr [esp + 0x10]
    sub edx, ecx
    imul edx, dword ptr [esp + 0xc]
    sub eax, edx
    mov ecx, ebp
    mov ebx, eax
    mov eax, dword ptr [esp + 0x3c]
    imul ebx
    idiv ecx
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    idiv ecx
    imul eax, eax
    mov ebx, dword ptr [esp + 0x14]
    imul ebx, ebx
    add ebx, eax
    movsx eax, word ptr [esi + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizx]
    xor eax, eax
    mov al, byte ptr [esi + 0x11]
    imul eax, edx
    imul eax, eax
    sar eax, 7
    cmp ebx, eax
    {disp32} jg engine_at_e781
    mov eax, dword ptr [esp + 0x3c]
    mov ebx, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x40]
    add edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 8], edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x28]
    mov esi, dword ptr [esp + 0x40]
    add edx, eax
    mov eax, dword ptr [esp + 8]
    mov edi, dword ptr [esp + 0x28]
    sub eax, esi
    mov dword ptr [esp + 4], edx
    test eax, eax
    jns engine_at_e6d4
    neg eax
engine_at_e6d4:
    mov edx, eax
    mov eax, dword ptr [esp + 4]
    sub eax, edi
    test eax, eax
    jns engine_at_e6e2
    neg eax
engine_at_e6e2:
    lea ebx, [edx + eax]
    mov eax, dword ptr [esp + 0x34]
    sub eax, esi
    test eax, eax
    jns engine_at_e6f1
    neg eax
engine_at_e6f1:
    mov edx, eax
    mov eax, dword ptr [esp + 0x30]
    sub eax, edi
    test eax, eax
    jns engine_at_e6ff
    neg eax
engine_at_e6ff:
    add eax, edx
    cmp ebx, eax
    jge engine_at_e781
    mov edx, dword ptr [esp + 0x78]
    mov eax, dword ptr [esp + 0x24]
    mov word ptr [edx], ax
    movsx edx, word ptr [esp + 0x6c]
    lea eax, [edx + 0x800]
    mov ebp, dword ptr [esp + 4]
    {noimm8s} and eax, 0x7ff
    mov ebx, dword ptr [esp + 0x40]
    sub ebp, edi
    mov si, word ptr [eax*2 + _sintable]
    lea eax, [edx + 0xa00]
    movsx edi, si
    {noimm8s} and eax, 0x7ff
    mov edx, dword ptr [esp + 8]
    mov esi, ebp
    mov ax, word ptr [eax*2 + _sintable]
    sub edx, ebx
    movsx ebx, ax
    mov eax, edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [esp + 0x7c]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp]
    mov dword ptr [esp + 0x2c], eax
engine_at_e781:
    mov eax, dword ptr [esp + 0x24]
    movsx eax, word ptr [eax*2 + _nextspritesect]
engine_at_e78d:
    mov dword ptr [esp + 0x24], eax
    mov esi, dword ptr [esp + 0x24]
    test esi, esi
    {disp32} jge engine_at_e4e9
    mov edi, dword ptr [esp + 0x4c]
    inc edi
    mov edx, dword ptr [esp + 0x44]
    mov dword ptr [esp + 0x4c], edi
    cmp di, dx
    {disp32} jl engine_at_e238
engine_at_e7b3:
    xor eax, eax
    add esp, 0x5c
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x1c
lintersect_:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    mov esi, edx
    mov dword ptr [esp + 0x14], ebx
    mov ebx, dword ptr [esp + 0x3c]
    mov ebp, dword ptr [esp + 0x2c]
    mov edi, ecx
    mov ecx, dword ptr [esp + 0x40]
    sub edi, eax
    sub ebp, edx
    mov eax, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x38]
    sub eax, ebx
    sub edx, ecx
    mov ebx, edi
    imul ebx, edx
    mov dword ptr [esp + 0x18], eax
    imul eax, ebp
    sub ebx, eax
    mov eax, dword ptr [esp + 0x38]
    sub eax, esi
    mov ecx, dword ptr [esp]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x34]
    sub eax, ecx
    mov ecx, ebp
    imul ecx, eax
    imul eax, edx
    mov dword ptr [esp + 4], ecx
    mov ecx, dword ptr [esp + 0x10]
    imul ecx, edi
    mov dword ptr [esp + 0xc], ecx
    mov ecx, dword ptr [esp + 0x10]
    imul ecx, dword ptr [esp + 0x18]
    mov edx, dword ptr [esp + 4]
    mov dword ptr [esp + 8], ecx
    mov ecx, dword ptr [esp + 0xc]
    sub ecx, edx
    sub eax, dword ptr [esp + 8]
    test ebx, ebx
    jl engine_at_e85d
    jne engine_at_e849
engine_at_e842:
    xor eax, eax
    {disp32} jmp engine_at_e8c9
engine_at_e849:
    mov edx, eax
    test eax, eax
    jl engine_at_e842
    cmp eax, ebx
    jge engine_at_e842
    test ecx, ecx
    jl engine_at_e842
    cmp ecx, ebx
    jl engine_at_e86f
    jmp engine_at_e842
engine_at_e85d:
    mov edx, eax
    test eax, eax
    jg engine_at_e842
    cmp eax, ebx
    jle engine_at_e842
    test ecx, ecx
    jg engine_at_e842
    cmp ecx, ebx
    jle engine_at_e842
engine_at_e86f:
    mov eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x18
    shl eax, 0x18
    idiv ebx
    mov ecx, eax
    mov ebx, eax
    mov eax, edi
    imul ebx
    shrd eax, edx, 0x18
    mov edx, dword ptr [esp]
    add edx, eax
    mov eax, dword ptr [esp + 0x44]
    mov dword ptr [eax], edx
    mov eax, ebp
    imul ebx
    shrd eax, edx, 0x18
    add esi, eax
    mov eax, dword ptr [esp + 0x48]
    mov ebx, dword ptr [esp + 0x14]
    mov dword ptr [eax], esi
    mov eax, dword ptr [esp + 0x30]
    sub eax, ebx
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 0x18
    mov edx, dword ptr [esp + 0x14]
    add edx, eax
    mov eax, dword ptr [esp + 0x4c]
    mov dword ptr [eax], edx
    {noimm8s} mov eax, 1
engine_at_e8c9:
    add esp, 0x1c
    {disp32} jmp engine_at_e157
rintersect_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov edi, eax
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp], ebx
    mov esi, ecx
    mov ecx, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x38]
    mov eax, esi
    sub ecx, ebx
    imul eax, ecx
    mov ebp, dword ptr [esp + 0x2c]
    sub ebp, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x24]
    imul edx, ebp
    mov ebx, dword ptr [esp + 0x10]
    sub eax, edx
    mov edx, dword ptr [esp + 0x30]
    sub edx, ebx
    mov dword ptr [esp + 0xc], edx
    mov edx, dword ptr [esp + 0x2c]
    mov ebx, dword ptr [esp + 0x24]
    sub edx, edi
    imul ebx, edx
    imul edx, ecx
    mov dword ptr [esp + 8], ebx
    mov ebx, dword ptr [esp + 0xc]
    imul ebx, esi
    mov dword ptr [esp + 4], ebx
    imul ebp, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    sub edx, ebp
    sub ecx, ebx
    test eax, eax
    jl engine_at_e961
    {disp32} je engine_at_e9c3
    mov ebp, edx
    test edx, edx
    jge engine_at_e957
engine_at_e950:
    xor eax, eax
    {disp32} jmp engine_at_e9c3
engine_at_e957:
    test ecx, ecx
    jl engine_at_e950
    cmp ecx, eax
    jl engine_at_e96f
    jmp engine_at_e950
engine_at_e961:
    mov ebp, edx
    test edx, edx
    jg engine_at_e950
    test ecx, ecx
    jg engine_at_e950
    cmp ecx, eax
    jle engine_at_e950
engine_at_e96f:
    mov ebx, eax
    mov eax, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov ebx, eax
    mov eax, esi
    imul ebx
    shrd eax, edx, 0x10
    add edi, eax
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [eax], edi
    mov eax, dword ptr [esp + 0x24]
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x10]
    add edx, eax
    mov eax, dword ptr [esp + 0x40]
    mov dword ptr [eax], edx
    mov eax, dword ptr [esp + 0x28]
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp]
    add edx, eax
    mov eax, dword ptr [esp + 0x44]
    mov dword ptr [eax], edx
    {noimm8s} mov eax, 1
engine_at_e9c3:
    add esp, 0x14
    {disp32} jmp engine_at_e157
dragpoint_:
    push ecx
    push esi
    push edi
    mov ecx, eax
    mov edi, edx
    mov esi, ebx
    cwde
    shl eax, 5
    mov dword ptr [eax + _wall], edx
    mov dword ptr [eax + _wall + 4], ebx
    {noimm8s} mov edx, 0x2000
    mov eax, ecx
engine_at_e9eb:
    cwde
    shl eax, 5
    mov bx, word ptr [eax + _wall + 12]
    test bx, bx
    jge engine_at_ea46
    mov eax, ecx
engine_at_e9fd:
    movsx ebx, ax
    mov eax, ebx
    call lastwall_
    shl eax, 5
    cmp word ptr [eax + _wall + 12], 0
    jl engine_at_ea74
    mov eax, ebx
    call lastwall_
    shl eax, 5
    mov ax, word ptr [eax + _wall + 12]
    movsx ebx, ax
    shl ebx, 5
    mov dword ptr [ebx + _wall], edi
    dec edx
    mov dword ptr [ebx + _wall + 4], esi
    cmp ax, cx
    je engine_at_ea74
    test dx, dx
    jg engine_at_e9fd
    pop edi
    pop esi
    pop ecx
    ret
engine_at_ea46:
    movsx eax, bx
    shl eax, 5
    mov ax, word ptr [eax + _wall + 8]
    movsx ebx, ax
    shl ebx, 5
    mov dword ptr [ebx + _wall], edi
    dec edx
    mov dword ptr [ebx + _wall + 4], esi
    cmp ax, cx
    je engine_at_ea74
    test dx, dx
    {disp32} jg engine_at_e9eb
engine_at_ea74:
    pop edi
    pop esi
    pop ecx
    ret
lastwall_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jle engine_at_ea98
    cwde
    mov edx, eax
    shl edx, 5
    cmp si, word ptr [edx + _sintable + 4072]
    jne engine_at_ea98
    dec eax
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
engine_at_ea98:
    {noimm8s} mov eax, 0x2000
    movsx ebx, si
    movsx ecx, si
engine_at_eaa3:
    mov edx, ebx
    shl edx, 5
    movsx edx, word ptr [edx + _wall + 8]
    cmp edx, ecx
    jne engine_at_eaba
    mov eax, ebx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
engine_at_eaba:
    dec eax
    mov ebx, edx
    test eax, eax
    jg engine_at_eaa3
    mov eax, ecx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
clipmove_:
    push esi
    push edi
    push ebp
    sub esp, 0x30
    mov esi, dword ptr [esp + 0x44]
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [esp + 0x1c], edx
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x18], ecx
    mov eax, dword ptr [esp + 0x40]
    or eax, esi
    {disp32} je engine_at_edd2
    xor edx, edx
    mov eax, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x24], eax
    mov edx, dword ptr [esp + 0x20]
    sar eax, 0xe
    mov edx, dword ptr [edx]
    add edx, eax
    mov dword ptr [esp + 0xc], edx
    mov eax, esi
    mov edx, dword ptr [esp + 0x1c]
    sar eax, 0xe
    mov edx, dword ptr [edx]
    add edx, eax
    xor eax, eax
    mov al, byte ptr [esp + 0x54]
    push eax
    mov ebx, dword ptr [esp + 0x54]
    push ebx
    mov ecx, dword ptr [esp + 0x54]
    mov ebp, dword ptr [esp + 0x50]
    push ecx
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0x14], edx
    push ebp
    movsx eax, word ptr [eax]
    mov ebx, dword ptr [esp + 0x24]
    push eax
    mov ecx, dword ptr [esp + 0x20]
    mov eax, dword ptr [esp + 0x34]
    push edx
    mov edx, dword ptr [esp + 0x34]
    mov ebx, dword ptr [ebx]
    mov eax, dword ptr [eax]
    mov edx, dword ptr [edx]
    call getcliplines_
    {noimm8s} mov edx, 3
    mov edi, esi
    mov dword ptr [esp + 0x28], edx
engine_at_eb61:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 8]
    mov ecx, esp
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x20]
    lea ebx, [esp + 4]
    mov edx, dword ptr [edx]
    mov eax, dword ptr [eax]
    call raytrace_
    mov dword ptr [esp + 0x2c], eax
    test ax, ax
    {disp32} jl engine_at_ecd9
    cwde
    mov ebp, dword ptr [eax*4 + _clipx2]
    mov edx, dword ptr [eax*4 + _clipx1]
    mov ecx, dword ptr [eax*4 + _clipy2]
    sub ebp, edx
    mov ebx, dword ptr [eax*4 + _clipy1]
    mov eax, ebp
    imul eax, ebp
    sub ecx, ebx
    mov ebx, ecx
    imul ebx, ecx
    add ebx, eax
    test ebx, ebx
    jle engine_at_ec15
    mov eax, dword ptr [esp + 0xc]
    mov esi, dword ptr [esp + 4]
    sub eax, esi
    mov esi, eax
    imul esi, ebp
    mov edx, dword ptr [esp]
    mov eax, dword ptr [esp + 8]
    sub eax, edx
    imul eax, ecx
    add eax, esi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    mov ebx, eax
    mov eax, ebp
    imul ebx
    shrd eax, edx, 0x14
    mov edx, dword ptr [esp + 4]
    add edx, eax
    mov eax, ecx
    mov dword ptr [esp + 0xc], edx
    imul ebx
    shrd eax, edx, 0x14
    mov edx, dword ptr [esp]
    add edx, eax
    mov dword ptr [esp + 8], edx
engine_at_ec15:
    mov eax, dword ptr [esp + 0x24]
    mov esi, ebp
    sar eax, 6
    imul esi, eax
    mov eax, edi
    sar eax, 6
    imul eax, ecx
    movsx edx, word ptr [esp + 0x28]
    inc edx
    add esi, eax
    jmp engine_at_ec7c
engine_at_ec33:
    movsx eax, word ptr [edx*2 + _hitwalls]
    mov ebx, dword ptr [eax*4 + _clipx2]
    mov ecx, dword ptr [eax*4 + _clipx1]
    sub ebx, ecx
    mov ecx, ebx
    mov ebx, dword ptr [esp + 0x24]
    sar ebx, 6
    imul ebx, ecx
    mov ebp, dword ptr [eax*4 + _clipy1]
    mov ecx, dword ptr [eax*4 + _clipy2]
    mov eax, edi
    sub ecx, ebp
    sar eax, 6
    imul eax, ecx
    add ebx, eax
    xor ebx, esi
    test ebx, ebx
    {disp32} jl engine_at_edce
    inc edx
engine_at_ec7c:
    cmp edx, 3
    jle engine_at_ec33
    movsx ecx, word ptr [esp + 0x2c]
    lea edx, [esp + 8]
    lea eax, [esp + 0xc]
    mov ebx, ecx
    call keepaway_
    mov eax, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 4]
    mov esi, dword ptr [esp + 8]
    sub eax, ebx
    mov ebp, dword ptr [esp]
    shl eax, 0xe
    sub esi, ebp
    mov dword ptr [esp + 0x40], eax
    movsx eax, word ptr [esp + 0x28]
    shl esi, 0xe
    cmp eax, 3
    jne engine_at_ecc8
    movsx eax, word ptr [ecx*2 + _clipobjectval]
    mov dword ptr [esp + 0x10], eax
engine_at_ecc8:
    movsx eax, word ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x2c]
    mov word ptr [eax*2 + _hitwalls], dx
engine_at_ecd9:
    mov edx, dword ptr [esp + 0x20]
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x28]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x40]
    dec ebx
    or eax, esi
    mov dword ptr [esp + 0x28], ebx
    test eax, eax
    je engine_at_ed10
    cmp word ptr [esp + 0x2c], 0
    jl engine_at_ed10
    test bx, bx
    {disp32} jg engine_at_eb61
engine_at_ed10:
    xor ecx, ecx
    jmp engine_at_ed48
engine_at_ed14:
    lea esi, [ecx + ecx]
    mov edx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x20]
    movsx ebx, word ptr [esi + _clipsectorlist]
    mov edx, dword ptr [edx]
    mov eax, dword ptr [eax]
    call inside_
    cmp eax, 1
    jne engine_at_ed47
    mov edx, dword ptr [esp + 0x18]
    mov ax, word ptr [esi + _clipsectorlist]
    mov word ptr [edx], ax
    {disp32} jmp engine_at_edce
engine_at_ed47:
    inc ecx
engine_at_ed48:
    movsx eax, word ptr [_clipsectnum]
    cmp ecx, eax
    jl engine_at_ed14
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} mov word ptr [eax], 0xffff
    movsx ecx, word ptr [_numsectors]
    {noimm8s} mov esi, 0x7fffffff
    jmp engine_at_edc9
engine_at_ed6a:
    mov edx, dword ptr [esp + 0x1c]
    mov eax, dword ptr [esp + 0x20]
    movsx ebx, cx
    mov edx, dword ptr [edx]
    mov eax, dword ptr [eax]
    call inside_
    cmp eax, 1
    jne engine_at_edc9
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    shl eax, 2
    mov edx, dword ptr [esp + 0x14]
    add eax, ecx
    mov edi, dword ptr [edx]
    mov ebx, dword ptr [eax + _sector + 12]
    sub ebx, edi
    test ebx, ebx
    jle engine_at_eda7
    cmp ebx, esi
    jge engine_at_edc9
    jmp engine_at_edc0
engine_at_eda7:
    mov ebx, edi
    sub ebx, dword ptr [eax + _sector + 16]
    test ebx, ebx
    jg engine_at_edbc
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [eax], cx
    jmp engine_at_edce
engine_at_edbc:
    cmp ebx, esi
    jge engine_at_edc9
engine_at_edc0:
    mov eax, dword ptr [esp + 0x18]
    mov esi, ebx
    mov word ptr [eax], cx
engine_at_edc9:
    dec ecx
    test ecx, ecx
    jge engine_at_ed6a
engine_at_edce:
    mov eax, dword ptr [esp + 0x10]
engine_at_edd2:
    add esp, 0x30
engine_at_edd5:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x18
getcliplines_:
    push esi
    push edi
    push ebp
    sub esp, 0x6c
    push eax
    push edx
    push ebx
    xor edx, edx
    mov ebx, dword ptr [esp + 0x8c]
    mov word ptr [_clipnum], dx
    test bx, bx
    {disp32} jl engine_at_fc5c
    add eax, ecx
    sar eax, 1
    mov edx, dword ptr [esp + 0x88]
    mov dword ptr [esp + 0x48], eax
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [esp + 8]
    add eax, edx
    sub ecx, ebx
    sar eax, 1
    mov dword ptr [esp + 0x34], ecx
    mov dword ptr [esp + 0x44], eax
    mov eax, edx
    mov edx, dword ptr [esp + 0x34]
    imul edx, edx
    mov ecx, dword ptr [esp + 4]
    sub eax, ecx
    mov dword ptr [esp + 0x30], eax
    imul eax, eax
    add eax, edx
    mov ebp, dword ptr [esp + 0x90]
    test eax, eax
    jns engine_at_ee47
    neg eax
engine_at_ee47:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_ee59
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_ee6d
engine_at_ee59:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_ee6d:
    sar eax, 0xa
    {noimm8s} add eax, 0x400
    add eax, ebp
    add eax, 8
    mov dword ptr [esp + 0x4c], eax
    mov eax, dword ptr [esp + 0x48]
    mov edx, dword ptr [esp + 0x4c]
    sub eax, edx
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esp + 0x44]
    sub eax, edx
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x48]
    add eax, edx
    xor edi, edi
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [esp + 0x44]
    mov dword ptr [esp + 0x38], edi
    add eax, edx
    {noimm8s} mov ecx, 1
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [esp + 0x8c]
    mov word ptr [_clipsectnum], cx
    mov word ptr [_clipsectorlist], ax
engine_at_eec9:
    mov ebp, dword ptr [esp + 0x38]
    movsx eax, word ptr [_clipsectnum]
    cmp eax, ebp
    {disp32} jle engine_at_f2ce
    movsx edx, word ptr [ebp*2 + _clipsectorlist]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} add eax, OFFSET FLAT:_sector
    xor edx, edx
    mov dx, word ptr [eax]
    mov ax, word ptr [eax + 2]
    {noimm8s} and eax, 0xffff
    lea ebx, [edx + eax]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x60], edx
    shl edx, 5
    mov dword ptr [esp + 0x2c], ebx
    add esi, edx
    {disp32} jmp engine_at_f2b7
engine_at_ef1d:
    movsx eax, word ptr [esi + 8]
    mov edx, dword ptr [esi]
    shl eax, 5
    mov dword ptr [esp + 0x70], edx
    mov edx, dword ptr [esi + 4]
    {noimm8s} add eax, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x6c], edx
    mov edx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    mov edi, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x58], eax
    mov eax, dword ptr [esp + 0x70]
    mov dword ptr [esp + 0x5c], edx
    cmp eax, edi
    jge engine_at_ef57
    cmp edx, edi
    {disp32} jl engine_at_f2ab
engine_at_ef57:
    mov eax, dword ptr [esp + 0x70]
    mov edx, dword ptr [esp + 0x40]
    cmp eax, edx
    jle engine_at_ef6d
    cmp edx, dword ptr [esp + 0x5c]
    {disp32} jl engine_at_f2ab
engine_at_ef6d:
    mov eax, dword ptr [esp + 0x6c]
    mov ecx, dword ptr [esp + 0x24]
    cmp eax, ecx
    jge engine_at_ef83
    cmp ecx, dword ptr [esp + 0x58]
    {disp32} jg engine_at_f2ab
engine_at_ef83:
    mov eax, dword ptr [esp + 0x6c]
    mov ebp, dword ptr [esp + 0x3c]
    cmp eax, ebp
    jle engine_at_ef99
    cmp ebp, dword ptr [esp + 0x58]
    {disp32} jl engine_at_f2ab
engine_at_ef99:
    mov ebp, dword ptr [esp + 0x5c]
    mov eax, dword ptr [esp + 0x58]
    mov ecx, dword ptr [esp + 0x6c]
    mov ebx, dword ptr [esp + 0x70]
    sub eax, ecx
    sub ebp, ebx
    mov dword ptr [esp + 0x50], eax
    mov eax, dword ptr [esp + 4]
    mov edx, ebp
    sub eax, ecx
    imul edx, eax
    mov eax, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0x50]
    sub eax, ebx
    imul eax, ecx
    cmp edx, eax
    {disp32} jl engine_at_f2ab
    test ebp, ebp
    jle engine_at_efe1
    mov eax, dword ptr [esp + 0x24]
    sub eax, dword ptr [esp + 0x6c]
    mov edx, ebp
    jmp engine_at_efed
engine_at_efe1:
    mov eax, dword ptr [esp + 0x3c]
    mov edi, dword ptr [esp + 0x6c]
    mov edx, ebp
    sub eax, edi
engine_at_efed:
    imul edx, eax
    mov dword ptr [esp + 0x68], edx
    mov ebx, dword ptr [esp + 0x50]
    test ebx, ebx
    jle engine_at_f00a
    mov eax, dword ptr [esp + 0x40]
    mov edi, dword ptr [esp + 0x70]
    mov edx, ebx
    sub eax, edi
    jmp engine_at_f016
engine_at_f00a:
    mov eax, dword ptr [esp + 0x20]
    mov ecx, dword ptr [esp + 0x70]
    mov edx, ebx
    sub eax, ecx
engine_at_f016:
    imul edx, eax
    mov dword ptr [esp + 0x64], edx
    mov eax, dword ptr [esp + 0x68]
    cmp eax, dword ptr [esp + 0x64]
    {disp32} jge engine_at_f2ab
    mov di, word ptr [esi + 0xa]
    xor cl, cl
    test di, di
    jge engine_at_f038
    mov cl, 1
engine_at_f038:
    cmp byte ptr [esp + 0x9c], 0
    jne engine_at_f051
    mov ax, word ptr [esi + 0x14]
    xor ah, ah
    and al, 1
    cwde
    test eax, eax
    je engine_at_f051
    mov cl, 1
engine_at_f051:
    xor eax, eax
    mov al, byte ptr [esp + 0x9c]
    cmp eax, 1
    jne engine_at_f06e
    mov ax, word ptr [esi + 0x14]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je engine_at_f06e
    mov cl, 1
engine_at_f06e:
    movsx edx, word ptr [esi + 0xa]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov edi, OFFSET FLAT:_sector
    add eax, edx
    add edi, eax
    cmp word ptr [_editstatus], 0
    {disp32} jne engine_at_f13f
    mov eax, dword ptr [esp + 0x38]
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    movsx eax, word ptr [eax*2 + _clipsectorlist]
    call getflorzofslope_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x28], eax
    movsx eax, word ptr [esi + 0xa]
    call getflorzofslope_
    cmp eax, dword ptr [esp + 0x28]
    jge engine_at_f0e6
    mov dl, byte ptr [edi + 0x1b]
    and dl, 1
    {noimm8s} and edx, 0xff
    jne engine_at_f0e6
    mov edx, dword ptr [esp + 0x98]
    dec edx
    sub eax, edx
    cmp eax, dword ptr [esp]
    jg engine_at_f0e6
    mov cl, 1
engine_at_f0e6:
    test cl, cl
    jne engine_at_f13f
    mov eax, dword ptr [esp + 0x38]
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    movsx eax, word ptr [eax*2 + _clipsectorlist]
    call getceilzofslope_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x28], eax
    movsx eax, word ptr [esi + 0xa]
    call getceilzofslope_
    cmp eax, dword ptr [esp + 0x28]
    jle engine_at_f13f
    mov dl, byte ptr [edi + 0x1a]
    and dl, 1
    {noimm8s} and edx, 0xff
    jne engine_at_f13f
    mov edx, dword ptr [esp + 0x94]
    dec edx
    mov edi, dword ptr [esp]
    add eax, edx
    cmp eax, edi
    jl engine_at_f13f
    mov cl, 1
engine_at_f13f:
    test cl, cl
    {disp32} je engine_at_f25d
    mov eax, dword ptr [esp + 0x34]
    mov edi, dword ptr [esp + 0x90]
    test eax, eax
    jge engine_at_f158
    neg edi
engine_at_f158:
    movsx eax, word ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x6c]
    {noimm8s} add eax, 0x8000
    mov edx, dword ptr [esp + 0x6c]
    mov dword ptr [esp + 0x28], eax
    push eax
    mov eax, dword ptr [esp + 0x74]
    add ecx, edi
    sub eax, edi
    sub edx, edi
    mov ebx, eax
    call addclipline_
    mov ebx, dword ptr [esp + 0x28]
    mov ecx, dword ptr [esp + 0x58]
    mov eax, dword ptr [esp + 0x5c]
    mov edx, dword ptr [esp + 0x58]
    push ebx
    add ecx, edi
    sub eax, edi
    sub edx, edi
    mov ebx, eax
    call addclipline_
    mov ecx, dword ptr [esp + 0x30]
    mov edi, dword ptr [esp + 0x90]
    test ecx, ecx
    jge engine_at_f1af
    neg edi
engine_at_f1af:
    movsx eax, word ptr [esp + 0x60]
    mov edx, dword ptr [esp + 0x6c]
    mov ebx, dword ptr [esp + 0x70]
    {noimm8s} add eax, 0x8000
    sub edx, edi
    sub ebx, edi
    mov dword ptr [esp + 0x28], eax
    push eax
    mov eax, dword ptr [esp + 0x74]
    mov ecx, edx
    add eax, edi
    call addclipline_
    mov edx, dword ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x5c]
    mov eax, dword ptr [esp + 0x5c]
    push edx
    mov edx, dword ptr [esp + 0x5c]
    sub ebx, edi
    sub edx, edi
    add eax, edi
    mov ecx, edx
    call addclipline_
    mov eax, dword ptr [esp + 0x90]
    mov ebx, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x68], eax
    test ebx, ebx
    jle engine_at_f210
    mov ecx, eax
    neg ecx
    mov dword ptr [esp + 0x68], ecx
engine_at_f210:
    mov eax, dword ptr [esp + 0x90]
    mov dword ptr [esp + 0x64], eax
    test ebp, ebp
    jge engine_at_f227
    mov edi, eax
    neg edi
    mov dword ptr [esp + 0x64], edi
engine_at_f227:
    movsx eax, word ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x58]
    mov ebp, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0x5c]
    mov edx, dword ptr [esp + 0x6c]
    {noimm8s} add eax, 0x8000
    add ecx, ebp
    add edx, ebp
    push eax
    mov eax, dword ptr [esp + 0x6c]
    mov ebp, dword ptr [esp + 0x6c]
    add ebx, eax
    mov eax, dword ptr [esp + 0x74]
    add eax, ebp
    call addclipline_
    jmp engine_at_f2ab
engine_at_f25d:
    movsx eax, word ptr [_clipsectnum]
    dec eax
    mov dword ptr [esp + 0x74], eax
    jmp engine_at_f280
engine_at_f26b:
    mov cx, word ptr [esi + 0xa]
    cmp cx, word ptr [eax*2 + _clipsectorlist]
    je engine_at_f288
    lea edx, [eax - 1]
    mov dword ptr [esp + 0x74], edx
engine_at_f280:
    mov eax, dword ptr [esp + 0x74]
    test eax, eax
    jge engine_at_f26b
engine_at_f288:
    cmp dword ptr [esp + 0x74], 0
    jge engine_at_f2ab
    mov ax, word ptr [_clipsectnum]
    movsx edx, ax
    inc eax
    mov word ptr [_clipsectnum], ax
    mov ax, word ptr [esi + 0xa]
    mov word ptr [edx*2 + _clipsectorlist], ax
engine_at_f2ab:
    mov ecx, dword ptr [esp + 0x60]
    inc ecx
    add esi, 0x20
    mov dword ptr [esp + 0x60], ecx
engine_at_f2b7:
    mov eax, dword ptr [esp + 0x60]
    cmp eax, dword ptr [esp + 0x2c]
    {disp32} jl engine_at_ef1d
    inc dword ptr [esp + 0x38]
    {disp32} jmp engine_at_eec9
engine_at_f2ce:
    xor eax, eax
    mov dword ptr [esp + 0x74], eax
    {disp32} jmp engine_at_fc49
engine_at_f2d9:
    movsx eax, word ptr [edx*2 + _clipsectorlist]
    movsx eax, word ptr [eax*2 + _headspritesect]
    {disp32} jmp engine_at_fc35
engine_at_f2ee:
    imul ebp, ebx, 0x2b
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    movsx eax, word ptr [ebp + 0xc]
    mov dword ptr [esp + 0x54], eax
    cmp byte ptr [esp + 0x9c], 0
    jne engine_at_f310
    test byte ptr [esp + 0x54], 1
    jne engine_at_f32d
engine_at_f310:
    xor eax, eax
    mov al, byte ptr [esp + 0x9c]
    cmp eax, 1
    {disp32} jne engine_at_fc29
    test byte ptr [esp + 0x55], 1
    {disp32} je engine_at_fc29
engine_at_f32d:
    {disp8} mov eax, dword ptr [ebp]
    mov dword ptr [esp + 0x70], eax
    mov eax, dword ptr [ebp + 4]
    mov dword ptr [esp + 0x6c], eax
    mov eax, dword ptr [esp + 0x54]
    and eax, 0x30
    cmp eax, 0x10
    jb engine_at_f35b
    {disp32} jbe engine_at_f495
    cmp eax, 0x20
    {disp32} je engine_at_f797
    {disp32} jmp engine_at_fc29
engine_at_f35b:
    test eax, eax
    {disp32} jne engine_at_fc29
    mov eax, dword ptr [esp + 0x70]
    cmp eax, dword ptr [esp + 0x20]
    {disp32} jl engine_at_fc29
    cmp eax, dword ptr [esp + 0x40]
    {disp32} jg engine_at_fc29
    mov eax, dword ptr [esp + 0x6c]
    cmp eax, dword ptr [esp + 0x24]
    {disp32} jl engine_at_fc29
    cmp eax, dword ptr [esp + 0x3c]
    {disp32} jg engine_at_fc29
    movsx eax, word ptr [ebp + 0x15]
    xor ecx, ecx
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov cl, byte ptr [ebp + 0x12]
    imul ecx, eax
    mov al, byte ptr [esp + 0x54]
    shl ecx, 2
    test al, 0x80
    je engine_at_f3bd
    mov eax, ecx
    mov esi, dword ptr [ebp + 8]
    sar eax, 1
    add eax, esi
    jmp engine_at_f3c0
engine_at_f3bd:
    mov eax, dword ptr [ebp + 8]
engine_at_f3c0:
    movsx ebx, word ptr [ebp + 0x15]
    shl ebx, 2
    test byte ptr [ebx + _picanm + 2], 0xff
    je engine_at_f3ef
    mov edx, dword ptr [ebx + _picanm]
    sar edx, 0x10
    xor ebx, ebx
    {noimm8s} and edx, 0xff
    mov bl, byte ptr [ebp + 0x12]
    movsx edx, dl
    imul edx, ebx
    shl edx, 2
    sub eax, edx
engine_at_f3ef:
    mov edi, dword ptr [esp + 0x94]
    mov ebx, eax
    mov edx, dword ptr [esp + 0x98]
    sub ebx, ecx
    add eax, edi
    mov ecx, dword ptr [esp]
    sub ebx, edx
    cmp eax, ecx
    {disp32} jle engine_at_fc29
    cmp ebx, ecx
    {disp32} jge engine_at_fc29
    xor eax, eax
    mov al, byte ptr [ebp + 0x10]
    mov edi, dword ptr [esp + 0x90]
    shl eax, 2
    add edi, eax
    cmp dword ptr [esp + 0x34], 0
    jge engine_at_f432
    neg edi
engine_at_f432:
    movsx eax, word ptr [esp + 0x60]
    mov ecx, dword ptr [esp + 0x6c]
    {noimm8s} add eax, 0xc000
    mov edx, dword ptr [esp + 0x6c]
    push eax
    mov eax, dword ptr [esp + 0x74]
    add ecx, edi
    sub eax, edi
    sub edx, edi
    mov ebx, eax
    call addclipline_
    xor eax, eax
    mov al, byte ptr [ebp + 0x10]
    mov edi, dword ptr [esp + 0x90]
    shl eax, 2
    mov edx, dword ptr [esp + 0x30]
    add edi, eax
    test edx, edx
    jge engine_at_f471
    neg edi
engine_at_f471:
    movsx eax, word ptr [esp + 0x60]
    mov edx, dword ptr [esp + 0x6c]
    mov ebx, dword ptr [esp + 0x70]
    {noimm8s} add eax, 0xc000
    sub edx, edi
    sub ebx, edi
    push eax
    mov eax, dword ptr [esp + 0x74]
    mov ecx, edx
    add eax, edi
    {disp32} jmp engine_at_fc24
engine_at_f495:
    movsx ecx, word ptr [ebp + 0x15]
    xor edx, edx
    movsx ecx, word ptr [ecx*2 + _tilesizy]
    mov dl, byte ptr [ebp + 0x12]
    imul ecx, edx
    mov al, byte ptr [esp + 0x54]
    shl ecx, 2
    test al, 0x80
    je engine_at_f4bf
    mov eax, ecx
    mov edi, dword ptr [ebp + 8]
    sar eax, 1
    add eax, edi
    jmp engine_at_f4c2
engine_at_f4bf:
    mov eax, dword ptr [ebp + 8]
engine_at_f4c2:
    movsx edx, word ptr [ebp + 0x15]
    shl edx, 2
    test byte ptr [edx + _picanm + 2], 0xff
    je engine_at_f4f1
    mov edx, dword ptr [edx + _picanm]
    sar edx, 0x10
    {noimm8s} and edx, 0xff
    movsx ebx, dl
    xor edx, edx
    mov dl, byte ptr [ebp + 0x12]
    imul edx, ebx
    shl edx, 2
    sub eax, edx
engine_at_f4f1:
    mov edx, dword ptr [esp + 0x94]
    mov ebx, eax
    mov esi, dword ptr [esp]
    sub ebx, ecx
    mov ecx, dword ptr [esp + 0x98]
    add eax, edx
    sub ebx, ecx
    cmp eax, esi
    {disp32} jle engine_at_fc29
    cmp ebx, esi
    {disp32} jge engine_at_fc29
    movsx ebx, word ptr [ebp + 0x15]
    mov eax, dword ptr [ebx*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    movsx edx, al
    movsx eax, byte ptr [ebp + 0x13]
    add eax, edx
    mov edx, dword ptr [esp + 0x54]
    and edx, 4
    test edx, edx
    jle engine_at_f543
    neg eax
engine_at_f543:
    movsx ecx, word ptr [ebp + 0x17]
    mov edx, ecx
    {noimm8s} and edx, 0x7ff
    movzx esi, byte ptr [ebp + 0x11]
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, esi
    mov dword ptr [esp + 0x68], edx
    lea edx, [ecx + 0x600]
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, esi
    movsx esi, word ptr [ebx*2 + _tilesizx]
    mov ecx, esi
    sar ecx, 1
    add ecx, eax
    mov eax, dword ptr [esp + 0x68]
    mov ebx, ecx
    mov dword ptr [esp + 0x64], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x70]
    mov ebx, esi
    sub edx, eax
    mov eax, dword ptr [esp + 0x68]
    mov dword ptr [esp + 0x70], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x70]
    mov ebx, ecx
    add edx, eax
    mov eax, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x5c], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x6c]
    mov ecx, dword ptr [esp + 0x4c]
    sub ebx, eax
    mov eax, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x6c], ebx
    mov ebx, esi
    mov edi, dword ptr [esp + 0x5c]
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x6c]
    push ecx
    add edx, eax
    mov ebx, dword ptr [esp + 0x74]
    push edx
    mov ecx, dword ptr [esp + 0x74]
    mov eax, dword ptr [esp + 0x50]
    push edi
    mov dword ptr [esp + 0x64], edx
    mov edx, dword ptr [esp + 0x50]
    call clipinsideboxline_
    test eax, eax
    {disp32} je engine_at_fc29
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} add eax, 0x300
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp + 0x90]
    cwde
    imul ebx
    shrd eax, edx, 0xe
    mov ecx, eax
    mov dword ptr [esp + 0x68], eax
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} add eax, 0x100
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov esi, dword ptr [esp + 4]
    cwde
    mov ebp, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [esp + 0x70]
    mov edx, dword ptr [esp + 0x58]
    sub ebx, ebp
    sub edx, esi
    mov esi, ebx
    imul esi, edx
    mov ebx, edi
    sub ebx, ebp
    mov ebp, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0x6c]
    sub edx, ebp
    imul edx, ebx
    mov dword ptr [esp + 0x64], eax
    cmp esi, edx
    jl engine_at_f6a7
    movsx edx, word ptr [esp + 0x60]
    mov esi, dword ptr [esp + 0x6c]
    lea ebx, [edi + eax]
    {noimm8s} add edx, 0xc000
    add esi, eax
    push edx
    mov edx, dword ptr [esp + 0x5c]
    mov eax, dword ptr [esp + 0x74]
    sub edx, ecx
    add eax, ecx
    jmp engine_at_f6d4
engine_at_f6a7:
    test byte ptr [esp + 0x54], 0x40
    {disp32} jne engine_at_fc29
    movsx edx, word ptr [esp + 0x60]
    mov ebx, dword ptr [esp + 0x70]
    mov esi, dword ptr [esp + 0x58]
    {noimm8s} add edx, 0xc000
    sub ebx, eax
    sub esi, eax
    push edx
    mov edx, dword ptr [esp + 0x70]
    mov eax, edi
    add edx, ecx
    sub eax, ecx
engine_at_f6d4:
    mov ecx, edx
    mov edx, esi
    call addclipline_
    mov edx, dword ptr [esp + 0x5c]
    mov eax, dword ptr [esp + 0x70]
    mov ebx, dword ptr [esp + 0x70]
    sub edx, eax
    mov eax, dword ptr [esp + 8]
    sub eax, ebx
    mov ebx, edx
    imul ebx, eax
    mov ecx, dword ptr [esp + 0x6c]
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 0x58]
    sub edx, ecx
    sub eax, ecx
    imul eax, edx
    add eax, ebx
    test eax, eax
    jge engine_at_f73b
    movsx eax, word ptr [esp + 0x60]
    mov edi, dword ptr [esp + 0x64]
    mov ebx, dword ptr [esp + 0x70]
    mov ebp, dword ptr [esp + 0x68]
    mov edx, dword ptr [esp + 0x6c]
    {noimm8s} add eax, 0xc000
    add ecx, edi
    add ebx, ebp
    push eax
    mov eax, dword ptr [esp + 0x74]
    add edx, ebp
    sub eax, edi
    {disp32} jmp engine_at_fc24
engine_at_f73b:
    mov edx, dword ptr [esp + 0x70]
    mov edi, dword ptr [esp + 0x5c]
    mov eax, dword ptr [esp + 8]
    sub edx, edi
    sub eax, edi
    imul eax, edx
    mov ebx, ecx
    mov edx, dword ptr [esp + 0x58]
    mov ecx, dword ptr [esp + 0x58]
    sub ebx, edx
    mov edx, dword ptr [esp + 4]
    sub edx, ecx
    imul edx, ebx
    add eax, edx
    test eax, eax
    {disp32} jge engine_at_fc29
    movsx eax, word ptr [esp + 0x60]
    mov esi, dword ptr [esp + 0x64]
    mov edx, dword ptr [esp + 0x58]
    mov ebx, edi
    mov edi, dword ptr [esp + 0x68]
    {noimm8s} add eax, 0xc000
    sub ecx, esi
    push eax
    sub ebx, edi
    mov eax, dword ptr [esp + 0x60]
    sub edx, edi
    add eax, esi
    {disp32} jmp engine_at_fc24
engine_at_f797:
    mov edi, dword ptr [esp + 0x94]
    mov edx, dword ptr [esp + 0x98]
    mov ecx, dword ptr [esp]
    mov eax, dword ptr [ebp + 8]
    mov ebx, dword ptr [ebp + 8]
    add eax, edi
    sub ebx, edx
    cmp eax, ecx
    {disp32} jle engine_at_fc29
    cmp ebx, ecx
    {disp32} jge engine_at_fc29
    mov bl, byte ptr [esp + 0x54]
    test bl, 0x40
    je engine_at_f7ec
    cmp ecx, dword ptr [ebp + 8]
    setg al
    mov edx, eax
    {noimm8s} and edx, 0xff
    test bl, 8
    sete al
    {noimm8s} and eax, 0xff
    cmp edx, eax
    {disp32} je engine_at_fc29
engine_at_f7ec:
    movsx ebx, word ptr [ebp + 0x15]
    mov eax, dword ptr [ebx*4 + _picanm]
    movsx ecx, byte ptr [ebp + 0x13]
    sar eax, 8
    mov edx, dword ptr [ebx*4 + _picanm]
    {noimm8s} and eax, 0xff
    sar edx, 0x10
    movsx eax, al
    {noimm8s} and edx, 0xff
    add eax, ecx
    movsx ecx, dl
    movsx edx, byte ptr [ebp + 0x14]
    add edx, ecx
    mov ecx, dword ptr [esp + 0x54]
    and ecx, 4
    test ecx, ecx
    jle engine_at_f82e
    neg eax
engine_at_f82e:
    mov ecx, dword ptr [esp + 0x54]
    and ecx, 8
    test ecx, ecx
    jle engine_at_f83b
    neg edx
engine_at_f83b:
    movsx ecx, word ptr [ebp + 0x17]
    lea esi, [ecx + 0x200]
    movsx ecx, word ptr [ecx*2 + _sintable]
    mov dword ptr [esp + 0x10], ecx
    movsx ecx, word ptr [ebx*2 + _tilesizx]
    movsx ebx, word ptr [ebx*2 + _tilesizy]
    mov dword ptr [esp + 0x18], ebx
    xor ebx, ebx
    mov bl, byte ptr [ebp + 0x12]
    mov dword ptr [esp + 0x1c], ecx
    mov dword ptr [esp + 0xc], ebx
    mov ebx, dword ptr [esp + 0x1c]
    xor ecx, ecx
    sar ebx, 1
    mov cl, byte ptr [ebp + 0x11]
    add eax, ebx
    imul eax, ecx
    mov dword ptr [esp + 0x68], eax
    mov eax, dword ptr [esp + 0x18]
    sar eax, 1
    add eax, edx
    mov edx, dword ptr [esp + 0xc]
    imul edx, eax
    {noimm8s} and esi, 0x7ff
    movsx esi, word ptr [esi*2 + _sintable]
    mov dword ptr [esp + 0x14], esi
    mov ebx, dword ptr [esp + 0x68]
    mov eax, dword ptr [esp + 0x10]
    mov edi, edx
    mov dword ptr [esp + 0x64], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x70]
    mov esi, dword ptr [esp + 0x14]
    mov edi, dword ptr [esp + 0x68]
    mov ebx, dword ptr [esp + 0x64]
    neg esi
    add edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_rxi], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x1c]
    imul ebx, ecx
    mov edx, dword ptr [esp + 0x6c]
    add edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_ryi], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_rxi]
    sub edx, eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [_rxi + 4], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ryi]
    add eax, edx
    mov ebx, dword ptr [esp + 0x18]
    mov dword ptr [_ryi + 4], eax
    imul ebx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x14]
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    mov eax, dword ptr [_rxi + 4]
    neg ecx
    add eax, ecx
    mov dword ptr [_rxi + 8], eax
    mov eax, dword ptr [_rxi]
    add ecx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [_rxi + 12], ecx
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    mov eax, dword ptr [_ryi + 4]
    neg ecx
    add eax, ecx
    mov dword ptr [_ryi + 8], eax
    mov eax, dword ptr [_ryi]
    add eax, ecx
    mov dword ptr [_ryi + 12], eax
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} add eax, 0x100
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp + 0x90]
    cwde
    imul ebx
    shrd eax, edx, 0xe
    mov edi, eax
    mov dword ptr [esp + 0x68], eax
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} sub eax, 0x100
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    cwde
    mov ecx, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [_ryi + 4]
    mov esi, eax
    mov dword ptr [esp + 0x64], eax
    mov eax, dword ptr [_rxi]
    sub edx, ebx
    sub eax, ecx
    imul edx, eax
    mov eax, dword ptr [_rxi + 4]
    mov ebx, dword ptr [_ryi]
    sub eax, ecx
    mov ecx, dword ptr [esp + 4]
    sub ebx, ecx
    imul eax, ebx
    cmp edx, eax
    jge engine_at_fa6c
    mov ecx, dword ptr [esp + 0x4c]
    push ecx
    mov ebp, dword ptr [_ryi]
    mov edx, dword ptr [esp + 0x48]
    push ebp
    mov eax, dword ptr [_rxi]
    mov ebx, dword ptr [_rxi + 4]
    push eax
    mov ecx, dword ptr [_ryi + 4]
    mov eax, dword ptr [esp + 0x54]
    call clipinsideboxline_
    test eax, eax
    {disp32} je engine_at_faf8
    movsx eax, word ptr [esp + 0x60]
    mov ecx, dword ptr [_ryi]
    mov ebx, dword ptr [_rxi]
    mov edx, dword ptr [_ryi + 4]
    {noimm8s} add eax, 0xc000
    add ecx, esi
    add ebx, edi
    push eax
    mov eax, dword ptr [_rxi + 4]
    add edx, edi
    sub eax, esi
    {disp32} jmp engine_at_faf3
engine_at_fa6c:
    mov ebp, dword ptr [esp + 8]
    mov ebx, dword ptr [_rxi + 8]
    mov edx, dword ptr [_ryi + 12]
    sub ebx, ebp
    sub edx, ecx
    imul ebx, edx
    mov eax, dword ptr [_ryi + 8]
    mov edx, dword ptr [_rxi + 12]
    sub eax, ecx
    sub edx, ebp
    imul eax, edx
    cmp ebx, eax
    jge engine_at_faf8
    mov eax, dword ptr [esp + 0x4c]
    push eax
    mov edx, dword ptr [_ryi + 8]
    mov ebx, dword ptr [_rxi + 8]
    push edx
    mov ecx, dword ptr [_ryi + 12]
    mov eax, dword ptr [esp + 0x50]
    push ebx
    mov edx, dword ptr [esp + 0x50]
    mov ebx, dword ptr [_rxi + 12]
    call clipinsideboxline_
    test eax, eax
    je engine_at_faf8
    movsx eax, word ptr [esp + 0x60]
    mov ecx, dword ptr [_ryi + 8]
    mov ebx, dword ptr [_rxi + 8]
    mov edx, dword ptr [_ryi + 12]
    {noimm8s} add eax, 0xc000
    sub ecx, esi
    sub ebx, edi
    push eax
    mov eax, dword ptr [_rxi + 12]
    sub edx, edi
    add eax, esi
engine_at_faf3:
    call addclipline_
engine_at_faf8:
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 4]
    mov edx, dword ptr [_rxi + 4]
    mov eax, dword ptr [_ryi + 8]
    sub edx, ebx
    sub eax, ecx
    imul edx, eax
    mov esi, dword ptr [esp + 8]
    mov ebx, dword ptr [_rxi + 8]
    mov eax, dword ptr [_ryi + 4]
    sub ebx, esi
    sub eax, ecx
    imul eax, ebx
    cmp edx, eax
    jge engine_at_fb97
    mov eax, dword ptr [esp + 0x4c]
    push eax
    mov edx, dword ptr [_ryi + 4]
    mov ebx, dword ptr [_rxi + 4]
    push edx
    mov ecx, dword ptr [_ryi + 8]
    mov eax, dword ptr [esp + 0x50]
    push ebx
    mov edx, dword ptr [esp + 0x50]
    mov ebx, dword ptr [_rxi + 8]
    call clipinsideboxline_
    test eax, eax
    {disp32} je engine_at_fc29
    movsx eax, word ptr [esp + 0x60]
    mov esi, dword ptr [esp + 0x68]
    mov edi, dword ptr [esp + 0x64]
    mov ecx, dword ptr [_ryi + 4]
    mov ebx, dword ptr [_rxi + 4]
    mov edx, dword ptr [_ryi + 8]
    {noimm8s} add eax, 0xc000
    add ecx, esi
    sub ebx, edi
    push eax
    mov eax, dword ptr [_rxi + 8]
    sub edx, edi
    sub eax, esi
    {disp32} jmp engine_at_fc24
engine_at_fb97:
    mov ebx, dword ptr [_rxi + 12]
    mov eax, dword ptr [_ryi]
    sub ebx, esi
    sub eax, ecx
    imul ebx, eax
    mov edx, dword ptr [_rxi]
    mov eax, dword ptr [_ryi + 12]
    sub edx, esi
    sub eax, ecx
    imul eax, edx
    cmp ebx, eax
    jge engine_at_fc29
    mov edi, dword ptr [esp + 0x4c]
    push edi
    mov ebp, dword ptr [_ryi + 12]
    mov edx, dword ptr [esp + 0x48]
    push ebp
    mov eax, dword ptr [_rxi + 12]
    mov ecx, dword ptr [_ryi]
    push eax
    mov ebx, dword ptr [_rxi]
    mov eax, dword ptr [esp + 0x54]
    call clipinsideboxline_
    test eax, eax
    je engine_at_fc29
    movsx eax, word ptr [esp + 0x60]
    mov edx, dword ptr [esp + 0x68]
    mov esi, dword ptr [esp + 0x64]
    mov ebp, dword ptr [esp + 0x68]
    mov ecx, dword ptr [_ryi + 12]
    mov ebx, dword ptr [_rxi + 12]
    {noimm8s} add eax, 0xc000
    sub ecx, edx
    add ebx, esi
    mov edx, dword ptr [_ryi]
    push eax
    mov eax, dword ptr [_rxi]
    add edx, esi
    add eax, ebp
engine_at_fc24:
    call addclipline_
engine_at_fc29:
    mov eax, dword ptr [esp + 0x60]
    movsx eax, word ptr [eax*2 + _nextspritesect]
engine_at_fc35:
    mov dword ptr [esp + 0x60], eax
    mov ebx, dword ptr [esp + 0x60]
    test ebx, ebx
    {disp32} jge engine_at_f2ee
    inc dword ptr [esp + 0x74]
engine_at_fc49:
    mov edx, dword ptr [esp + 0x74]
    movsx eax, word ptr [_clipsectnum]
    cmp eax, edx
    {disp32} jg engine_at_f2d9
engine_at_fc5c:
    add esp, 0x78
    {disp32} jmp engine_at_edd5
addclipline_:
    push esi
    push edi
    mov esi, eax
    mov edi, edx
    movsx edx, word ptr [_clipnum]
    mov dword ptr [edx*4 + _clipx1], eax
    mov dword ptr [edx*4 + _clipy1], edi
    mov dword ptr [edx*4 + _clipx2], ebx
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edx*4 + _clipy2], ecx
    mov word ptr [edx*2 + _clipobjectval], ax
    inc word ptr [_clipnum]
    pop edi
    pop esi
    {noimm8s} ret 4
keepaway_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov ecx, eax
    movsx ebx, bx
    mov eax, dword ptr [ebx*4 + _clipx1]
    mov edi, dword ptr [ebx*4 + _clipx2]
    mov dword ptr [esp + 8], eax
    sub edi, eax
    mov eax, dword ptr [ebx*4 + _clipy1]
    mov dword ptr [esp + 0xc], eax
    mov ebp, dword ptr [esp + 0xc]
    mov eax, dword ptr [ebx*4 + _clipy2]
    sub eax, ebp
    mov ebx, eax
    neg ebx
    mov dword ptr [esp + 0x10], eax
    add ebx, ebx
    sbb eax, eax
    cmp eax, ebx
    adc eax, 0
    mov ebx, edi
    mov dword ptr [esp], eax
    add ebx, ebx
    sbb eax, eax
    cmp eax, ebx
    adc eax, 0
    mov dword ptr [esp + 4], eax
    mov eax, edi
    test eax, eax
    jns engine_at_fd08
    neg eax
engine_at_fd08:
    mov ebx, eax
    mov eax, dword ptr [esp + 0x10]
    test eax, eax
    jns engine_at_fd14
    neg eax
engine_at_fd14:
    cmp ebx, eax
    setle al
engine_at_fd19:
    mov esi, dword ptr [esp + 0xc]
    mov ebx, dword ptr [edx]
    sub ebx, esi
    imul ebx, edi
    mov ebp, dword ptr [esp + 8]
    mov esi, dword ptr [ecx]
    sub esi, ebp
    imul esi, dword ptr [esp + 0x10]
    cmp ebx, esi
    {disp32} jg engine_at_363e
    test al, al
    jne engine_at_fd44
    mov ebx, dword ptr [esp]
    add dword ptr [ecx], ebx
    jmp engine_at_fd4a
engine_at_fd44:
    mov ebx, dword ptr [esp + 4]
    add dword ptr [edx], ebx
engine_at_fd4a:
    xor al, 1
    jmp engine_at_fd19
raytrace_:
    push esi
    push edi
    push ebp
    sub esp, 0x24
    push eax
    push edx
    push ebx
    push ecx
    movsx eax, word ptr [_clipnum]
    {noimm8s} mov edx, 0xffffffff
    dec eax
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x14], eax
    {disp32} jmp engine_at_ff3f
engine_at_fd72:
    mov edx, dword ptr [ebx*4 + _clipx1]
    mov eax, ebx
    mov dword ptr [esp + 0x28], edx
    mov edx, dword ptr [ebx*4 + _clipx2]
    mov ecx, dword ptr [esp + 0x28]
    mov ebx, edx
    sub ebx, ecx
    mov dword ptr [esp + 0x24], ebx
    mov ebx, dword ptr [eax*4 + _clipy1]
    mov dword ptr [esp + 0x2c], ebx
    mov eax, dword ptr [eax*4 + _clipy2]
    mov esi, dword ptr [esp + 0x2c]
    mov ebx, eax
    sub ebx, esi
    mov dword ptr [esp + 0x1c], ebx
    mov ebx, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0x24]
    sub ebx, esi
    imul ebx, ebp
    mov esi, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x1c]
    sub esi, ecx
    imul esi, edi
    sub ebx, esi
    mov esi, ebx
    test ebx, ebx
    {disp32} jle engine_at_ff3b
    mov ebx, dword ptr [esp]
    mov ebp, dword ptr [esp + 0x2c]
    mov ebx, dword ptr [ebx]
    mov ecx, dword ptr [esp + 0x24]
    sub ebx, ebp
    imul ebx, ecx
    mov edi, dword ptr [esp + 4]
    mov edi, dword ptr [edi]
    sub edi, dword ptr [esp + 0x28]
    imul edi, dword ptr [esp + 0x1c]
    cmp ebx, edi
    {disp32} jg engine_at_ff3b
    mov ebx, dword ptr [esp + 4]
    mov edi, dword ptr [esp + 0xc]
    mov ebx, dword ptr [ebx]
    sub ebx, edi
    mov dword ptr [esp + 0x18], ebx
    mov ebx, dword ptr [esp]
    mov ebp, dword ptr [esp + 8]
    mov ebx, dword ptr [ebx]
    sub ebx, ebp
    mov dword ptr [esp + 0x20], ebx
    mov ebx, dword ptr [esp + 0x2c]
    mov edi, dword ptr [esp + 0x18]
    sub ebx, ebp
    imul edi, ebx
    mov ebp, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x28]
    mov ecx, dword ptr [esp + 0x20]
    sub ebx, ebp
    imul ebx, ecx
    cmp edi, ebx
    {disp32} jg engine_at_ff3b
    mov edi, dword ptr [esp + 8]
    mov ebp, dword ptr [esp + 0x18]
    sub eax, edi
    imul eax, ebp
    sub edx, dword ptr [esp + 0xc]
    imul edx, ecx
    cmp eax, edx
    {disp32} jle engine_at_ff3b
    mov eax, dword ptr [esp + 0x24]
    imul eax, ecx
    mov edi, ebp
    imul edi, dword ptr [esp + 0x1c]
    sub edi, eax
    {disp32} je engine_at_ff3b
    {noimm8s} mov ebp, 0x100
engine_at_fe7b:
    dec ebp
    test ebp, ebp
    jge engine_at_fe9c
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp]
    mov eax, dword ptr [esp + 8]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x14]
    {disp32} jmp engine_at_ff4f
engine_at_fe9c:
    mov eax, dword ptr [esp + 0x18]
    mov ecx, edi
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0xc]
    add edx, eax
    mov eax, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x30], edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 8]
    add edx, eax
    mov ebx, dword ptr [esp + 0x2c]
    mov eax, edx
    mov ecx, dword ptr [esp + 0x24]
    sub eax, ebx
    imul eax, ecx
    mov ebx, dword ptr [esp + 0x30]
    sub ebx, dword ptr [esp + 0x28]
    imul ebx, dword ptr [esp + 0x1c]
    dec esi
    cmp eax, ebx
    jle engine_at_fe7b
    mov eax, dword ptr [esp + 0xc]
    sub eax, dword ptr [esp + 0x30]
    test eax, eax
    jns engine_at_feef
    neg eax
engine_at_feef:
    mov ebx, eax
    mov eax, dword ptr [esp + 8]
    sub eax, edx
    test eax, eax
    jns engine_at_fefd
    neg eax
engine_at_fefd:
    lea esi, [ebx + eax]
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 0xc]
    sub eax, dword ptr [ebx]
    test eax, eax
    jns engine_at_ff10
    neg eax
engine_at_ff10:
    mov edi, dword ptr [esp]
    mov ebx, eax
    mov eax, dword ptr [esp + 8]
    sub eax, dword ptr [edi]
    test eax, eax
    jns engine_at_ff21
    neg eax
engine_at_ff21:
    add eax, ebx
    cmp esi, eax
    jge engine_at_ff3b
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [ebx], eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [edi], edx
    mov dword ptr [esp + 0x10], eax
engine_at_ff3b:
    dec dword ptr [esp + 0x14]
engine_at_ff3f:
    mov ebx, dword ptr [esp + 0x14]
    test ebx, ebx
    {disp32} jge engine_at_fd72
    mov eax, dword ptr [esp + 0x10]
engine_at_ff4f:
    add esp, 0x34
    pop ebp
    pop edi
    pop esi
    ret
pushmove_:
    push esi
    push edi
    push ebp
    sub esp, 0x34
    mov esi, eax
    mov edi, edx
    mov dword ptr [esp + 0x10], ebx
    mov dword ptr [esp + 8], ecx
    cmp word ptr [ecx], 0
    jge engine_at_ff78
    {noimm8s} mov ecx, 0xffffffff
    {disp32} jmp engine_at_1028a
engine_at_ff78:
    {noimm8s} mov edx, 0x20
    {noimm8s} mov ebx, 1
    mov dword ptr [esp + 0x18], edx
    mov dword ptr [esp + 4], ebx
engine_at_ff8a:
    mov eax, dword ptr [esp + 8]
    xor ecx, ecx
    xor ebx, ebx
    mov dword ptr [esp + 0xc], ecx
    mov dword ptr [esp + 0x28], ebx
    mov ax, word ptr [eax]
    {noimm8s} mov ecx, 1
    mov word ptr [_clipsectorlist], ax
    mov word ptr [_clipsectnum], cx
engine_at_ffaf:
    movsx eax, word ptr [esp + 0x28]
    movsx edx, word ptr [eax*2 + _clipsectorlist]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov ebp, dword ptr [esp + 4]
    {noimm8s} add eax, OFFSET FLAT:_sector
    test ebp, ebp
    jle engine_at_ffe4
    mov dx, word ptr [eax]
    mov ax, word ptr [eax + 2]
    add eax, edx
    mov dword ptr [esp + 0x2c], eax
    jmp engine_at_fff1
engine_at_ffe4:
    mov dx, word ptr [eax]
    mov bx, word ptr [eax + 2]
    mov dword ptr [esp + 0x2c], edx
    add edx, ebx
engine_at_fff1:
    movsx eax, dx
    mov ebp, eax
    shl ebp, 5
    mov dword ptr [esp + 0x24], eax
    {noimm8s} add ebp, OFFSET FLAT:_wall
    {disp32} jmp engine_at_1024c
engine_at_10008:
    mov ecx, dword ptr [esp + 0x44]
    movsx ebx, word ptr [esp + 0x24]
    mov edx, dword ptr [edi]
    mov eax, dword ptr [esi]
    sub ecx, 4
    call clipinsidebox_
    cmp eax, 1
    {disp32} jne engine_at_10239
    mov bx, word ptr [ebp + 0xa]
    xor ecx, ecx
    test bx, bx
    jge engine_at_10033
    mov ecx, eax
engine_at_10033:
    cmp byte ptr [esp + 0x50], 0
    jne engine_at_1004c
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 1
    cwde
    test eax, eax
    je engine_at_1004c
    {noimm8s} mov ecx, 1
engine_at_1004c:
    xor eax, eax
    mov al, byte ptr [esp + 0x50]
    cmp eax, 1
    jne engine_at_10069
    mov ax, word ptr [ebp + 0x14]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je engine_at_10069
    {noimm8s} mov ecx, 1
engine_at_10069:
    test ecx, ecx
    {disp32} jne engine_at_1013a
    movsx edx, word ptr [ebp + 0xa]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov eax, dword ptr [esi]
    mov ebx, dword ptr [edi]
    mov dword ptr [esp], eax
    movsx eax, word ptr [esp + 0x28]
    mov dword ptr [esp + 0x14], edx
    movsx eax, word ptr [eax*2 + _clipsectorlist]
    mov edx, dword ptr [esp]
    call getflorzofslope_
    mov dword ptr [esp], eax
    mov ebx, dword ptr [edi]
    movsx eax, word ptr [ebp + 0xa]
    mov edx, dword ptr [esi]
    call getflorzofslope_
    cmp eax, dword ptr [esp]
    jge engine_at_100e3
    mov edx, dword ptr [esp + 0x14]
    mov dl, byte ptr [edx + 0x1b]
    and dl, 1
    {noimm8s} and edx, 0xff
    jne engine_at_100e3
    mov edx, dword ptr [esp + 0x4c]
    dec edx
    sub eax, edx
    mov edx, dword ptr [esp + 0x10]
    cmp eax, dword ptr [edx]
    jg engine_at_100e3
    {noimm8s} mov ecx, 1
engine_at_100e3:
    mov eax, dword ptr [esi]
    mov ebx, dword ptr [edi]
    mov dword ptr [esp], eax
    movsx eax, word ptr [esp + 0x28]
    mov edx, dword ptr [esp]
    movsx eax, word ptr [eax*2 + _clipsectorlist]
    call getceilzofslope_
    mov dword ptr [esp], eax
    mov ebx, dword ptr [edi]
    movsx eax, word ptr [ebp + 0xa]
    mov edx, dword ptr [esi]
    call getceilzofslope_
    cmp eax, dword ptr [esp]
    jle engine_at_1013a
    mov edx, dword ptr [esp + 0x14]
    mov dl, byte ptr [edx + 0x1a]
    and dl, 1
    {noimm8s} and edx, 0xff
    jne engine_at_1013a
    mov edx, dword ptr [esp + 0x48]
    dec edx
    add eax, edx
    mov edx, dword ptr [esp + 0x10]
    cmp eax, dword ptr [edx]
    jl engine_at_1013a
    {noimm8s} mov ecx, 1
engine_at_1013a:
    test ecx, ecx
    {disp32} je engine_at_101fb
    movsx eax, word ptr [ebp + 8]
    mov ecx, dword ptr [ebp + 4]
    shl eax, 5
    {disp8} mov ebx, dword ptr [ebp]
    mov edx, dword ptr [eax + _wall + 4]
    mov eax, dword ptr [eax + _wall]
    sub edx, ecx
    sub eax, ebx
    call getangle_
    lea edx, [eax + 0x400]
    {noimm8s} and edx, 0x7ff
    {noimm8s} add eax, 0x200
    movsx edx, word ptr [edx*2 + _sintable]
    {noimm8s} and eax, 0x7ff
    sar edx, 0xb
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0x1c], edx
    sar eax, 0xb
    mov dl, 0x10
    mov dword ptr [esp + 0x20], eax
    mov byte ptr [esp + 0x30], dl
engine_at_1019e:
    mov eax, dword ptr [esp + 0x1c]
    add dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x20]
    add dword ptr [edi], eax
    mov dh, byte ptr [esp + 0x30]
    dec dh
    mov byte ptr [esp + 0x30], dh
    je engine_at_101cf
    mov ecx, dword ptr [esp + 0x44]
    movsx ebx, word ptr [esp + 0x24]
    mov edx, dword ptr [edi]
    mov eax, dword ptr [esi]
    sub ecx, 4
    call clipinsidebox_
    test eax, eax
    jne engine_at_1019e
engine_at_101cf:
    mov ecx, dword ptr [esp + 0x18]
    {noimm8s} mov ebx, 0xffffffff
    dec ecx
    mov dword ptr [esp + 0xc], ebx
    mov dword ptr [esp + 0x18], ecx
    test ecx, ecx
    jg engine_at_101ec
    mov ecx, ebx
    {disp32} jmp engine_at_1028a
engine_at_101ec:
    mov ebx, dword ptr [esp + 8]
    mov edx, dword ptr [edi]
    mov eax, dword ptr [esi]
    call updatesector_
    jmp engine_at_10239
engine_at_101fb:
    movsx ecx, word ptr [_clipsectnum]
    jmp engine_at_10212
engine_at_10204:
    mov dx, word ptr [ebp + 0xa]
    cmp dx, word ptr [ecx*2 + _clipsectorlist]
    je engine_at_10217
engine_at_10212:
    dec ecx
    test ecx, ecx
    jge engine_at_10204
engine_at_10217:
    test ecx, ecx
    jge engine_at_10239
    mov dx, word ptr [_clipsectnum]
    movsx eax, dx
    inc edx
    mov word ptr [_clipsectnum], dx
    mov dx, word ptr [ebp + 0xa]
    mov word ptr [eax*2 + _clipsectorlist], dx
engine_at_10239:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 0x24]
    add edx, eax
    shl eax, 5
    mov dword ptr [esp + 0x24], edx
    add ebp, eax
engine_at_1024c:
    movsx eax, word ptr [esp + 0x2c]
    cmp eax, dword ptr [esp + 0x24]
    {disp32} jne engine_at_10008
    mov ecx, dword ptr [esp + 0x28]
    inc ecx
    mov dx, word ptr [_clipsectnum]
    mov dword ptr [esp + 0x28], ecx
    cmp cx, dx
    {disp32} jl engine_at_ffaf
    mov ebx, dword ptr [esp + 4]
    neg ebx
    mov ecx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 4], ebx
    test ecx, ecx
    {disp32} jne engine_at_ff8a
engine_at_1028a:
    mov eax, ecx
    add esp, 0x34
    {disp32} jmp engine_at_8458
updatesector_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov esi, eax
    mov edi, edx
    mov dword ptr [esp], ebx
    movsx ebx, word ptr [ebx]
    call inside_
    cmp eax, 1
    {disp32} je engine_at_10354
    mov eax, dword ptr [esp]
    mov dx, word ptr [eax]
    test dx, dx
    {disp32} jl engine_at_1032d
    cmp dx, word ptr [_numsectors]
    jge engine_at_1032d
    movsx ebx, dx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    movzx ebp, word ptr [ebx + eax*4 + _sector]
    shl ebp, 5
    mov ax, word ptr [ebx + eax*4 + _sector + 2]
    {noimm8s} add ebp, OFFSET FLAT:_wall
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 4], eax
    jmp engine_at_10326
engine_at_102f9:
    movsx ecx, word ptr [ebp + 0xa]
    test ecx, ecx
    jl engine_at_1031a
    movsx ebx, cx
    mov edx, edi
    mov eax, esi
    call inside_
    cmp eax, 1
    jne engine_at_1031a
engine_at_10312:
    mov eax, dword ptr [esp]
    mov word ptr [eax], cx
    jmp engine_at_10354
engine_at_1031a:
    mov ebx, dword ptr [esp + 4]
    dec ebx
    add ebp, 0x20
    mov dword ptr [esp + 4], ebx
engine_at_10326:
    cmp dword ptr [esp + 4], 0
    jg engine_at_102f9
engine_at_1032d:
    movsx ecx, word ptr [_numsectors]
    jmp engine_at_10347
engine_at_10336:
    movsx ebx, cx
    mov edx, edi
    mov eax, esi
    call inside_
    cmp eax, 1
    je engine_at_10312
engine_at_10347:
    dec ecx
    test ecx, ecx
    jge engine_at_10336
    mov eax, dword ptr [esp]
    {noimm8s} mov word ptr [eax], 0xffff
engine_at_10354:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
rotatepoint_:
    push esi
    push edi
    push ebp
    sub esp, 4
    push eax
    push edx
    mov ebp, ebx
    movsx esi, word ptr [esp + 0x1c]
    lea eax, [esi + 0xa00]
    {noimm8s} and eax, 0x7ff
    mov edx, dword ptr [esp + 4]
    mov ebx, dword ptr [esp]
    movsx eax, word ptr [eax*2 + _sintable]
    sub ebp, edx
    mov dword ptr [esp + 8], eax
    lea eax, [esi + 0x800]
    sub ecx, ebx
    {noimm8s} and eax, 0x7ff
    mov ebx, dword ptr [esp + 8]
    mov esi, ecx
    movsx eax, word ptr [eax*2 + _sintable]
    neg esi
    mov edi, eax
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    mov esi, dword ptr [esp + 4]
    add esi, eax
    mov eax, dword ptr [esp + 0x20]
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [eax], esi
    mov esi, ebp
    mov eax, ecx
    mov ecx, dword ptr [esp]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xe
    add ecx, eax
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [eax], ecx
    {disp32} jmp engine_at_7a4b
initmouse_:
    {noimm8s} mov ax, 0
    int 0x33
    {noimm8s} and eax, 0xffff
    mov byte ptr [_moustat], al
    {noimm8s} and eax, 0xff
    ret
getmousevalues_:
    push ecx
    push esi
    push edi
    push ebp
    mov ebp, ebx
    cmp byte ptr [_moustat], 0
    jne engine_at_10428
    {noimm8s} mov word ptr [eax], 0
    {noimm8s} mov word ptr [edx], 0
    {noimm8s} {disp8} mov word ptr [ebp], 0
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
engine_at_10428:
    mov edi, edx
    mov esi, eax
    {noimm8s} mov ax, 0xb
    int 0x33
    mov word ptr [esi], cx
    mov word ptr [edi], dx
    mov esi, ebp
    {noimm8s} mov ax, 5
    int 0x33
    mov word ptr [esi], ax
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
printscreeninterrupt_:
    int 5
    ret
drawline256_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov edi, eax
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp], ecx
    mov edx, dword ptr [_palookup]
    xor eax, eax
    mov ebp, ebx
    mov al, byte ptr [esp + 0x24]
    mov esi, ecx
    sub ebp, edi
    mov al, byte ptr [edx + eax]
    mov edx, dword ptr [esp + 8]
    mov byte ptr [esp + 0x24], al
    sub esi, edx
    test ebp, ebp
    jl engine_at_104f4
    cmp edi, dword ptr [_wx2]
    {disp32} jge engine_at_108cc
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [_wx1]
    cmp eax, ecx
    {disp32} jl engine_at_108cc
    cmp edi, ecx
    jge engine_at_104bf
    mov eax, ecx
    mov ebx, esi
    mov ecx, ebp
    sub eax, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 8]
    add edx, eax
    mov edi, dword ptr [_wx1]
    mov dword ptr [esp + 8], edx
engine_at_104bf:
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [_wx2]
    cmp eax, ebx
    {disp32} jle engine_at_10558
    mov ecx, dword ptr [esp + 4]
    mov eax, ebx
    mov ebx, esi
    sub eax, ecx
    mov ecx, ebp
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp]
    add edx, eax
    mov eax, dword ptr [_wx2]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], eax
    jmp engine_at_10558
engine_at_104f4:
    mov eax, ebx
    cmp eax, dword ptr [_wx2]
    {disp32} jge engine_at_108cc
    mov ecx, dword ptr [_wx1]
    cmp edi, ecx
    {disp32} jl engine_at_108cc
    cmp eax, ecx
    jge engine_at_10535
    mov ebx, dword ptr [esp + 4]
    mov eax, ecx
    mov ecx, ebp
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov ecx, dword ptr [esp]
    add ecx, eax
    mov eax, dword ptr [_wx1]
    mov dword ptr [esp], ecx
    mov dword ptr [esp + 4], eax
engine_at_10535:
    mov eax, dword ptr [_wx2]
    cmp edi, eax
    jle engine_at_10558
    mov ecx, ebp
    mov ebx, esi
    sub eax, edi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 8]
    add edx, eax
    mov edi, dword ptr [_wx2]
    mov dword ptr [esp + 8], edx
engine_at_10558:
    test esi, esi
    jl engine_at_105d2
    mov eax, dword ptr [esp + 8]
    cmp eax, dword ptr [_wy2]
    {disp32} jge engine_at_108cc
    mov eax, dword ptr [esp]
    mov edx, dword ptr [_wy1]
    cmp eax, edx
    {disp32} jl engine_at_108cc
    cmp edx, dword ptr [esp + 8]
    jle engine_at_1059e
    mov ecx, dword ptr [esp + 8]
    mov eax, edx
    mov ebx, ebp
    sub eax, ecx
    mov ecx, esi
    imul ebx
    idiv ecx
    add edi, eax
    mov eax, dword ptr [_wy1]
    mov dword ptr [esp + 8], eax
engine_at_1059e:
    mov eax, dword ptr [esp]
    mov edx, dword ptr [_wy2]
    cmp eax, edx
    {disp32} jle engine_at_10642
    mov ebx, dword ptr [esp]
    mov eax, edx
    mov ecx, esi
    sub eax, ebx
    mov ebx, ebp
    imul ebx
    idiv ecx
    mov ecx, dword ptr [esp + 4]
    add ecx, eax
    mov eax, dword ptr [_wy2]
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp], eax
    jmp engine_at_10642
engine_at_105d2:
    mov eax, dword ptr [esp]
    cmp eax, dword ptr [_wy2]
    {disp32} jge engine_at_108cc
    mov eax, dword ptr [esp + 8]
    mov ecx, dword ptr [_wy1]
    cmp eax, ecx
    {disp32} jl engine_at_108cc
    cmp ecx, dword ptr [esp]
    jle engine_at_10619
    mov ebx, dword ptr [esp]
    mov eax, ecx
    mov ecx, esi
    sub eax, ebx
    mov ebx, ebp
    imul ebx
    idiv ecx
    mov ecx, dword ptr [esp + 4]
    add ecx, eax
    mov eax, dword ptr [_wy1]
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp], eax
engine_at_10619:
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [_wy2]
    cmp eax, edx
    jle engine_at_10642
    mov ebx, dword ptr [esp + 8]
    mov eax, edx
    mov ecx, esi
    sub eax, ebx
    mov ebx, ebp
    imul ebx
    idiv ecx
    add edi, eax
    mov eax, dword ptr [_wy2]
    mov dword ptr [esp + 8], eax
engine_at_10642:
    mov eax, ebp
    test eax, eax
    jns engine_at_1064a
    neg eax
engine_at_1064a:
    mov edx, eax
    mov eax, esi
    test eax, eax
    jns engine_at_10654
    neg eax
engine_at_10654:
    cmp edx, eax
    {disp32} jl engine_at_10792
    test ebp, ebp
    {disp32} je engine_at_108cc
    jge engine_at_10677
    mov eax, dword ptr [esp]
    mov ebx, edi
    mov edi, dword ptr [esp + 4]
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp + 4], ebx
engine_at_10677:
    mov ebx, ebp
    mov eax, esi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xc
    shl eax, 0xc
    idiv ebx
    {noimm8s} mov edx, 0x7ff
    sub edx, edi
    mov dword ptr [esp + 0xc], eax
    {noimm8s} and edx, 0xfff
    mov ebx, eax
    mov eax, edx
    mov esi, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0xc
    add esi, eax
    mov eax, dword ptr [esp + 4]
    mov ecx, dword ptr [_chainnumpages]
    {noimm8s} add eax, 0x800
    lea ebx, [edi + 0x800]
    sar eax, 0xc
    sar ebx, 0xc
    mov dword ptr [esp + 0x10], eax
    cmp ecx, 2
    {disp32} jl engine_at_10787
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, 0x3c4
    mov ebp, dword ptr [esp + 0x10]
    call outp_
    jmp engine_at_10740
engine_at_106e7:
    mov edi, esi
    lea eax, [ebx + ebx]
    sar edi, 0xc
    movsx edx, word ptr [eax + _startumost]
    cmp edi, edx
    jl engine_at_10739
    movsx eax, word ptr [eax + _startdmost]
    cmp edi, eax
    jge engine_at_10739
    mov ecx, ebx
    {noimm8s} mov edx, 1
    and ecx, 3
    {noimm8s} mov eax, 0x3c5
    shl edx, cl
    call outp_
    mov eax, ebx
    mov edx, dword ptr [edi*4 + _ylookup]
    sar eax, 2
    mov edi, dword ptr [_chainplace]
    add eax, edx
    add edi, eax
    xor eax, eax
    mov al, byte ptr [esp + 0x24]
    mov byte ptr [edi], al
engine_at_10739:
    mov ecx, dword ptr [esp + 0xc]
    inc ebx
    add esi, ecx
engine_at_10740:
    cmp ebx, ebp
    jl engine_at_106e7
    {disp32} jmp engine_at_108cc
engine_at_10749:
    mov edi, esi
    lea eax, [ebx + ebx]
    sar edi, 0xc
    movsx edx, word ptr [eax + _startumost]
    cmp edi, edx
    jl engine_at_10780
    movsx eax, word ptr [eax + _startdmost]
    cmp edi, eax
    jge engine_at_10780
    mov ecx, dword ptr [_frameplace]
    mov edi, dword ptr [edi*4 + _ylookup]
    xor eax, eax
    add edi, ebx
    mov al, byte ptr [esp + 0x24]
    add edi, ecx
    mov byte ptr [edi], al
engine_at_10780:
    mov edi, dword ptr [esp + 0xc]
    inc ebx
    add esi, edi
engine_at_10787:
    cmp ebx, dword ptr [esp + 0x10]
    jl engine_at_10749
    {disp32} jmp engine_at_108cc
engine_at_10792:
    test esi, esi
    jge engine_at_107a8
    mov edi, dword ptr [esp + 4]
    mov eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [esp + 8], eax
    mov dword ptr [esp], ebx
engine_at_107a8:
    mov ebx, esi
    mov eax, ebp
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0xc
    shl eax, 0xc
    idiv ebx
    {noimm8s} mov edx, 0x7ff
    sub edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0xc], eax
    {noimm8s} and edx, 0xfff
    mov ebx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0xc
    mov ebx, dword ptr [esp + 8]
    lea esi, [edi + eax]
    mov eax, dword ptr [esp]
    mov edi, dword ptr [_chainnumpages]
    {noimm8s} add ebx, 0x800
    {noimm8s} add eax, 0x800
    sar ebx, 0xc
    sar eax, 0xc
    mov ebp, ebx
    mov dword ptr [esp + 0x10], eax
    shl ebp, 2
    cmp edi, 2
    {disp32} jl engine_at_10880
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, 0x3c4
    call outp_
    mov edx, dword ptr [_chainplace]
    mov ebp, dword ptr [ebp + _ylookup]
    add ebp, edx
    jmp engine_at_10878
engine_at_10829:
    mov edi, esi
    sar edi, 0xc
    lea eax, [edi + edi]
    movsx edx, word ptr [eax + _startumost]
    cmp ebx, edx
    jl engine_at_1086a
    movsx eax, word ptr [eax + _startdmost]
    cmp ebx, eax
    jge engine_at_1086a
    mov ecx, edi
    {noimm8s} mov edx, 1
    and ecx, 3
    {noimm8s} mov eax, 0x3c5
    shl edx, cl
    sar edi, 2
    call outp_
    xor eax, eax
    add edi, ebp
    mov al, byte ptr [esp + 0x24]
    mov byte ptr [edi], al
engine_at_1086a:
    mov edi, dword ptr [esp + 0xc]
    mov eax, dword ptr [_ylookup + 4]
    inc ebx
    add esi, edi
    add ebp, eax
engine_at_10878:
    cmp ebx, dword ptr [esp + 0x10]
    jl engine_at_10829
    jmp engine_at_108cc
engine_at_10880:
    mov eax, dword ptr [_frameplace]
    mov ebp, dword ptr [ebp + _ylookup]
    add ebp, eax
    jmp engine_at_108c6
engine_at_1088f:
    mov edi, esi
    sar edi, 0xc
    lea eax, [edi + edi]
    movsx edx, word ptr [eax + _startumost]
    cmp ebx, edx
    jl engine_at_108b7
    movsx eax, word ptr [eax + _startdmost]
    cmp ebx, eax
    jge engine_at_108b7
    xor eax, eax
    add edi, ebp
    mov al, byte ptr [esp + 0x24]
    mov byte ptr [edi], al
engine_at_108b7:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [_xdim]
    inc ebx
    add esi, eax
    add ebp, edx
engine_at_108c6:
    cmp ebx, dword ptr [esp + 0x10]
    jl engine_at_1088f
engine_at_108cc:
    add esp, 0x14
    {disp32} jmp engine_at_8715
drawline16_:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    mov edi, edx
    mov dword ptr [esp + 0xc], ebx
    mov dword ptr [esp + 8], ecx
    mov edx, dword ptr [esp]
    mov eax, ebx
    sub eax, edx
    mov dword ptr [esp + 0x14], eax
    mov eax, ecx
    sub eax, edi
    mov ebx, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x10], eax
    test ebx, ebx
    {disp32} jl engine_at_10973
    {noimm8s} cmp edx, 0x27f
    {disp32} jg engine_at_10d66
    cmp dword ptr [esp + 0xc], 0
    {disp32} jl engine_at_10d66
    test edx, edx
    jge engine_at_1093a
    test eax, eax
    je engine_at_10935
    mov ecx, dword ptr [esp + 0x14]
    mov eax, edx
    mov ebx, dword ptr [esp + 0x10]
    neg eax
    imul ebx
    idiv ecx
    add edi, eax
engine_at_10935:
    xor ebp, ebp
    mov dword ptr [esp], ebp
engine_at_1093a:
    {noimm8s} cmp dword ptr [esp + 0xc], 0x27f
    {disp32} jle engine_at_109d8
    mov edx, dword ptr [esp + 0x10]
    test edx, edx
    je engine_at_10969
    {noimm8s} mov eax, 0x27f
    mov ebx, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 0x14]
    sub eax, ebx
    mov ebx, edx
    imul ebx
    idiv ecx
    add dword ptr [esp + 8], eax
engine_at_10969:
    {noimm8s} mov dword ptr [esp + 0xc], 0x27f
    jmp engine_at_109d8
engine_at_10973:
    mov ecx, dword ptr [esp + 0xc]
    {noimm8s} cmp ecx, 0x27f
    {disp32} jg engine_at_10d66
    test edx, edx
    {disp32} jl engine_at_10d66
    test ecx, ecx
    jge engine_at_109ab
    test eax, eax
    je engine_at_109a5
    mov eax, ecx
    neg eax
    mov ecx, ebx
    mov ebx, dword ptr [esp + 0x10]
    imul ebx
    idiv ecx
    add dword ptr [esp + 8], eax
engine_at_109a5:
    xor ebx, ebx
    mov dword ptr [esp + 0xc], ebx
engine_at_109ab:
    mov ecx, dword ptr [esp]
    {noimm8s} cmp ecx, 0x27f
    jle engine_at_109d8
    mov esi, dword ptr [esp + 0x10]
    test esi, esi
    je engine_at_109d1
    {noimm8s} mov eax, 0x27f
    mov ebx, esi
    sub eax, ecx
    mov ecx, dword ptr [esp + 0x14]
    imul ebx
    idiv ecx
    add edi, eax
engine_at_109d1:
    {noimm8s} mov dword ptr [esp], 0x27f
engine_at_109d8:
    mov ebp, dword ptr [esp + 0x10]
    test ebp, ebp
    {disp32} jl engine_at_10a5e
    cmp edi, dword ptr [_ydim16]
    {disp32} jge engine_at_10d66
    cmp dword ptr [esp + 8], 0
    {disp32} jl engine_at_10d66
    test edi, edi
    jge engine_at_10a1a
    mov ebp, dword ptr [esp + 0x14]
    test ebp, ebp
    je engine_at_10a18
    mov ecx, dword ptr [esp + 0x10]
    mov eax, edi
    mov ebx, ebp
    neg eax
    imul ebx
    idiv ecx
    add dword ptr [esp], eax
engine_at_10a18:
    xor edi, edi
engine_at_10a1a:
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [_ydim16]
    cmp eax, ebx
    {disp32} jl engine_at_10ac5
    cmp dword ptr [esp + 0x14], 0
    je engine_at_10a52
    mov esi, dword ptr [esp + 8]
    lea eax, [ebx - 1]
    mov ecx, dword ptr [esp + 0x10]
    mov ebx, dword ptr [esp + 0x14]
    sub eax, esi
    mov ebp, dword ptr [esp + 0xc]
    imul ebx
    idiv ecx
    add ebp, eax
    mov dword ptr [esp + 0xc], ebp
engine_at_10a52:
    mov eax, dword ptr [_ydim16]
    dec eax
    mov dword ptr [esp + 8], eax
    jmp engine_at_10ac5
engine_at_10a5e:
    mov eax, dword ptr [esp + 8]
    cmp eax, dword ptr [_ydim16]
    {disp32} jge engine_at_10d66
    test edi, edi
    {disp32} jl engine_at_10d66
    test eax, eax
    jge engine_at_10a9d
    cmp dword ptr [esp + 0x14], 0
    je engine_at_10a97
    mov ebx, dword ptr [esp + 0x14]
    neg eax
    mov ecx, ebp
    mov esi, dword ptr [esp + 0xc]
    imul ebx
    idiv ecx
    add esi, eax
    mov dword ptr [esp + 0xc], esi
engine_at_10a97:
    xor ebp, ebp
    mov dword ptr [esp + 8], ebp
engine_at_10a9d:
    mov eax, dword ptr [_ydim16]
    cmp edi, eax
    jl engine_at_10ac5
    mov edx, dword ptr [esp + 0x14]
    test edx, edx
    je engine_at_10abe
    mov ecx, dword ptr [esp + 0x10]
    dec eax
    mov ebx, edx
    sub eax, edi
    imul ebx
    idiv ecx
    add dword ptr [esp], eax
engine_at_10abe:
    mov edi, dword ptr [_ydim16]
    dec edi
engine_at_10ac5:
    xor eax, eax
    mov al, byte ptr [esp + 0x2c]
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    mov eax, dword ptr [esp]
    mov edx, dword ptr [esp + 0xc]
    cmp eax, edx
    jne engine_at_10b42
    mov edx, dword ptr [esp + 8]
    cmp edi, edx
    jle engine_at_10af0
    mov ebp, edi
    mov edi, edx
    mov dword ptr [esp + 8], ebp
engine_at_10af0:
    mov ecx, dword ptr [esp]
    and ecx, 7
    {noimm8s} mov eax, 0x100
    xor cl, 7
    shl eax, cl
    {noimm8s} mov edx, 0x3ce
    add eax, 8
    out dx, ax
    mov eax, edi
    mov ecx, dword ptr [esp + 8]
    lea eax, [eax + eax*4]
    sub ecx, edi
    mov edi, eax
    mov ebx, dword ptr [esp]
    shl edi, 7
    mov esi, dword ptr [_pageoffset]
    add edi, ebx
    add edi, esi
    sar edi, 3
    inc ecx
    {noimm8s} add edi, 0xa0000
    mov esi, edi
engine_at_10b33:
    movsb byte ptr es:[edi], byte ptr [esi]
    add edi, 0x4f
    add esi, 0x4f
    dec ecx
    jne engine_at_10b33
    {disp32} jmp engine_at_10d66
engine_at_10b42:
    mov ebx, dword ptr [esp + 8]
    cmp edi, ebx
    {disp32} jne engine_at_10c2b
    mov eax, edx
    mov edx, dword ptr [esp]
    cmp eax, edx
    jge engine_at_10b5e
    mov dword ptr [esp], eax
    mov dword ptr [esp + 0xc], edx
engine_at_10b5e:
    mov ecx, dword ptr [esp]
    {noimm8s} mov edx, 0xff
    and ecx, 7
    sar edx, cl
    mov ecx, dword ptr [esp + 0xc]
    {noimm8s} mov eax, 0xff80
    and ecx, 7
    sar eax, cl
    mov byte ptr [esp + 0x18], al
    mov eax, edi
    mov ebx, dword ptr [esp]
    lea eax, [eax + eax*4]
    shl eax, 7
    mov ecx, dword ptr [_pageoffset]
    add eax, ebx
    add eax, ecx
    sar eax, 3
    lea ebx, [eax + 0xa0000]
    mov ecx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp]
    sar ecx, 3
    sar eax, 3
    sub ecx, eax
    mov dword ptr [esp + 0x14], ecx
    jne engine_at_10bd2
    xor eax, eax
    mov cl, dl
    mov al, byte ptr [esp + 0x18]
    and eax, ecx
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 8
    mov edi, ebx
    out dx, ax
engine_at_10bc9:
    mov al, byte ptr [edi]
    mov byte ptr [edi], al
    {disp32} jmp engine_at_10d66
engine_at_10bd2:
    xor eax, eax
    lea edi, [ecx - 1]
    mov al, dl
    mov dword ptr [esp + 0x14], edi
    {noimm8s} mov edx, 0x3ce
    shl eax, 8
    mov ebp, dword ptr [esp + 0x14]
    add eax, 8
    mov edi, ebx
    out dx, ax
    mov al, byte ptr [edi]
    mov byte ptr [edi], al
    inc ebx
    test ebp, ebp
    jle engine_at_10c1b
    {noimm8s} mov eax, 0xff
    {noimm8s} mov edx, 0x3cf
    out dx, al
    mov ecx, ebp
    mov edi, ebx
    xor eax, eax
    test cl, 1
    je engine_at_10c10
    stosb byte ptr es:[edi], al
engine_at_10c10:
    shr ecx, 2
    jae engine_at_10c17
    stosw word ptr es:[edi], ax
engine_at_10c17:
    rep stosd dword ptr es:[edi], eax
    add ebx, ebp
engine_at_10c1b:
    xor eax, eax
    {noimm8s} mov edx, 0x3cf
    mov al, byte ptr [esp + 0x18]
    mov edi, ebx
    out dx, al
    jmp engine_at_10bc9
engine_at_10c2b:
    mov ecx, dword ptr [esp]
    mov eax, edx
    sub eax, ecx
    test eax, eax
    jns engine_at_10c38
    neg eax
engine_at_10c38:
    inc eax
    mov dword ptr [esp + 0x14], eax
    mov eax, ebx
    sub eax, edi
    test eax, eax
    jns engine_at_10c47
    neg eax
engine_at_10c47:
    inc eax
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x14]
    cmp eax, dword ptr [esp + 0x10]
    {disp32} jl engine_at_10ce1
    cmp edx, ecx
    jge engine_at_10c69
    mov dword ptr [esp], edx
    mov ebp, edi
    mov edi, ebx
    mov dword ptr [esp + 8], ebp
engine_at_10c69:
    mov eax, edi
    mov ebx, dword ptr [esp]
    lea eax, [eax + eax*4]
    shl eax, 7
    mov ecx, dword ptr [esp + 8]
    add eax, ebx
    mov ebx, dword ptr [_pageoffset]
    xor esi, esi
    add ebx, eax
    cmp edi, ecx
    jge engine_at_10c92
    {noimm8s} mov dword ptr [esp + 4], 0x280
    jmp engine_at_10c9a
engine_at_10c92:
    {noimm8s} mov dword ptr [esp + 4], 0xfffffd80
engine_at_10c9a:
    mov ebp, dword ptr [esp + 0x14]
    jmp engine_at_10cd8
engine_at_10ca0:
    mov edi, ebx
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    mov edi, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x14]
    add esi, edi
    cmp esi, eax
    jl engine_at_10cd6
    mov ecx, dword ptr [esp + 4]
    sub esi, eax
    add ebx, ecx
engine_at_10cd6:
    inc ebx
    dec ebp
engine_at_10cd8:
    test ebp, ebp
    jg engine_at_10ca0
    {disp32} jmp engine_at_10d66
engine_at_10ce1:
    cmp edi, ebx
    jle engine_at_10cee
    mov dword ptr [esp], edx
    mov dword ptr [esp + 0xc], ecx
    mov edi, ebx
engine_at_10cee:
    mov eax, edi
    mov edx, dword ptr [esp]
    lea eax, [eax + eax*4]
    shl eax, 7
    mov ebx, dword ptr [_pageoffset]
    add eax, edx
    add ebx, eax
    mov eax, dword ptr [esp + 0xc]
    xor esi, esi
    cmp eax, edx
    jle engine_at_10d17
    {noimm8s} mov dword ptr [esp + 4], 1
    jmp engine_at_10d1f
engine_at_10d17:
    {noimm8s} mov dword ptr [esp + 4], 0xffffffff
engine_at_10d1f:
    mov ebp, dword ptr [esp + 0x10]
    jmp engine_at_10d62
engine_at_10d25:
    mov edi, ebx
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    mov edi, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x10]
    add esi, edi
    cmp esi, eax
    jl engine_at_10d5b
    mov ecx, dword ptr [esp + 4]
    sub esi, eax
    add ebx, ecx
engine_at_10d5b:
    {noimm8s} add ebx, 0x280
    dec ebp
engine_at_10d62:
    test ebp, ebp
    jg engine_at_10d25
engine_at_10d66:
    add esp, 0x1c
    {disp32} jmp engine_at_8715
qsetmode640350_:
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} cmp dword ptr [_qsetmode], 0x15e
    je engine_at_10dee
    cmp dword ptr [_stereofps], 0
    je engine_at_10d91
    {noimm8s} mov dword ptr [_stereofps], 1
engine_at_10d91:
    {noimm8s} mov eax, 0x10
    {noimm8s} mov edi, 0x15e
    {noimm8s} mov edx, 0x3d4
    int 0x10
    xor esi, esi
    {noimm8s} mov eax, 0xc
    mov dword ptr [_pageoffset], esi
    mov dword ptr [_ydim16], edi
    out dx, ax
    {noimm8s} mov eax, 0xf00
    {noimm8s} mov edx, 0x3ce
    {noimm8s} mov ecx, 0x36b00
    out dx, ax
    {noimm8s} mov eax, 0xf01
    xor edi, edi
    out dx, ax
    xor eax, eax
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    {noimm8s} mov ax, 0xff08
    out dx, ax
    shr ecx, 5
    {noimm8s} add edi, 0xa0000
    rep stosd dword ptr es:[edi], eax
engine_at_10dee:
    {noimm8s} mov dword ptr [_qsetmode], 0x15e
    pop edi
    pop esi
    pop edx
    pop ecx
    ret
qsetmode640480_:
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} cmp dword ptr [_qsetmode], 0x1e0
    {disp32} je engine_at_10ee9
    cmp dword ptr [_stereofps], 0
    je engine_at_10e25
    {noimm8s} mov dword ptr [_stereofps], 1
engine_at_10e25:
    {noimm8s} mov eax, 0x12
    {noimm8s} mov edx, 0x3d4
    int 0x10
    {noimm8s} mov eax, 0x4f18
    out dx, ax
    {noimm8s} mov eax, 7
    out dx, al
    {noimm8s} mov edx, 0x3d5
    in al, dx
    {noimm8s} and eax, 0xef
    or al, 0x10
    out dx, al
    {noimm8s} mov eax, 9
    {noimm8s} mov edx, 0x3d4
    out dx, al
    {noimm8s} mov edx, 0x3d5
    in al, dx
    {noimm8s} and eax, 0xbf
    {noimm8s} mov esi, 0x16800
    out dx, al
    {noimm8s} mov eax, 0x2d0c
    {noimm8s} mov edx, 0x3d4
    mov dword ptr [_pageoffset], esi
    out dx, ax
    {noimm8s} mov eax, 0xf00
    {noimm8s} mov edx, 0x3ce
    xor edi, edi
    out dx, ax
    {noimm8s} mov eax, 0xf01
    mov ecx, esi
    out dx, ax
    {noimm8s} mov eax, 8
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    {noimm8s} mov ax, 0xff08
    out dx, ax
    shr ecx, 5
    {noimm8s} add edi, 0xa0000
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x34800
    {noimm8s} mov edi, 0x2d00
    xor eax, eax
    {noimm8s} mov ebp, 0x150
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    {noimm8s} mov ax, 0xff08
    out dx, ax
    shr ecx, 5
    {noimm8s} add edi, 0xa0000
    rep stosd dword ptr es:[edi], eax
    mov dword ptr [_pageoffset], esi
    mov dword ptr [_ydim16], ebp
engine_at_10ee9:
    {noimm8s} mov dword ptr [_qsetmode], 0x1e0
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    ret
clear2dscreen_:
    push ecx
    push edx
    push edi
    mov edi, dword ptr [_pageoffset]
    mov edx, dword ptr [_qsetmode]
    sar edi, 3
    {noimm8s} cmp edx, 0x15e
    jne engine_at_10f1a
    {noimm8s} mov ecx, 0x36b00
    jmp engine_at_10f3a
engine_at_10f1a:
    {noimm8s} cmp edx, 0x1e0
    jne engine_at_10f57
    {noimm8s} cmp dword ptr [_ydim16], 0x150
    jg engine_at_10f35
    {noimm8s} mov ecx, 0x34800
    jmp engine_at_10f3a
engine_at_10f35:
    {noimm8s} mov ecx, 0x4b000
engine_at_10f3a:
    xor eax, eax
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    {noimm8s} mov ax, 0xff08
    out dx, ax
    shr ecx, 5
    {noimm8s} add edi, 0xa0000
    rep stosd dword ptr es:[edi], eax
engine_at_10f57:
    pop edi
    pop edx
    pop ecx
    ret
draw2dgrid_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    push edx
    push ecx
    cmp word ptr [esp + 0x28], 0
    {disp32} jle engine_at_111f9
    mov eax, dword ptr [esp + 4]
    mov ebx, ecx
    {noimm8s} add eax, 0x10000
    {noimm8s} mov edi, 0xc8
    imul ebx
    shrd eax, edx, 0xe
    sub edi, eax
    test edi, edi
    jge engine_at_10f8e
    xor edi, edi
engine_at_10f8e:
    mov eax, dword ptr [esp + 4]
    mov ebx, dword ptr [esp]
    {noimm8s} sub eax, 0x10000
    imul ebx
    shrd eax, edx, 0xe
    {noimm8s} mov ebx, 0xc8
    mov edx, dword ptr [_ydim16]
    sub ebx, eax
    cmp ebx, edx
    jl engine_at_10fb4
    lea ebx, [edx - 1]
engine_at_10fb4:
    cmp edi, dword ptr [_ydim16]
    {disp32} jge engine_at_11163
    test ebx, ebx
    {disp32} jl engine_at_11163
    cmp ebx, edi
    {disp32} jl engine_at_11163
    {noimm8s} mov eax, 8
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    {noimm8s} mov eax, 8
    {noimm8s} mov edx, 0x3ce
    out dx, al
    mov eax, edi
    shl eax, 2
    add eax, edi
    mov esi, dword ptr [_pageoffset]
    shl eax, 7
    add eax, esi
    sar eax, 3
    sub ebx, edi
    {noimm8s} add eax, 0xa0000
    lea ebp, [ebx + 1]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esp]
    {noimm8s} add eax, 0x10000
    xor ch, ch
    imul ebx
    shrd eax, edx, 0xe
    {noimm8s} mov edx, 0x140
    {noimm8s} mov esi, 0xffff0000
    sub edx, eax
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 0x14], edx
    {disp32} jmp engine_at_110e9
engine_at_11039:
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 8]
    sub eax, esi
    imul ebx
    shrd eax, edx, 0xe
    {noimm8s} mov edx, 0x140
    sub edx, eax
    mov dword ptr [esp + 0x14], edx
    {noimm8s} cmp edx, 0x280
    {disp32} jge engine_at_110f5
    test edx, edx
    jl engine_at_110d9
    mov eax, dword ptr [esp + 0x10]
    or dl, 7
    or al, 7
    cmp edx, eax
    je engine_at_110c9
    xor eax, eax
    {noimm8s} mov edx, 0x3cf
    mov al, ch
    out dx, al
    mov edx, dword ptr [esp + 0x10]
    sar edx, 3
    test edx, edx
    jl engine_at_110c7
    cmp edx, 0x50
    jge engine_at_110c7
    mov edi, dword ptr [esp + 0xc]
    mov ecx, ebp
    add edi, edx
    mov al, byte ptr [edi]
    mov eax, ecx
    shr ecx, 2
engine_at_1109e:
    mov byte ptr [edi], al
    mov byte ptr [edi + 0x50], al
    mov byte ptr [edi + 0xa0], al
    mov byte ptr [edi + 0xf0], al
    {noimm8s} add edi, 0x140
    dec ecx
    jne engine_at_1109e
    mov ecx, eax
    and ecx, 3
    je engine_at_110c7
engine_at_110bf:
    mov byte ptr [edi], al
    add edi, 0x50
    dec ecx
    jne engine_at_110bf
engine_at_110c7:
    xor ch, ch
engine_at_110c9:
    mov cl, byte ptr [esp + 0x14]
    and cl, 7
    mov al, 1
    xor cl, 7
    shl al, cl
    or ch, al
engine_at_110d9:
    movsx eax, word ptr [esp + 0x28]
    mov cl, al
    {noimm8s} mov eax, 0x800
    sar eax, cl
    add esi, eax
engine_at_110e9:
    {noimm8s} cmp esi, 0x10000
    {disp32} jle engine_at_11039
engine_at_110f5:
    {noimm8s} cmp esi, 0x10000
    jl engine_at_1110d
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} cmp edx, 0x280
    jge engine_at_1110d
    mov dword ptr [esp + 0x10], edx
engine_at_1110d:
    test ch, ch
    je engine_at_11163
    mov ebx, dword ptr [esp + 0x10]
    sar ebx, 3
    test ebx, ebx
    jl engine_at_11163
    cmp ebx, 0x50
    jge engine_at_11163
    {noimm8s} mov edx, 0x3cf
    xor eax, eax
    mov edi, dword ptr [esp + 0xc]
    mov al, ch
    add edi, ebx
    mov ecx, ebp
    out dx, al
    mov al, byte ptr [edi]
    mov eax, ecx
    shr ecx, 2
engine_at_1113a:
    mov byte ptr [edi], al
    mov byte ptr [edi + 0x50], al
    mov byte ptr [edi + 0xa0], al
    mov byte ptr [edi + 0xf0], al
    {noimm8s} add edi, 0x140
    dec ecx
    jne engine_at_1113a
    mov ecx, eax
    and ecx, 3
    je engine_at_11163
engine_at_1115b:
    mov byte ptr [edi], al
    add edi, 0x50
    dec ecx
    jne engine_at_1115b
engine_at_11163:
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esp]
    {noimm8s} add eax, 0x10000
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov ebp, 0x80000000
    {noimm8s} sub eax, 0x10000
    {noimm8s} mov esi, 0xffff0000
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x10], eax
    jmp engine_at_111f1
engine_at_11198:
    mov edi, dword ptr [esp + 4]
    mov ebx, dword ptr [esp]
    sub edi, esi
    imul edi, ebx
    sar edi, 0xe
    cmp edi, ebp
    je engine_at_111e3
    {noimm8s} cmp edi, 0xffffff38
    jle engine_at_111e3
    {noimm8s} cmp edi, 0xc8
    jg engine_at_111e3
    push 8
    {noimm8s} mov edx, 0xc8
    {noimm8s} mov ebx, 0x140
    mov ecx, dword ptr [esp + 0x14]
    {noimm8s} mov eax, 0x140
    mov ebp, dword ptr [esp + 0x18]
    sub edx, edi
    sub ebx, ecx
    sub eax, ebp
    mov ecx, edx
    call drawline16_
    mov ebp, edi
engine_at_111e3:
    movsx ecx, word ptr [esp + 0x28]
    {noimm8s} mov eax, 0x800
    sar eax, cl
    add esi, eax
engine_at_111f1:
    {noimm8s} cmp esi, 0x10000
    jle engine_at_11198
engine_at_111f9:
    add esp, 0x18
    {disp32} jmp engine_at_8715
draw2dscreen_:
    push esi
    push edi
    push ebp
    sub esp, 0x40
    push eax
    push edx
    push ebx
    push ecx
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    {disp32} je engine_at_11e06
    cmp word ptr [_editstatus], 0
    jne engine_at_1124a
    call faketimerhandler_
    call clear2dscreen_
    call faketimerhandler_
    movsx eax, word ptr [esp + 0x60]
    mov edx, dword ptr [esp + 8]
    push eax
    movsx ebx, bx
    mov eax, dword ptr [esp + 0x10]
    call draw2dgrid_
engine_at_1124a:
    call faketimerhandler_
    movsx eax, word ptr [_numwalls]
    dec eax
    mov esi, eax
    shl esi, 5
    mov dword ptr [esp + 0x2c], eax
    {noimm8s} add esi, OFFSET FLAT:_wall
    {disp32} jmp engine_at_117f8
engine_at_1126b:
    cmp word ptr [_editstatus], 0
    jne engine_at_112c7
    mov eax, ebx
    mov ecx, ebx
    xor edx, edx
    sar eax, 3
    and ecx, 7
    mov dl, byte ptr [eax + _show2dwall]
    {noimm8s} mov eax, 1
    shl eax, cl
    test edx, eax
    {disp32} je engine_at_117ec
    movsx ebp, word ptr [esi + 0xc]
    test ebp, ebp
    jl engine_at_112d7
    cmp ebp, ebx
    jge engine_at_112d7
    mov eax, ebp
    mov ecx, ebp
    xor edx, edx
    sar eax, 3
    and ecx, 7
    mov dl, byte ptr [eax + _show2dwall]
    {noimm8s} mov eax, 1
    shl eax, cl
    and eax, edx
    test eax, eax
    {disp32} jg engine_at_117ec
    jmp engine_at_112d7
engine_at_112c7:
    movsx ebp, word ptr [esi + 0xc]
    test ebp, ebp
    jl engine_at_112d7
    cmp ebp, ebx
    {disp32} jl engine_at_117ec
engine_at_112d7:
    test ebp, ebp
    jge engine_at_11302
    mov bl, 7
    mov ecx, dword ptr [esp + 0x2c]
    movsx eax, word ptr [_linehighlight]
    mov byte ptr [esp + 0x4c], bl
    cmp eax, ecx
    jne engine_at_11354
    mov al, byte ptr [_numframes]
    and al, 2
    shl al, 2
    add al, bl
    mov byte ptr [esp + 0x4c], al
    jmp engine_at_11354
engine_at_11302:
    mov byte ptr [esp + 0x4c], 4
    mov ax, word ptr [esi + 0x14]
    xor ah, ah
    and al, 1
    cwde
    test eax, eax
    je engine_at_11319
    mov byte ptr [esp + 0x4c], 5
engine_at_11319:
    mov edx, dword ptr [esp + 0x2c]
    movsx eax, word ptr [_linehighlight]
    cmp eax, edx
    je engine_at_11340
    cmp word ptr [_linehighlight], 0
    jl engine_at_11354
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 12]
    cmp eax, edx
    jne engine_at_11354
engine_at_11340:
    mov al, byte ptr [_numframes]
    and al, 2
    mov dh, byte ptr [esp + 0x4c]
    shl al, 2
    add dh, al
    mov byte ptr [esp + 0x4c], dh
engine_at_11354:
    mov edi, dword ptr [esp + 0xc]
    mov eax, dword ptr [esi]
    mov ebx, dword ptr [esp]
    sub eax, edi
    mov ebp, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0xe
    mov edi, eax
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esi + 4]
    sub eax, ebp
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [esp + 0x34], eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    mov edx, dword ptr [esp + 0xc]
    mov eax, dword ptr [eax + _wall]
    sub eax, edx
    imul ebx
    shrd eax, edx, 0xe
    mov ebp, eax
    mov dword ptr [esp + 0x38], eax
    movsx eax, word ptr [esi + 8]
    shl eax, 5
    mov ebx, dword ptr [esp + 8]
    mov eax, dword ptr [eax + _wall + 4]
    sub eax, ebx
    mov ebx, dword ptr [esp]
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x24], eax
    mov dword ptr [esp + 0x1c], eax
    mov ax, word ptr [esi + 0x14]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    {disp32} jle engine_at_114a7
    mov eax, ebp
    sub eax, edi
    mov ecx, dword ptr [esp + 0x28]
    test eax, eax
    jns engine_at_113e4
    neg eax
engine_at_113e4:
    mov edx, eax
    mov eax, dword ptr [esp + 0x24]
    sub eax, ecx
    test eax, eax
    jns engine_at_113f2
    neg eax
engine_at_113f2:
    cmp edx, eax
    jl engine_at_11449
    mov ecx, dword ptr [esp + 0x24]
    mov edx, dword ptr [esp + 0x28]
    {noimm8s} add ebp, 0x140
    xor eax, eax
    {noimm8s} add edi, 0x140
    mov al, byte ptr [esp + 0x4c]
    {noimm8s} add ecx, 0xc9
    {noimm8s} add edx, 0xc9
    mov ebx, ebp
    push eax
    mov dword ptr [esp + 0x14], eax
    mov eax, edi
    call drawline16_
    mov ecx, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x28]
    mov ebx, ebp
    mov eax, edi
    push ecx
    mov ecx, dword ptr [esp + 0x28]
    {noimm8s} add edx, 0xc7
    {noimm8s} add ecx, 0xc7
    jmp engine_at_1149d
engine_at_11449:
    xor eax, eax
    mov al, byte ptr [esp + 0x4c]
    mov dword ptr [esp + 0x18], eax
    push eax
    mov eax, dword ptr [esp + 0x28]
    {noimm8s} add eax, 0xc8
    mov dword ptr [esp + 0x14], eax
    lea eax, [ecx + 0xc8]
    lea ebx, [ebp + 0x141]
    mov dword ptr [esp + 0x18], eax
    mov ecx, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x18]
    lea eax, [edi + 0x141]
    call drawline16_
    mov edx, dword ptr [esp + 0x18]
    mov ecx, dword ptr [esp + 0x10]
    lea ebx, [ebp + 0x13f]
    push edx
    lea eax, [edi + 0x13f]
    mov edx, dword ptr [esp + 0x18]
engine_at_1149d:
    call drawline16_
    add byte ptr [esp + 0x4c], 8
engine_at_114a7:
    mov ecx, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [esp + 0x38]
    mov edi, dword ptr [esp + 0x34]
    xor eax, eax
    mov ebp, dword ptr [esp + 0x30]
    mov al, byte ptr [esp + 0x4c]
    {noimm8s} add ecx, 0xc8
    {noimm8s} add ebx, 0x140
    {noimm8s} add edi, 0xc8
    {noimm8s} add ebp, 0x140
    push eax
    mov edx, edi
    mov eax, ebp
    call drawline16_
    {noimm8s} cmp dword ptr [esp], 0x100
    {disp32} jl engine_at_117ec
    movsx eax, word ptr [_editstatus]
    cmp eax, 1
    {disp32} jne engine_at_117ec
    cmp ebp, 2
    {disp32} jl engine_at_117ec
    {noimm8s} cmp ebp, 0x27d
    {disp32} jg engine_at_117ec
    cmp edi, 2
    {disp32} jl engine_at_117ec
    mov edx, dword ptr [_ydim16]
    sub edx, 3
    cmp edi, edx
    {disp32} jg engine_at_117ec
    mov cl, 2
    mov dl, byte ptr [_numframes]
    and dl, cl
    movsx ebx, word ptr [_pointhighlight]
    shl dl, cl
    mov byte ptr [esp + 0x4c], cl
    add dl, cl
    mov ecx, dword ptr [esp + 0x2c]
    cmp ebx, ecx
    je engine_at_1157a
    cmp word ptr [_highlightcnt], 0
    jle engine_at_1157e
    cmp eax, eax
    jne engine_at_1157e
    mov eax, ecx
    sar eax, 3
    mov al, byte ptr [eax + _show2dwall]
    {noimm8s} mov ebx, 1
    and ecx, 7
    {noimm8s} and eax, 0xff
    shl ebx, cl
    and eax, ebx
    test eax, eax
    jle engine_at_1157e
engine_at_1157a:
    mov byte ptr [esp + 0x4c], dl
engine_at_1157e:
    mov eax, dword ptr [esp + 0x34]
    {noimm8s} add eax, 0xc8
    lea eax, [eax + eax*4]
    mov edx, eax
    mov eax, dword ptr [esp + 0x30]
    shl edx, 7
    {noimm8s} add eax, 0x140
    mov ebx, dword ptr [_pageoffset]
    add eax, edx
    add ebx, eax
    xor eax, eax
    mov al, byte ptr [esp + 0x4c]
    lea edi, [ebx - 0x502]
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x501]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x500]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x4ff]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x4fe]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x4fe]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x4ff]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x500]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x501]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x502]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x282]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 2]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x27e]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x27e]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 2]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x282]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
engine_at_117ec:
    mov edi, dword ptr [esp + 0x2c]
    dec edi
    sub esi, 0x20
    mov dword ptr [esp + 0x2c], edi
engine_at_117f8:
    mov ebx, dword ptr [esp + 0x2c]
    test ebx, ebx
    {disp32} jge engine_at_1126b
    mov ecx, dword ptr [esp]
    call faketimerhandler_
    {noimm8s} cmp ecx, 0x100
    jge engine_at_11822
    cmp word ptr [_editstatus], 0
    {disp32} jne engine_at_11d39
engine_at_11822:
    xor esi, esi
    mov dword ptr [esp + 0x2c], esi
    {disp32} jmp engine_at_11d26
engine_at_1182d:
    movsx ebp, word ptr [ebp*2 + _headspritesect]
    {disp32} jmp engine_at_11d1a
engine_at_1183a:
    movsx eax, word ptr [_editstatus]
    cmp eax, 1
    je engine_at_11869
    mov eax, ebp
    mov ecx, ebp
    xor edx, edx
    sar eax, 3
    and ecx, 7
    mov dl, byte ptr [eax + _show2dsprite]
    {noimm8s} mov eax, 1
    shl eax, cl
    and eax, edx
    test eax, eax
    {disp32} jle engine_at_11d12
engine_at_11869:
    imul eax, ebp, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    xor ah, ah
    and al, 1
    mov ch, 3
    cwde
    mov byte ptr [esp + 0x4c], ch
    test eax, eax
    jle engine_at_11887
    mov byte ptr [esp + 0x4c], 5
engine_at_11887:
    movsx eax, word ptr [_editstatus]
    cmp eax, 1
    jne engine_at_118e7
    mov dl, byte ptr [_numframes]
    and dl, 2
    shl dl, 2
    movsx ecx, word ptr [_pointhighlight]
    mov dh, byte ptr [esp + 0x4c]
    lea ebx, [ebp + 0x4000]
    add dl, dh
    cmp ebx, ecx
    je engine_at_118e3
    cmp word ptr [_highlightcnt], 0
    jle engine_at_118e7
    cmp eax, eax
    jne engine_at_118e7
    mov eax, ebp
    mov ecx, ebp
    xor ebx, ebx
    sar eax, 3
    and ecx, 7
    mov bl, byte ptr [eax + _show2dsprite]
    {noimm8s} mov eax, 1
    shl eax, cl
    and eax, ebx
    test eax, eax
    jle engine_at_118e7
engine_at_118e3:
    mov byte ptr [esp + 0x4c], dl
engine_at_118e7:
    imul esi, ebp, 0x2b
    mov edx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esi + _sprite]
    mov ebx, dword ptr [esp]
    sub eax, edx
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x3c], eax
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esi + _sprite + 4]
    sub eax, ebx
    mov ebx, dword ptr [esp]
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x40], eax
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 0x3c]
    {noimm8s} add eax, 0x140
    mov dword ptr [esp + 0x20], eax
    cmp eax, 2
    {disp32} jl engine_at_11d12
    {noimm8s} cmp eax, 0x27d
    {disp32} jg engine_at_11d12
    mov eax, dword ptr [esp + 0x40]
    {noimm8s} add eax, 0xc8
    mov dword ptr [esp + 0x48], eax
    cmp eax, 2
    {disp32} jl engine_at_11d12
    mov eax, dword ptr [_ydim16]
    mov edx, dword ptr [esp + 0x48]
    sub eax, 3
    cmp eax, edx
    {disp32} jl engine_at_11d12
    mov eax, edx
    mov ebx, dword ptr [esp + 0x20]
    lea eax, [eax + eax*4]
    shl eax, 7
    mov ecx, dword ptr [_pageoffset]
    add ebx, eax
    xor eax, eax
    add ebx, ecx
    mov al, byte ptr [esp + 0x4c]
    lea edi, [ebx - 0x501]
    mov dword ptr [esp + 0x44], eax
    {noimm8s} mov dx, 0x3ce
    shl ax, 8
    out dx, ax
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x500]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x4ff]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x4ff]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x500]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x501]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x282]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 2]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x27e]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x27e]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 2]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x282]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x281]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx + 0x27f]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x27f]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    lea edi, [ebx - 0x281]
    mov ecx, edi
    {noimm8s} mov eax, 0x8008
    {noimm8s} mov dx, 0x3ce
    ror ah, cl
    shr edi, 3
    out dx, ax
    mov cl, byte ptr [edi + 0xa0000]
    mov byte ptr [edi + 0xa0000], al
    movsx eax, word ptr [esi + _sprite + 23]
    {noimm8s} add eax, 0xa00
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp]
    cwde
    imul ebx
    shrd eax, edx, 0xb
    mov edx, eax
    {noimm8s} mov ebx, 0x300
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 0x38], eax
    movsx eax, word ptr [esi + _sprite + 23]
    {noimm8s} add eax, 0x800
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp]
    cwde
    imul ebx
    shrd eax, edx, 0xb
    mov edx, eax
    {noimm8s} mov ebx, 0x300
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 0x1c], eax
    mov ax, word ptr [esi + _sprite + 12]
    xor al, al
    and ah, 1
    cwde
    test eax, eax
    {disp32} jle engine_at_11ce7
    mov edi, dword ptr [esp + 0x38]
    movsx eax, word ptr [esi + _sprite + 23]
    mov esi, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x1c]
    add esi, edi
    mov edi, dword ptr [esp + 0x48]
    {noimm8s} add eax, 0x100
    add edi, edx
    test ah, 2
    jne engine_at_11caa
    mov eax, dword ptr [esp + 0x44]
    mov edx, dword ptr [esp + 0x40]
    lea ecx, [edi - 1]
    mov ebx, esi
    push eax
    {noimm8s} add edx, 0xc7
    mov eax, dword ptr [esp + 0x24]
    call drawline16_
    mov edx, dword ptr [esp + 0x44]
    mov eax, dword ptr [esp + 0x20]
    lea ecx, [edi + 1]
    push edx
    mov edx, dword ptr [esp + 0x44]
    mov ebx, esi
    {noimm8s} add edx, 0xc9
    jmp engine_at_11cdd
engine_at_11caa:
    mov ebx, dword ptr [esp + 0x44]
    mov eax, dword ptr [esp + 0x3c]
    mov edx, dword ptr [esp + 0x48]
    mov ecx, edi
    push ebx
    {noimm8s} add eax, 0x13f
    lea ebx, [esi - 1]
    call drawline16_
    mov ecx, dword ptr [esp + 0x44]
    mov eax, dword ptr [esp + 0x3c]
    mov edx, dword ptr [esp + 0x48]
    lea ebx, [esi + 1]
    push ecx
    {noimm8s} add eax, 0x141
    mov ecx, edi
engine_at_11cdd:
    call drawline16_
    add byte ptr [esp + 0x4c], 8
engine_at_11ce7:
    mov edx, dword ptr [esp + 0x34]
    xor eax, eax
    mov ecx, dword ptr [esp + 0x1c]
    mov al, byte ptr [esp + 0x4c]
    mov ebx, dword ptr [esp + 0x38]
    push eax
    mov eax, dword ptr [esp + 0x34]
    {noimm8s} add edx, 0xc8
    {noimm8s} add eax, 0x140
    add ecx, edx
    add ebx, eax
    call drawline16_
engine_at_11d12:
    movsx ebp, word ptr [ebp*2 + _nextspritesect]
engine_at_11d1a:
    test ebp, ebp
    {disp32} jge engine_at_1183a
    inc dword ptr [esp + 0x2c]
engine_at_11d26:
    mov ebp, dword ptr [esp + 0x2c]
    movsx eax, word ptr [_numsectors]
    cmp eax, ebp
    {disp32} jg engine_at_1182d
engine_at_11d39:
    movsx ecx, word ptr [esp + 4]
    call faketimerhandler_
    lea eax, [ecx + 0xa00]
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp]
    cwde
    imul ebx
    shrd eax, edx, 0xb
    mov edx, eax
    {noimm8s} mov ebx, 0x300
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 0x30], eax
    lea eax, [ecx + 0x800]
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp]
    cwde
    imul ebx
    shrd eax, edx, 0xb
    mov edx, eax
    {noimm8s} mov ebx, 0x300
    sar edx, 0x1f
    idiv ebx
    mov esi, dword ptr [esp + 0x30]
    mov edi, dword ptr [esp + 0x30]
    {noimm8s} mov ecx, 0xc8
    {noimm8s} add edi, 0x140
    {noimm8s} mov ebx, 0x140
    mov dword ptr [esp + 0x34], eax
    sub ecx, eax
    sub ebx, esi
    lea esi, [eax + 0xc8]
    push 0xf
    mov edx, esi
    mov eax, edi
    mov ebp, dword ptr [esp + 0x34]
    call drawline16_
    push 0xf
    {noimm8s} mov ecx, 0xc8
    mov ebx, dword ptr [esp + 0x38]
    mov edx, esi
    mov eax, edi
    {noimm8s} add ebx, 0x140
    sub ecx, ebp
    call drawline16_
    push 0xf
    {noimm8s} mov ebx, 0x140
    mov eax, dword ptr [esp + 0x38]
    lea ecx, [ebp + 0xc8]
    mov edx, esi
    sub ebx, eax
    mov eax, edi
    call drawline16_
engine_at_11e06:
    add esp, 0x50
    {disp32} jmp engine_at_8715
printext16_:
    push esi
    push edi
    push ebp
    sub esp, 0x28
    push edx
    push ebx
    mov esi, ecx
    {noimm8s} mov edx, 0x3ce
    mov dword ptr [esp + 0x20], eax
    {noimm8s} mov eax, 5
    out dx, al
    {noimm8s} mov edx, 0x3cf
    in al, dx
    {noimm8s} and eax, 0xfc
    add eax, 2
    out dx, al
    {noimm8s} mov eax, 8
    {noimm8s} mov edx, 0x3ce
    out dx, al
    xor eax, eax
    mov al, byte ptr [esp + 0x44]
    cmp eax, 1
    jne engine_at_11e60
    {noimm8s} mov ecx, OFFSET FLAT:_smalltextfont
    {noimm8s} mov edi, 4
    mov dword ptr [esp + 0x1c], ecx
    mov dword ptr [esp + 8], edi
    jmp engine_at_11e72
engine_at_11e60:
    {noimm8s} mov edx, OFFSET FLAT:_textfont
    {noimm8s} mov ebx, 8
    mov dword ptr [esp + 0x1c], edx
    mov dword ptr [esp + 8], ebx
engine_at_11e72:
    xor ebp, ebp
    mov dword ptr [esp + 0x18], ebp
engine_at_11e78:
    mov eax, dword ptr [esp + 0x40]
    add eax, dword ptr [esp + 0x18]
    mov dl, byte ptr [eax]
    test dl, dl
    {disp32} je engine_at_120c7
    mov ecx, dword ptr [esp + 0x20]
    xor ch, ch
    {noimm8s} mov eax, 8
    and cl, 7
    sub eax, ecx
    mov ebx, dword ptr [esp + 0x18]
    mov ecx, eax
    {noimm8s} mov eax, 1
    inc ebx
    shl eax, cl
    mov dword ptr [esp + 0x18], ebx
    dec eax
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x28], eax
    mov eax, ebx
    shl eax, 2
    add ebx, eax
    mov eax, dword ptr [esp + 0x20]
    shl ebx, 4
    sar eax, 3
    mov byte ptr [esp + 0x2c], dl
    add eax, ebx
    mov dh, byte ptr [esp + 0x20]
    lea ebx, [eax + 0xa0000]
    test dh, 7
    {disp32} jne engine_at_11f6e
    xor edi, edi
    mov dword ptr [esp + 0xc], edi
    {disp32} jmp engine_at_11f62
engine_at_11eea:
    test si, si
    jl engine_at_11f15
    {noimm8s} mov eax, 0xff
    {noimm8s} mov edx, 0x3cf
    out dx, al
    cmp dword ptr [esp + 8], 4
    jne engine_at_11f0c
    {noimm8s} mov eax, 0x7c
    {noimm8s} mov edx, 0x3cf
    out dx, al
engine_at_11f0c:
    mov edi, ebx
    mov al, byte ptr [edi]
    movsx eax, si
    mov byte ptr [edi], al
engine_at_11f15:
    xor eax, eax
    mov al, byte ptr [esp + 0x2c]
    mov ecx, dword ptr [esp + 0xc]
    shl eax, 3
    mov ebp, dword ptr [esp + 0x1c]
    add eax, ecx
    add ebp, eax
    {disp8} mov al, byte ptr [ebp]
    {noimm8s} mov edx, 0x3cf
    {noimm8s} and eax, 0xff
    mov edi, dword ptr [esp + 8]
    out dx, al
    cmp edi, 4
    jne engine_at_11f4c
    {disp8} mov al, byte ptr [ebp]
    and al, 0x7c
    {noimm8s} and eax, 0xff
    out dx, al
engine_at_11f4c:
    mov edi, ebx
    mov al, byte ptr [edi]
    movsx eax, word ptr [esp]
    mov ebp, dword ptr [esp + 0xc]
    mov byte ptr [edi], al
    inc ebp
    add ebx, 0x50
    mov dword ptr [esp + 0xc], ebp
engine_at_11f62:
    cmp dword ptr [esp + 0xc], 8
    jl engine_at_11eea
    {disp32} jmp engine_at_120ba
engine_at_11f6e:
    xor ecx, ecx
    mov dword ptr [esp + 0xc], ecx
    {disp32} jmp engine_at_120af
engine_at_11f79:
    test si, si
    jl engine_at_11ff4
    mov eax, dword ptr [esp + 8]
    lea ebp, [ebx + 1]
    cmp eax, 8
    jne engine_at_11fae
    movsx eax, word ptr [esp + 0x28]
    {noimm8s} mov edx, 0x3cf
    mov edi, ebx
    out dx, al
    mov al, byte ptr [edi]
    movsx eax, si
    {noimm8s} mov ecx, 0xff
    mov byte ptr [edi], al
    movsx eax, word ptr [esp + 0x28]
    sub ecx, eax
    mov eax, ecx
    jmp engine_at_11fea
engine_at_11fae:
    mov eax, dword ptr [esp + 0x20]
    and eax, 7
    mov dword ptr [esp + 0x10], eax
    mov cl, byte ptr [esp + 0x10]
    {noimm8s} mov eax, 0x7c
    {noimm8s} mov edx, 0x3cf
    sar eax, cl
    mov edi, ebx
    out dx, al
    mov al, byte ptr [edi]
    {noimm8s} mov ecx, 8
    movsx eax, si
    mov edx, dword ptr [esp + 0x10]
    mov byte ptr [edi], al
    {noimm8s} mov eax, 0x7c
    sub ecx, edx
    {noimm8s} mov edx, 0x3cf
    shl eax, cl
engine_at_11fea:
    mov edi, ebp
    out dx, al
    mov al, byte ptr [edi]
    movsx eax, si
    mov byte ptr [edi], al
engine_at_11ff4:
    xor eax, eax
    mov al, byte ptr [esp + 0x2c]
    mov ecx, dword ptr [esp + 0xc]
    shl eax, 3
    mov edi, dword ptr [esp + 0x1c]
    add eax, ecx
    add eax, edi
    mov cl, byte ptr [eax]
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} mov edx, 8
    and eax, 7
    sub edx, eax
    mov dword ptr [esp + 0x24], edx
    mov edx, dword ptr [esp + 8]
    lea ebp, [ebx + 1]
    cmp edx, 8
    jne engine_at_1206b
    xor edx, edx
    mov dl, cl
    mov dword ptr [esp + 0x10], edx
    mov cl, al
    mov eax, edx
    movsx edx, word ptr [esp + 0x28]
    sar eax, cl
    mov dword ptr [esp + 0x14], edx
    and eax, edx
    {noimm8s} mov edx, 0x3cf
    mov edi, ebx
    out dx, al
    mov al, byte ptr [edi]
    movsx eax, word ptr [esp]
    mov cl, byte ptr [esp + 0x24]
    mov byte ptr [edi], al
    mov eax, dword ptr [esp + 0x10]
    mov edi, dword ptr [esp + 0x14]
    shl eax, cl
    {noimm8s} mov ecx, 0xff
    sub ecx, edi
    and eax, ecx
    jmp engine_at_12098
engine_at_1206b:
    mov ah, cl
    xor edx, edx
    and ah, 0x7c
    mov dl, ah
    mov cl, al
    mov dword ptr [esp + 0x14], edx
    mov eax, edx
    {noimm8s} mov edx, 0x3cf
    sar eax, cl
    mov edi, ebx
    out dx, al
    mov al, byte ptr [edi]
    movsx eax, word ptr [esp]
    mov cl, byte ptr [esp + 0x24]
    mov byte ptr [edi], al
    mov eax, dword ptr [esp + 0x14]
    shl eax, cl
engine_at_12098:
    mov edi, ebp
    out dx, al
    mov al, byte ptr [edi]
    movsx eax, word ptr [esp]
    mov byte ptr [edi], al
    mov ebp, dword ptr [esp + 0xc]
    inc ebp
    add ebx, 0x50
    mov dword ptr [esp + 0xc], ebp
engine_at_120af:
    cmp dword ptr [esp + 0xc], 8
    {disp32} jl engine_at_11f79
engine_at_120ba:
    mov eax, dword ptr [esp + 8]
    add dword ptr [esp + 0x20], eax
    {disp32} jmp engine_at_11e78
engine_at_120c7:
    {noimm8s} mov eax, 5
    {noimm8s} mov edx, 0x3ce
    out dx, al
    {noimm8s} mov edx, 0x3cf
    in al, dx
    {noimm8s} and eax, 0xfc
    out dx, al
    add esp, 0x30
    {disp32} jmp engine_at_1225a
printext256_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push edx
    push ebx
    push ecx
    mov dword ptr [esp + 0x18], eax
    xor eax, eax
    mov al, byte ptr [esp + 0x3c]
    cmp eax, 1
    jne engine_at_12116
    {noimm8s} mov esi, OFFSET FLAT:_smalltextfont
    {noimm8s} mov edi, 4
    mov dword ptr [esp + 0x1c], eax
    mov dword ptr [esp + 0x10], esi
    mov dword ptr [esp + 0x14], edi
    jmp engine_at_1212e
engine_at_12116:
    {noimm8s} mov edx, OFFSET FLAT:_textfont
    {noimm8s} mov ebx, 8
    xor ecx, ecx
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x1c], ecx
engine_at_1212e:
    xor eax, eax
    mov dword ptr [esp + 0xc], eax
    {disp32} jmp engine_at_12242
engine_at_12139:
    mov eax, dword ptr [esp + 0x38]
    add eax, edx
    mov al, byte ptr [eax]
    xor ah, ah
    xor ecx, ecx
    mov dword ptr [esp + 0x24], eax
    mov dword ptr [esp + 0x20], ecx
    {disp32} jmp engine_at_12220
engine_at_12152:
    xor ebx, ebx
    {disp32} jmp engine_at_12212
engine_at_12159:
    movsx eax, word ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 0x20]
    shl eax, 3
    mov esi, dword ptr [esp + 0x10]
    add eax, ecx
    add eax, esi
    mov al, byte ptr [eax]
    {noimm8s} mov ecx, 7
    sub ecx, dword ptr [esp + 0x1c]
    {noimm8s} mov esi, 1
    sub ecx, ebx
    {noimm8s} and eax, 0xff
    shl esi, cl
    and eax, esi
    test eax, eax
    jle engine_at_12192
    mov edi, dword ptr [esp + 4]
    jmp engine_at_121a3
engine_at_12192:
    mov edx, dword ptr [esp]
    test dx, dx
    jl engine_at_1219e
    mov edi, edx
    jmp engine_at_121a3
engine_at_1219e:
    {noimm8s} mov edi, 0xffffffff
engine_at_121a3:
    test di, di
    jl engine_at_12211
    mov esi, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 0x1c]
    add esi, ebp
    mov ebp, dword ptr [esp + 0x18]
    mov edx, dword ptr [_chainnumpages]
    add ebp, ebx
    shl esi, 2
    sub ebp, eax
    cmp edx, 2
    jl engine_at_121fc
    mov ecx, ebp
    {noimm8s} mov eax, 0x100
    and ecx, 3
    shl eax, cl
    {noimm8s} mov edx, 0x3c4
    add eax, 2
    out dx, ax
    movsx eax, di
    mov edi, ebp
    sar edi, 2
    mov ebp, dword ptr [esi + _ylookup]
    mov edx, dword ptr [_chainplace]
    add edi, ebp
    add edi, edx
    jmp engine_at_1220f
engine_at_121fc:
    movsx eax, di
    mov edi, dword ptr [esi + _ylookup]
    mov ecx, dword ptr [_frameplace]
    add edi, ebp
    add edi, ecx
engine_at_1220f:
    mov byte ptr [edi], al
engine_at_12211:
    inc ebx
engine_at_12212:
    cmp ebx, dword ptr [esp + 0x14]
    {disp32} jl engine_at_12159
    inc dword ptr [esp + 0x20]
engine_at_12220:
    cmp dword ptr [esp + 0x20], 8
    {disp32} jl engine_at_12152
    mov eax, dword ptr [esp + 0x14]
    mov edi, dword ptr [esp + 0x18]
    mov ebp, dword ptr [esp + 0xc]
    add edi, eax
    inc ebp
    mov dword ptr [esp + 0x18], edi
    mov dword ptr [esp + 0xc], ebp
engine_at_12242:
    mov eax, dword ptr [esp + 0x38]
    mov edx, dword ptr [esp + 0xc]
    call strlen_
    cmp eax, edx
    {disp32} ja engine_at_12139
engine_at_12257:
    add esp, 0x28
engine_at_1225a:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
krand_:
    push edx
    mov edx, dword ptr [_randomseed]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 2
    add eax, edx
    inc eax
    {noimm8s} and eax, 0xffff
    mov dword ptr [_randomseed], eax
    pop edx
    ret
getzrange_:
    push esi
    push edi
    push ebp
    sub esp, 0x74
    push eax
    push edx
    push ebx
    mov esi, ecx
    test cx, cx
    jge engine_at_122c9
    mov eax, dword ptr [esp + 0x90]
    {noimm8s} mov dword ptr [eax], 0x80000000
    mov eax, dword ptr [esp + 0x94]
    {noimm8s} mov dword ptr [eax], 0xffffffff
    mov eax, dword ptr [esp + 0x98]
    {noimm8s} mov dword ptr [eax], 0x7fffffff
    mov eax, dword ptr [esp + 0x9c]
    {noimm8s} mov dword ptr [eax], 0xffffffff
    {disp32} jmp engine_at_12e06
engine_at_122c9:
    mov eax, dword ptr [esp + 0xa0]
    {noimm8s} add eax, 0x401
    mov dword ptr [esp + 0x70], eax
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [esp + 0x70]
    sub eax, edx
    mov dword ptr [esp + 0x44], eax
    mov eax, dword ptr [esp + 4]
    sub eax, edx
    mov dword ptr [esp + 0x4c], eax
    mov eax, dword ptr [esp + 8]
    add eax, edx
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [esp + 4]
    movsx ecx, cx
    add eax, edx
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x48], eax
    mov eax, ecx
    call getceilzofslope_
    mov edx, dword ptr [esp + 0x90]
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x94]
    lea edi, [ecx + 0x4000]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [eax], edi
    mov eax, ecx
    call getflorzofslope_
    mov edx, dword ptr [esp + 0x98]
    xor ebp, ebp
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x9c]
    mov dword ptr [esp + 0x38], ebp
    mov dword ptr [eax], edi
    {noimm8s} mov edx, 1
    mov word ptr [_clipsectorlist], si
    mov word ptr [_clipsectnum], dx
engine_at_12369:
    mov eax, dword ptr [esp + 0x38]
    movsx edx, word ptr [eax*2 + _clipsectorlist]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    mov dword ptr [esp + 0x54], edx
    xor eax, eax
    mov ebx, dword ptr [esp + 0x54]
    mov ax, word ptr [edx]
    xor edx, edx
    mov dx, word ptr [ebx + 2]
    lea ebx, [eax + edx]
    {noimm8s} mov edx, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x60], eax
    shl eax, 5
    add edx, eax
    mov dword ptr [esp + 0x3c], ebx
    mov dword ptr [esp + 0x58], edx
    {disp32} jmp engine_at_126ec
engine_at_123b9:
    mov ecx, dword ptr [esp + 0x58]
    movsx ecx, word ptr [ecx + 0xa]
    test ecx, ecx
    {disp32} jl engine_at_126d8
    mov eax, dword ptr [esp + 0x58]
    movsx eax, word ptr [eax + 8]
    {noimm8s} mov esi, OFFSET FLAT:_wall
    shl eax, 5
    add esi, eax
    mov eax, dword ptr [esp + 0x58]
    mov ebp, dword ptr [esp + 0x44]
    mov eax, dword ptr [eax]
    mov edi, dword ptr [esi]
    mov dword ptr [esp + 0x68], eax
    cmp eax, ebp
    jge engine_at_123f7
    cmp edi, ebp
    {disp32} jl engine_at_126d8
engine_at_123f7:
    mov eax, dword ptr [esp + 0x68]
    mov edx, dword ptr [esp + 0x40]
    cmp eax, edx
    jle engine_at_1240b
    cmp edi, edx
    {disp32} jg engine_at_126d8
engine_at_1240b:
    mov eax, dword ptr [esp + 0x58]
    mov ebp, dword ptr [esp + 0x4c]
    mov eax, dword ptr [eax + 4]
    mov esi, dword ptr [esi + 4]
    mov dword ptr [esp + 0x6c], eax
    cmp eax, ebp
    jge engine_at_12429
    cmp esi, ebp
    {disp32} jl engine_at_126d8
engine_at_12429:
    mov eax, dword ptr [esp + 0x6c]
    mov edx, dword ptr [esp + 0x48]
    cmp eax, edx
    jle engine_at_1243d
    cmp esi, edx
    {disp32} jg engine_at_126d8
engine_at_1243d:
    mov ebp, dword ptr [esp + 0x68]
    mov ebx, dword ptr [esp + 0x6c]
    mov edx, edi
    mov eax, esi
    sub edx, ebp
    sub eax, ebx
    mov ebx, dword ptr [esp + 4]
    sub ebx, dword ptr [esp + 0x6c]
    imul ebx, edx
    mov ebp, dword ptr [esp + 8]
    sub ebp, dword ptr [esp + 0x68]
    imul ebp, eax
    cmp ebx, ebp
    {disp32} jl engine_at_126d8
    test edx, edx
    jle engine_at_12475
    mov ebx, dword ptr [esp + 0x4c]
    jmp engine_at_12479
engine_at_12475:
    mov ebx, dword ptr [esp + 0x48]
engine_at_12479:
    sub ebx, dword ptr [esp + 0x6c]
    mov ebp, edx
    imul ebp, ebx
    mov dword ptr [esp + 0x28], ebp
    test eax, eax
    jle engine_at_12490
    mov ebx, dword ptr [esp + 0x40]
    jmp engine_at_12494
engine_at_12490:
    mov ebx, dword ptr [esp + 0x44]
engine_at_12494:
    sub ebx, dword ptr [esp + 0x68]
    mov ebp, eax
    imul ebp, ebx
    mov dword ptr [esp + 0x64], ebp
    mov ebx, dword ptr [esp + 0x28]
    cmp ebx, dword ptr [esp + 0x64]
    {disp32} jge engine_at_126d8
    cmp byte ptr [esp + 0xa4], 0
    jne engine_at_124d1
    mov ebx, dword ptr [esp + 0x58]
    mov bx, word ptr [ebx + 0x14]
    xor bh, bh
    and bl, 1
    movsx ebx, bx
    test ebx, ebx
    {disp32} jne engine_at_126d8
engine_at_124d1:
    xor ebx, ebx
    mov bl, byte ptr [esp + 0xa4]
    cmp ebx, 1
    jne engine_at_124f7
    mov ebx, dword ptr [esp + 0x58]
    mov bx, word ptr [ebx + 0x14]
    xor bh, bh
    and bl, 0x40
    movsx ebx, bx
    test ebx, ebx
    {disp32} jne engine_at_126d8
engine_at_124f7:
    mov ebp, ecx
    shl ebp, 3
    add ebp, ecx
    shl ebp, 2
    {noimm8s} mov ebx, OFFSET FLAT:_sector
    add ebp, ecx
    add ebx, ebp
    mov dword ptr [esp + 0x54], ebx
    mov bx, word ptr [_editstatus]
    test bx, bx
    jne engine_at_1257a
    mov ebx, dword ptr [esp + 0x54]
    mov bl, byte ptr [ebx + 0x1a]
    and bl, 1
    {noimm8s} and ebx, 0xff
    jne engine_at_1254a
    mov ebx, dword ptr [esp + 0x54]
    mov ebx, dword ptr [ebx + 0xc]
    {noimm8s} add ebx, 0x300
    mov dword ptr [esp + 0x30], ebx
    mov ebx, dword ptr [esp]
    cmp ebx, dword ptr [esp + 0x30]
    {disp32} jle engine_at_126d8
engine_at_1254a:
    mov ebx, dword ptr [esp + 0x54]
    mov bl, byte ptr [ebx + 0x1b]
    and bl, 1
    {noimm8s} and ebx, 0xff
    jne engine_at_1257a
    mov ebx, dword ptr [esp + 0x54]
    mov ebx, dword ptr [ebx + 0x10]
    {noimm8s} sub ebx, 0x300
    mov dword ptr [esp + 0x30], ebx
    mov ebx, dword ptr [esp]
    cmp ebx, dword ptr [esp + 0x30]
    {disp32} jge engine_at_126d8
engine_at_1257a:
    movsx ebx, word ptr [_clipsectnum]
    dec ebx
    mov dword ptr [esp + 0x70], ebx
    jmp engine_at_1259b
engine_at_12588:
    movsx ebp, word ptr [ebx*2 + _clipsectorlist]
    cmp ebp, ecx
    je engine_at_125a3
    lea ebp, [ebx - 1]
    mov dword ptr [esp + 0x70], ebp
engine_at_1259b:
    mov ebx, dword ptr [esp + 0x70]
    test ebx, ebx
    jge engine_at_12588
engine_at_125a3:
    cmp dword ptr [esp + 0x70], 0
    jge engine_at_125cc
    mov bx, word ptr [_clipsectnum]
    mov dword ptr [esp + 0x78], ebx
    movsx ebx, bx
    mov word ptr [ebx*2 + _clipsectorlist], cx
    mov ebx, dword ptr [esp + 0x78]
    inc ebx
    mov word ptr [_clipsectnum], bx
engine_at_125cc:
    mov ebx, dword ptr [esp + 0x44]
    mov ebp, dword ptr [esp + 0x68]
    {noimm8s} add ebx, 0x400
    cmp ebx, ebp
    jle engine_at_125e6
    cmp edi, ebx
    {disp32} jl engine_at_126d8
engine_at_125e6:
    mov ebx, dword ptr [esp + 0x40]
    mov ebp, dword ptr [esp + 0x68]
    {noimm8s} sub ebx, 0x400
    cmp ebx, ebp
    jge engine_at_12600
    cmp edi, ebx
    {disp32} jg engine_at_126d8
engine_at_12600:
    mov ebx, dword ptr [esp + 0x4c]
    mov edi, dword ptr [esp + 0x6c]
    {noimm8s} add ebx, 0x400
    cmp ebx, edi
    jle engine_at_1261a
    cmp esi, ebx
    {disp32} jl engine_at_126d8
engine_at_1261a:
    mov ebx, dword ptr [esp + 0x48]
    mov ebp, dword ptr [esp + 0x6c]
    {noimm8s} sub ebx, 0x400
    cmp ebx, ebp
    jge engine_at_12634
    cmp esi, ebx
    {disp32} jg engine_at_126d8
engine_at_12634:
    mov ebx, edx
    shl ebx, 0xa
    test edx, edx
    jle engine_at_12643
    add dword ptr [esp + 0x28], ebx
    jmp engine_at_12647
engine_at_12643:
    sub dword ptr [esp + 0x28], ebx
engine_at_12647:
    mov edx, eax
    shl edx, 0xa
    test eax, eax
    jle engine_at_12656
    sub dword ptr [esp + 0x64], edx
    jmp engine_at_1265a
engine_at_12656:
    add dword ptr [esp + 0x64], edx
engine_at_1265a:
    mov eax, dword ptr [esp + 0x28]
    cmp eax, dword ptr [esp + 0x64]
    jge engine_at_126d8
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [esp + 0x90]
    mov eax, dword ptr [eax + 0xc]
    cmp eax, dword ptr [edx]
    jle engine_at_1269e
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    movsx eax, cx
    call getceilzofslope_
    mov edx, dword ptr [esp + 0x90]
    mov dword ptr [edx], eax
    mov edx, dword ptr [esp + 0x94]
    lea eax, [ecx + 0x4000]
    mov dword ptr [edx], eax
engine_at_1269e:
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [esp + 0x98]
    mov eax, dword ptr [eax + 0x10]
    cmp eax, dword ptr [edx]
    jge engine_at_126d8
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    movsx eax, cx
    call getflorzofslope_
    mov edx, dword ptr [esp + 0x98]
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x9c]
    {noimm8s} add ecx, 0x4000
    mov dword ptr [eax], ecx
engine_at_126d8:
    mov edi, dword ptr [esp + 0x60]
    mov ebp, dword ptr [esp + 0x58]
    inc edi
    add ebp, 0x20
    mov dword ptr [esp + 0x60], edi
    mov dword ptr [esp + 0x58], ebp
engine_at_126ec:
    mov eax, dword ptr [esp + 0x60]
    cmp eax, dword ptr [esp + 0x3c]
    {disp32} jl engine_at_123b9
    mov ebx, dword ptr [esp + 0x38]
    inc ebx
    movsx eax, word ptr [_clipsectnum]
    mov dword ptr [esp + 0x38], ebx
    cmp eax, ebx
    {disp32} jg engine_at_12369
    xor esi, esi
    mov dword ptr [esp + 0x70], esi
    {disp32} jmp engine_at_12df3
engine_at_1271d:
    movsx eax, word ptr [edx*2 + _clipsectorlist]
    movsx eax, word ptr [eax*2 + _headspritesect]
    {disp32} jmp engine_at_12ddf
engine_at_12732:
    imul ebp, ebx, 0x2b
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    mov ax, word ptr [ebp + 0xc]
    mov bh, byte ptr [esp + 0xa4]
    mov dword ptr [esp + 0x74], eax
    test bh, bh
    jne engine_at_12757
    xor ah, ah
    and al, 1
    cwde
    test eax, eax
    jne engine_at_1277b
engine_at_12757:
    xor eax, eax
    mov al, byte ptr [esp + 0xa4]
    cmp eax, 1
    {disp32} jne engine_at_12dd3
    mov eax, dword ptr [esp + 0x74]
    xor al, al
    and ah, 1
    cwde
    test eax, eax
    {disp32} je engine_at_12dd3
engine_at_1277b:
    mov ebx, dword ptr [esp + 0x74]
    {disp8} mov eax, dword ptr [ebp]
    xor cl, cl
    mov dword ptr [esp + 0x68], eax
    mov byte ptr [esp + 0x7c], cl
    xor bh, bh
    mov eax, dword ptr [ebp + 4]
    and bl, 0x30
    mov dword ptr [esp + 0x6c], eax
    cmp bx, 0x10
    jb engine_at_127b3
    {disp32} jbe engine_at_12879
    cmp bx, 0x20
    {disp32} je engine_at_129ea
    {disp32} jmp engine_at_12d76
engine_at_127b3:
    test bx, bx
    {disp32} jne engine_at_12d76
    xor eax, eax
    mov al, byte ptr [ebp + 0x10]
    mov edx, dword ptr [esp + 0xa0]
    shl eax, 2
    add eax, edx
    lea ecx, [eax + 1]
    mov ebx, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 0x68]
    sub eax, ebx
    test eax, eax
    jns engine_at_127e0
    neg eax
engine_at_127e0:
    cmp eax, ecx
    {disp32} jg engine_at_12d76
    mov eax, dword ptr [esp + 0x6c]
    sub eax, dword ptr [esp + 4]
    test eax, eax
    jns engine_at_127f6
    neg eax
engine_at_127f6:
    cmp eax, ecx
    {disp32} jg engine_at_12d76
    mov eax, dword ptr [ebp + 8]
    mov dword ptr [esp + 0x2c], eax
    movsx eax, word ptr [ebp + 0x15]
    movsx ecx, word ptr [eax*2 + _tilesizy]
    xor eax, eax
    mov al, byte ptr [ebp + 0x12]
    imul ecx, eax
    mov eax, dword ptr [esp + 0x74]
    xor ah, ah
    and al, 0x80
    cwde
    add ecx, ecx
    test eax, eax
    je engine_at_1282c
    add dword ptr [esp + 0x2c], ecx
engine_at_1282c:
    movsx eax, word ptr [ebp + 0x15]
    shl eax, 2
    test byte ptr [eax + _picanm + 2], 0xff
    je engine_at_12862
    mov eax, dword ptr [eax + _picanm]
    sar eax, 0x10
    xor edx, edx
    {noimm8s} and eax, 0xff
    mov dl, byte ptr [ebp + 0x12]
    movsx eax, al
    imul eax, edx
    mov ebp, dword ptr [esp + 0x2c]
    shl eax, 2
    sub ebp, eax
    mov dword ptr [esp + 0x2c], ebp
engine_at_12862:
    mov eax, dword ptr [esp + 0x2c]
    add ecx, ecx
    mov bh, 1
    sub eax, ecx
    mov byte ptr [esp + 0x7c], bh
engine_at_12870:
    mov dword ptr [esp + 0x50], eax
    {disp32} jmp engine_at_12d76
engine_at_12879:
    movsx ebx, word ptr [ebp + 0x15]
    mov eax, dword ptr [ebx*4 + _picanm]
    sar eax, 8
    {noimm8s} and eax, 0xff
    movsx edx, al
    movsx eax, byte ptr [ebp + 0x13]
    add eax, edx
    mov edx, dword ptr [esp + 0x74]
    xor dh, dh
    and dl, 4
    movsx edx, dx
    test edx, edx
    jle engine_at_128a7
    neg eax
engine_at_128a7:
    xor edx, edx
    mov dl, byte ptr [ebp + 0x11]
    movsx ecx, word ptr [ebp + 0x17]
    mov dword ptr [esp + 0x20], edx
    mov edx, ecx
    {noimm8s} and edx, 0x7ff
    mov esi, dword ptr [esp + 0x20]
    movsx edx, word ptr [edx*2 + _sintable]
    imul esi, edx
    lea edx, [ecx + 0x600]
    {noimm8s} and edx, 0x7ff
    mov ecx, dword ptr [esp + 0x20]
    movsx edx, word ptr [edx*2 + _sintable]
    imul ecx, edx
    movsx edx, word ptr [ebx*2 + _tilesizx]
    mov dword ptr [esp + 0x64], ecx
    mov ecx, edx
    sar ecx, 1
    add ecx, eax
    mov ebx, ecx
    mov eax, esi
    mov dword ptr [esp + 0x20], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x68]
    sub ebx, eax
    mov dword ptr [esp + 0x28], esi
    mov dword ptr [esp + 0x68], ebx
    mov eax, esi
    mov ebx, dword ptr [esp + 0x20]
    mov edi, dword ptr [esp + 0x68]
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, ecx
    add edi, eax
    mov eax, dword ptr [esp + 0x64]
    mov ecx, dword ptr [esp + 0x6c]
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x20]
    sub ecx, eax
    mov eax, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x6c], ecx
    imul ebx
    shrd eax, edx, 0x10
    lea esi, [ecx + eax]
    mov eax, dword ptr [esp + 0xa0]
    inc eax
    push eax
    push esi
    mov ebx, dword ptr [esp + 0x70]
    push edi
    mov edx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x14]
    call clipinsideboxline_
    test eax, eax
    {disp32} je engine_at_12d76
    mov eax, dword ptr [ebp + 8]
    mov dword ptr [esp + 0x2c], eax
    movsx eax, word ptr [ebp + 0x15]
    movsx edx, word ptr [eax*2 + _tilesizy]
    xor eax, eax
    mov al, byte ptr [ebp + 0x12]
    mov ecx, eax
    imul ecx, edx
    mov eax, dword ptr [esp + 0x74]
    xor ah, ah
    and al, 0x80
    cwde
    add ecx, ecx
    test eax, eax
    je engine_at_129a1
    add dword ptr [esp + 0x2c], ecx
engine_at_129a1:
    movsx eax, word ptr [ebp + 0x15]
    shl eax, 2
    test byte ptr [eax + _picanm + 2], 0xff
    je engine_at_129d7
    mov eax, dword ptr [eax + _picanm]
    sar eax, 0x10
    {noimm8s} and eax, 0xff
    movsx edx, al
    xor eax, eax
    mov al, byte ptr [ebp + 0x12]
    imul eax, edx
    mov edi, dword ptr [esp + 0x2c]
    shl eax, 2
    sub edi, eax
    mov dword ptr [esp + 0x2c], edi
engine_at_129d7:
    mov eax, dword ptr [esp + 0x2c]
    add ecx, ecx
    mov dh, 1
    sub eax, ecx
    mov byte ptr [esp + 0x7c], dh
    {disp32} jmp engine_at_12870
engine_at_129ea:
    mov eax, dword ptr [ebp + 8]
    mov dword ptr [esp + 0x2c], eax
    mov dword ptr [esp + 0x50], eax
    mov eax, dword ptr [esp + 0x74]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je engine_at_12a31
    mov eax, dword ptr [esp + 0x74]
    xor ah, ah
    and al, 8
    cwde
    test eax, eax
    sete al
    mov edi, dword ptr [esp + 0x2c]
    mov edx, eax
    mov eax, dword ptr [esp]
    {noimm8s} and edx, 0xff
    cmp eax, edi
    setg al
    {noimm8s} and eax, 0xff
    cmp eax, edx
    {disp32} je engine_at_12dd3
engine_at_12a31:
    movsx ebx, word ptr [ebp + 0x15]
    mov eax, dword ptr [ebx*4 + _picanm]
    sar eax, 8
    mov edx, dword ptr [ebx*4 + _picanm]
    {noimm8s} and eax, 0xff
    sar edx, 0x10
    movsx ecx, al
    movsx eax, byte ptr [ebp + 0x13]
    {noimm8s} and edx, 0xff
    add eax, ecx
    movsx ecx, dl
    movsx edx, byte ptr [ebp + 0x14]
    add edx, ecx
    mov ecx, dword ptr [esp + 0x74]
    xor ch, ch
    and cl, 4
    movsx ecx, cx
    test ecx, ecx
    jle engine_at_12a78
    neg eax
engine_at_12a78:
    mov ecx, dword ptr [esp + 0x74]
    xor ch, ch
    and cl, 8
    movsx ecx, cx
    test ecx, ecx
    jle engine_at_12a8a
    neg edx
engine_at_12a8a:
    movsx esi, word ptr [ebp + 0x17]
    lea ecx, [esi + 0x200]
    movsx esi, word ptr [esi*2 + _sintable]
    mov dword ptr [esp + 0x1c], esi
    movsx esi, word ptr [ebx*2 + _tilesizx]
    movsx ebx, word ptr [ebx*2 + _tilesizy]
    mov dword ptr [esp + 0x14], ebx
    xor ebx, ebx
    mov bl, byte ptr [ebp + 0x12]
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 0xc], ebx
    mov ebx, dword ptr [esp + 0x18]
    sar ebx, 1
    movzx esi, byte ptr [ebp + 0x11]
    add eax, ebx
    mov ebx, esi
    imul ebx, eax
    mov eax, dword ptr [esp + 0x14]
    sar eax, 1
    add eax, edx
    mov edx, dword ptr [esp + 0xc]
    imul edx, eax
    {noimm8s} and ecx, 0x7ff
    movsx ecx, word ptr [ecx*2 + _sintable]
    mov dword ptr [esp + 0x10], esi
    mov esi, ecx
    mov dword ptr [esp + 0x28], ebx
    mov eax, dword ptr [esp + 0x1c]
    mov edi, edx
    mov dword ptr [esp + 0x64], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0x68]
    mov edi, dword ptr [esp + 0x28]
    mov esi, ecx
    sub eax, edx
    neg esi
    add ebx, eax
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 0x68], ebx
    mov ebx, dword ptr [esp + 0x64]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov esi, dword ptr [esp + 4]
    mov edi, dword ptr [esp + 0x6c]
    sub eax, esi
    mov edx, dword ptr [esp + 0x10]
    add edi, eax
    mov eax, dword ptr [esp + 0x18]
    imul eax, edx
    mov dword ptr [esp + 0x6c], edi
    mov dword ptr [esp + 0x20], eax
    mov ebx, eax
    mov eax, dword ptr [esp + 0x1c]
    mov edi, dword ptr [esp + 0x68]
    imul ebx
    shrd eax, edx, 0x10
    sub edi, eax
    mov eax, ecx
    mov esi, dword ptr [esp + 0x6c]
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0xc]
    add esi, eax
    mov eax, dword ptr [esp + 0x14]
    imul eax, ebx
    mov dword ptr [esp + 0x20], eax
    mov ebx, eax
    mov eax, ecx
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    neg ecx
    lea eax, [edi + ecx]
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 0x68]
    add eax, ecx
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x1c]
    imul ebx
    shrd eax, edx, 0x10
    mov ecx, eax
    neg ecx
    lea eax, [esi + ecx]
    mov dword ptr [esp + 0x5c], eax
    add ecx, dword ptr [esp + 0x6c]
    mov eax, dword ptr [esp + 0xa0]
    add eax, 4
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} add eax, 0x100
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp + 0x30]
    cwde
    imul ebx
    shrd eax, edx, 0xe
    mov dword ptr [esp + 0x30], eax
    movsx eax, word ptr [ebp + 0x17]
    {noimm8s} sub eax, 0x100
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    cwde
    mov ebp, dword ptr [esp + 0x34]
    imul ebx
    shrd eax, edx, 0xe
    mov edx, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x68]
    sub edi, eax
    add ebx, edx
    sub ebp, edx
    mov edx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0x68], ebx
    mov dword ptr [esp + 0x34], ebp
    mov ebx, dword ptr [esp + 0x6c]
    add edx, eax
    mov ebp, dword ptr [esp + 0x30]
    mov dword ptr [esp + 0x24], edx
    add ebx, eax
    add esi, ebp
    mov edx, dword ptr [esp + 0x5c]
    sub ecx, ebp
    sub edx, eax
    mov eax, ebx
    mov dword ptr [esp + 0x6c], ebx
    xor eax, esi
    mov dword ptr [esp + 0x5c], edx
    test eax, eax
    jge engine_at_12c93
    mov eax, dword ptr [esp + 0x68]
    xor eax, edi
    test eax, eax
    jge engine_at_12c87
    mov edx, dword ptr [esp + 0x68]
    imul edx, esi
    mov eax, ebx
    imul eax, edi
    cmp edx, eax
    setl al
    cmp esi, ebx
    setg ah
    xor al, ah
    xor byte ptr [esp + 0x7c], al
    jmp engine_at_12c93
engine_at_12c87:
    cmp dword ptr [esp + 0x68], 0
    jl engine_at_12c93
    xor byte ptr [esp + 0x7c], 1
engine_at_12c93:
    mov eax, dword ptr [esp + 0x5c]
    xor eax, esi
    test eax, eax
    jge engine_at_12cd8
    mov eax, dword ptr [esp + 0x34]
    xor eax, edi
    test eax, eax
    jge engine_at_12ccf
    mov ebx, dword ptr [esp + 0x5c]
    imul edi, ebx
    mov eax, dword ptr [esp + 0x34]
    imul eax, esi
    cmp edi, eax
    setl al
    mov ah, al
    cmp esi, ebx
    setl al
    mov dh, byte ptr [esp + 0x7c]
    xor al, ah
    xor dh, al
    mov byte ptr [esp + 0x7c], dh
    jmp engine_at_12cd8
engine_at_12ccf:
    test edi, edi
    jl engine_at_12cd8
    xor byte ptr [esp + 0x7c], 1
engine_at_12cd8:
    mov eax, dword ptr [esp + 0x5c]
    xor eax, ecx
    test eax, eax
    jge engine_at_12d26
    mov eax, dword ptr [esp + 0x34]
    mov ebp, dword ptr [esp + 0x24]
    xor eax, ebp
    test eax, eax
    jge engine_at_12d1a
    mov edx, dword ptr [esp + 0x34]
    imul edx, ecx
    mov ebx, dword ptr [esp + 0x5c]
    mov eax, ebp
    imul eax, ebx
    cmp edx, eax
    setl al
    mov ah, al
    cmp ecx, ebx
    setg al
    mov bh, byte ptr [esp + 0x7c]
    xor al, ah
    xor bh, al
    mov byte ptr [esp + 0x7c], bh
    jmp engine_at_12d26
engine_at_12d1a:
    cmp dword ptr [esp + 0x34], 0
    jl engine_at_12d26
    xor byte ptr [esp + 0x7c], 1
engine_at_12d26:
    mov eax, dword ptr [esp + 0x6c]
    xor eax, ecx
    test eax, eax
    jge engine_at_12d76
    mov eax, dword ptr [esp + 0x24]
    mov edi, dword ptr [esp + 0x68]
    xor eax, edi
    test eax, eax
    jge engine_at_12d6a
    mov edx, dword ptr [esp + 0x24]
    imul edx, dword ptr [esp + 0x6c]
    mov eax, edi
    imul eax, ecx
    cmp edx, eax
    setl al
    mov edx, dword ptr [esp + 0x6c]
    mov ah, al
    cmp ecx, edx
    setl al
    mov ch, byte ptr [esp + 0x7c]
    xor al, ah
    xor ch, al
    mov byte ptr [esp + 0x7c], ch
    jmp engine_at_12d76
engine_at_12d6a:
    cmp dword ptr [esp + 0x24], 0
    jl engine_at_12d76
    xor byte ptr [esp + 0x7c], 1
engine_at_12d76:
    cmp byte ptr [esp + 0x7c], 0
    je engine_at_12dd3
    mov eax, dword ptr [esp]
    mov edx, dword ptr [esp + 0x2c]
    cmp eax, edx
    jle engine_at_12da9
    mov eax, edx
    mov edx, dword ptr [esp + 0x90]
    cmp eax, dword ptr [edx]
    jle engine_at_12da9
    mov dword ptr [edx], eax
    mov eax, dword ptr [esp + 0x60]
    mov edx, dword ptr [esp + 0x94]
    {noimm8s} add eax, 0xc000
    mov dword ptr [edx], eax
engine_at_12da9:
    mov eax, dword ptr [esp]
    mov ecx, dword ptr [esp + 0x50]
    cmp eax, ecx
    jge engine_at_12dd3
    mov edx, dword ptr [esp + 0x98]
    cmp ecx, dword ptr [edx]
    jge engine_at_12dd3
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [edx], ecx
    mov edx, dword ptr [esp + 0x9c]
    {noimm8s} add eax, 0xc000
    mov dword ptr [edx], eax
engine_at_12dd3:
    mov eax, dword ptr [esp + 0x60]
    movsx eax, word ptr [eax*2 + _nextspritesect]
engine_at_12ddf:
    mov dword ptr [esp + 0x60], eax
    mov ebx, dword ptr [esp + 0x60]
    test ebx, ebx
    {disp32} jge engine_at_12732
    inc dword ptr [esp + 0x70]
engine_at_12df3:
    mov edx, dword ptr [esp + 0x70]
    movsx eax, word ptr [_clipsectnum]
    cmp eax, edx
    {disp32} jg engine_at_1271d
engine_at_12e06:
    {noimm8s} add esp, 0x80
    {disp32} jmp engine_at_edd5
makeradarang_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    push eax
    {noimm8s} mov eax, 0x140
    mov ebx, dword ptr [_xdimen]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    xor esi, esi
    xor ecx, ecx
    mov dword ptr [esp + 4], eax
    jmp engine_at_12e87
engine_at_12e3d:
    mov ebx, dword ptr [esp + 4]
    mov eax, esi
    mov edi, esi
    {noimm8s} and eax, 0xffff
    sar edi, 0x10
    add esi, ebx
    test eax, eax
    je engine_at_12e71
    movsx ebx, word ptr [edi*2 + _radarang + 2]
    movsx edx, word ptr [edi*2 + _radarang]
    sub ebx, edx
    mov edx, ebx
    mov ebx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
engine_at_12e71:
    movsx edx, word ptr [edi*2 + _radarang]
    add eax, edx
    inc ecx
    sar eax, 6
    mov word ptr [ecx*2 + _thewall + 4094], ax
engine_at_12e87:
    cmp ecx, dword ptr [esp]
    jl engine_at_12e3d
    add esp, 8
    {disp32} jmp engine_at_630a
setview_:
    push esi
    push edi
    mov esi, eax
    shl esi, 0xc
    mov dword ptr [_windowx1], eax
    mov dword ptr [_wx1], esi
    mov esi, edx
    mov dword ptr [_windowy1], edx
    shl esi, 0xc
    mov dword ptr [_windowx2], ebx
    mov dword ptr [_wy1], esi
    lea esi, [ebx + 1]
    mov dword ptr [_windowy2], ecx
    shl esi, 0xc
    sub ebx, eax
    mov dword ptr [_wx2], esi
    inc ebx
    lea esi, [ecx + 1]
    mov eax, ebx
    shl esi, 0xc
    sar eax, 1
    sub ecx, edx
    mov dword ptr [_wy2], esi
    mov dword ptr [_halfxdimen], eax
    inc ecx
    mov esi, dword ptr [_xdimen]
    mov dword ptr [_ydimen], ecx
    mov dword ptr [_xdimen], ebx
    cmp esi, ebx
    je engine_at_12f07
    mov eax, ebx
    call makeradarang_
engine_at_12f07:
    mov edx, dword ptr [_xdim]
    mov ebx, edx
    shl ebx, 2
    sub ebx, edx
    shl ebx, 3
    add ebx, edx
    mov edx, dword ptr [_ydim]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl ebx, 3
    shl eax, 6
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    call setaspect_
    xor eax, eax
    jmp engine_at_12f5b
engine_at_12f43:
    inc eax
    {noimm8s} mov ebx, 1
    xor ecx, ecx
    mov word ptr [eax*2 + _show2dwall + 1022], bx
    mov word ptr [eax*2 + _prevspritesect + 8190], cx
engine_at_12f5b:
    mov ebx, dword ptr [_windowx1]
    cmp eax, ebx
    jl engine_at_12f43
    mov ecx, dword ptr [_windowx2]
    mov eax, ebx
    jmp engine_at_12f8f
engine_at_12f6f:
    mov bx, word ptr [_windowy1]
    mov word ptr [eax*2 + _startumost], bx
    mov bx, word ptr [_windowy2]
    inc eax
    inc ebx
    mov word ptr [eax*2 + _prevspritesect + 8190], bx
engine_at_12f8f:
    cmp eax, ecx
    jle engine_at_12f6f
    lea eax, [ecx + 1]
    jmp engine_at_12fb0
engine_at_12f98:
    inc eax
    {noimm8s} mov esi, 1
    xor edi, edi
    mov word ptr [eax*2 + _show2dwall + 1022], si
    mov word ptr [eax*2 + _prevspritesect + 8190], di
engine_at_12fb0:
    mov esi, dword ptr [_xdim]
    cmp eax, esi
    jl engine_at_12f98
    mov edx, dword ptr [_windowy1]
    imul edx, esi
    mov eax, dword ptr [_windowx1]
    add edx, eax
    mov dword ptr [_viewoffset], edx
    pop edi
    pop esi
    ret
setaspect_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edx, 1
    {noimm8s} mov ecx, 0x140
    mov esi, dword ptr [_xyaspect]
    mov ebx, eax
    mov dword ptr [_yxaspect], eax
    xor eax, eax
    idiv ebx
    mov ebx, dword ptr [_yxaspect]
    mov dword ptr [_xyaspect], eax
    mov eax, dword ptr [_xdimen]
    imul ebx
    idiv ecx
    mov ecx, dword ptr [_xdimen]
    mov ebx, dword ptr [_xyaspect]
    mov dword ptr [_xdimenscale], eax
    {noimm8s} mov eax, 0x140
    imul ebx
    idiv ecx
    mov edx, dword ptr [_xyaspect]
    mov dword ptr [_xdimscale], eax
    cmp esi, edx
    {disp32} je engine_at_630a
    mov edi, edx
    shl edi, 2
    add edi, edx
    shl edi, 6
    {noimm8s} mov eax, 0x20000
    mov ebx, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1c
    shl eax, 0x1c
    idiv ebx
    mov ecx, dword ptr [_horizlookup2]
    mov ebx, eax
    mov eax, dword ptr [_horizycent]
    mov dword ptr [ecx + eax*4 - 4], ebx
    mov ebx, dword ptr [_ydim]
    mov eax, ebx
    shl eax, 2
    sub eax, ebx
    lea ecx, [eax - 1]
    jmp engine_at_130cd
engine_at_13076:
    mov ebx, dword ptr [_horizycent]
    dec ebx
    cmp ecx, ebx
    je engine_at_130cc
    mov eax, ecx
    sub eax, ebx
    mov ebx, eax
    {noimm8s} mov eax, 1
    mov esi, ecx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1c
    shl eax, 0x1c
    idiv ebx
    mov ebx, dword ptr [_horizlookup]
    mov dword ptr [ebx + esi*4], eax
    mov eax, dword ptr [_horizlookup]
    mov eax, dword ptr [eax + esi*4]
    mov ebx, edi
    test eax, eax
    jns engine_at_130b5
    neg eax
engine_at_130b5:
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov ebx, dword ptr [_horizlookup2]
    mov dword ptr [ebx + esi*4], eax
engine_at_130cc:
    dec ecx
engine_at_130cd:
    test ecx, ecx
    jge engine_at_13076
    {disp32} jmp engine_at_630a
precache_:
    push ebx
    push edx
    xor edx, edx
    jmp engine_at_1311f
engine_at_130dc:
    mov eax, edx
    shl eax, 3
    mov ebx, edx
    add eax, edx
    mov ax, word ptr [ebx + eax*4 + _sector + 4]
    cwde
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_130fd
    call loadtile_
engine_at_130fd:
    mov eax, edx
    shl eax, 3
    mov ebx, edx
    add eax, edx
    mov ax, word ptr [ebx + eax*4 + _sector + 6]
    cwde
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_1311e
    call loadtile_
engine_at_1311e:
    inc edx
engine_at_1311f:
    movsx eax, word ptr [_numsectors]
    cmp edx, eax
    jl engine_at_130dc
    xor edx, edx
    jmp engine_at_1314b
engine_at_1312e:
    mov eax, edx
    shl eax, 5
    mov ax, word ptr [eax + _wall + 14]
    cwde
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_1314a
    call loadtile_
engine_at_1314a:
    inc edx
engine_at_1314b:
    movsx eax, word ptr [_numwalls]
    cmp edx, eax
    jl engine_at_1312e
    xor edx, edx
    jmp engine_at_13184
engine_at_1315a:
    imul eax, edx, 0x2b
    movsx ebx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp ebx, 0x400
    jge engine_at_13183
    mov ax, word ptr [eax + _sprite + 21]
    cwde
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_13183
    call loadtile_
engine_at_13183:
    inc edx
engine_at_13184:
    {noimm8s} cmp edx, 0x1000
    jl engine_at_1315a
    pop edx
    pop ebx
    ret
rotatesprite_:
    push esi
    push edi
    push ebp
    sub esp, 0x6c
    mov edi, eax
    mov dword ptr [esp + 0x30], edx
    mov dword ptr [esp + 0x34], ebx
    cmp ebx, 0x10
    {disp32} jle engine_at_139db
    movsx eax, word ptr [esp + 0x7c]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_131c5
    {noimm8s} mov edx, 0xffffc000
    call animateoffs_
    add dword ptr [esp + 0x7c], eax
engine_at_131c5:
    movsx edx, word ptr [esp + 0x7c]
    lea eax, [edx + edx]
    movsx ebx, word ptr [eax + _tilesizx]
    mov dword ptr [esp + 0x2c], ebx
    test ebx, ebx
    {disp32} jle engine_at_139db
    movsx eax, word ptr [eax + _tilesizy]
    mov dword ptr [esp + 0x48], eax
    test eax, eax
    {disp32} jle engine_at_139db
    mov al, byte ptr [esp + 0x88]
    and al, 0x10
    {noimm8s} and eax, 0xff
    je engine_at_1320f
    xor ebp, ebp
    mov dword ptr [esp + 0x24], ebp
    mov dword ptr [esp + 0x28], ebp
    jmp engine_at_1324e
engine_at_1320f:
    mov eax, edx
    mov edx, dword ptr [edx*4 + _picanm]
    sar edx, 8
    {noimm8s} and edx, 0xff
    mov eax, dword ptr [eax*4 + _picanm]
    movsx ebx, dl
    mov edx, dword ptr [esp + 0x2c]
    sar eax, 0x10
    sar edx, 1
    {noimm8s} and eax, 0xff
    add ebx, edx
    mov edx, dword ptr [esp + 0x48]
    movsx eax, al
    sar edx, 1
    add eax, edx
    mov dword ptr [esp + 0x24], ebx
    mov dword ptr [esp + 0x28], eax
engine_at_1324e:
    movsx eax, cx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    and ch, 7
    mov dword ptr [esp + 0x1c], eax
    movsx eax, cx
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0x20], eax
    mov al, byte ptr [esp + 0x88]
    and al, 2
    {noimm8s} and eax, 0xff
    {disp32} je engine_at_13352
    mov al, byte ptr [esp + 0x88]
    mov esi, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x98]
    xor edx, edx
    and al, 8
    mov ecx, dword ptr [esp + 0x94]
    mov dl, al
    mov eax, dword ptr [esp + 0x90]
    {noimm8s} sub esi, 0x640000
    add eax, ebx
    mov ebx, dword ptr [esp + 0x8c]
    mov dword ptr [esp + 0x18], eax
    lea eax, [edi - 0xa00000]
    add ebx, ecx
    test edx, edx
    jne engine_at_13304
    mov ebp, dword ptr [_xdimenscale]
    lea edi, [ebx + 1]
    mov ecx, dword ptr [esp + 0x18]
    mov ebx, ebp
    shl edi, 0xf
    imul ebx
    shrd eax, edx, 0x10
    inc ecx
    add edi, eax
    mov eax, esi
    shl ecx, 0xf
    imul ebx
    shrd eax, edx, 0x10
    add ecx, eax
    mov eax, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x30], ecx
    jmp engine_at_13348
engine_at_13304:
    {noimm8s} mov ecx, 0x140
    lea edi, [ebx + 2]
    mov ebp, dword ptr [esp + 0x18]
    mov ebx, dword ptr [_xdim]
    shl edi, 0xf
    imul ebx
    idiv ecx
    mov ebx, dword ptr [_yxaspect]
    add edi, eax
    mov eax, dword ptr [_xdim]
    add ebp, 2
    imul ebx
    idiv ecx
    mov ebx, eax
    mov eax, esi
    shl ebp, 0xf
    imul ebx
    shrd eax, edx, 0x10
    add ebp, eax
    mov eax, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x30], ebp
engine_at_13348:
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [esp + 0x34], eax
engine_at_13352:
    mov ebx, dword ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x1c]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_xyaspect]
    mov esi, eax
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [esp + 0x20]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_xyaspect]
    mov ecx, eax
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [esp + 0x24]
    imul edx, ecx
    mov dword ptr [esp + 0x3c], eax
    mov eax, dword ptr [esp + 0x28]
    imul eax, esi
    imul ecx, dword ptr [esp + 0x2c]
    add eax, edx
    mov edx, dword ptr [esp + 0x30]
    sub edx, eax
    mov dword ptr [_ry1], edx
    lea eax, [edx + ecx]
    mov dword ptr [_ry1 + 4], eax
    imul esi, dword ptr [esp + 0x48]
    lea eax, [edx + esi]
    mov dword ptr [_ry1 + 12], eax
    mov eax, dword ptr [_ry1 + 4]
    mov edx, dword ptr [_ry1 + 12]
    add edx, eax
    mov eax, dword ptr [_ry1]
    sub edx, eax
    mov eax, dword ptr [esp + 0x90]
    mov ebx, dword ptr [_ry1]
    shl eax, 0x10
    mov dword ptr [_ry1 + 8], edx
    cmp eax, ebx
    jle engine_at_1340e
    cmp eax, dword ptr [_ry1 + 4]
    jle engine_at_1340e
    cmp eax, edx
    jle engine_at_1340e
    cmp eax, dword ptr [_ry1 + 12]
    {disp32} jg engine_at_139db
engine_at_1340e:
    mov eax, dword ptr [esp + 0x98]
    mov edx, dword ptr [_ry1]
    shl eax, 0x10
    cmp eax, edx
    jge engine_at_1343e
    cmp eax, dword ptr [_ry1 + 4]
    jge engine_at_1343e
    cmp eax, dword ptr [_ry1 + 8]
    jge engine_at_1343e
    cmp eax, dword ptr [_ry1 + 12]
    {disp32} jl engine_at_139db
engine_at_1343e:
    mov edx, dword ptr [esp + 0x40]
    imul edx, dword ptr [esp + 0x24]
    mov eax, dword ptr [esp + 0x3c]
    imul eax, dword ptr [esp + 0x28]
    sub edx, eax
    mov ecx, dword ptr [esp + 0x2c]
    sub edi, edx
    mov edx, dword ptr [esp + 0x40]
    imul edx, ecx
    mov esi, dword ptr [esp + 0x48]
    mov dword ptr [_rx1], edi
    lea eax, [edi + edx]
    mov edx, dword ptr [esp + 0x3c]
    imul edx, esi
    mov dword ptr [_rx1 + 4], eax
    mov eax, edi
    sub eax, edx
    mov edx, dword ptr [_rx1 + 4]
    mov dword ptr [_rx1 + 12], eax
    add edx, eax
    mov eax, dword ptr [esp + 0x8c]
    sub edx, edi
    shl eax, 0x10
    mov dword ptr [_rx1 + 8], edx
    cmp eax, edi
    jle engine_at_134bb
    cmp eax, dword ptr [_rx1 + 4]
    jle engine_at_134bb
    cmp eax, dword ptr [_rx1 + 8]
    jle engine_at_134bb
    cmp eax, dword ptr [_rx1 + 12]
    {disp32} jg engine_at_139db
engine_at_134bb:
    mov eax, dword ptr [esp + 0x94]
    mov esi, dword ptr [_rx1]
    shl eax, 0x10
    cmp eax, esi
    jge engine_at_134eb
    cmp eax, dword ptr [_rx1 + 4]
    jge engine_at_134eb
    cmp eax, dword ptr [_rx1 + 8]
    jge engine_at_134eb
    cmp eax, dword ptr [_rx1 + 12]
    {disp32} jl engine_at_139db
engine_at_134eb:
    mov ecx, dword ptr [esp + 0x98]
    mov ebx, dword ptr [esp + 0x94]
    mov eax, dword ptr [_rx1]
    mov edx, dword ptr [esp + 0x90]
    mov dword ptr [esp + 0x14], eax
    inc ecx
    mov eax, dword ptr [_ry1]
    inc ebx
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x8c]
    call clippoly4_
    mov edx, eax
    cmp eax, 3
    {disp32} jl engine_at_139db
    mov eax, dword ptr [_rx1]
    dec edx
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [esp + 0x4c], eax
    mov dword ptr [esp + 0x58], edx
    xor eax, eax
    {disp32} jmp engine_at_13674
engine_at_13544:
    mov edx, dword ptr [ebx*4 + _rx1]
    mov dword ptr [esp + 0x68], edx
    mov ebp, dword ptr [esp + 0x68]
    mov edx, dword ptr [eax*4 + _rx1]
    mov ebx, dword ptr [esp + 0x68]
    mov dword ptr [esp + 0x54], edx
    mov edx, dword ptr [esp + 0x50]
    sar ebp, 0x10
    cmp edx, ebx
    jl engine_at_1356f
    mov edx, ebx
engine_at_1356f:
    mov dword ptr [esp + 0x50], edx
    mov edx, dword ptr [esp + 0x54]
    sar edx, 0x10
    mov ecx, dword ptr [esp + 0x68]
    mov dword ptr [esp + 0x64], edx
    mov edx, dword ptr [esp + 0x4c]
    cmp edx, ecx
    jg engine_at_1358c
    mov edx, ecx
engine_at_1358c:
    mov esi, dword ptr [esp + 0x64]
    mov dword ptr [esp + 0x4c], edx
    cmp ebp, esi
    {disp32} je engine_at_13669
    mov esi, dword ptr [esp + 0x58]
    mov ebx, dword ptr [esp + 0x54]
    mov edi, dword ptr [eax*4 + _ry1]
    mov eax, dword ptr [esp + 0x68]
    mov esi, dword ptr [esi*4 + _ry1]
    sub ebx, eax
    mov eax, edi
    sub eax, esi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov edx, dword ptr [esp + 0x64]
    mov ecx, eax
    cmp ebp, edx
    jge engine_at_13604
    mov eax, ebp
    shl eax, 0x10
    mov edi, dword ptr [esp + 0x68]
    {noimm8s} add eax, 0xffff
    mov ebx, ecx
    sub eax, edi
    imul ebx
    shrd eax, edx, 0x10
    lea edx, [esi + eax]
    mov eax, dword ptr [esp + 0x64]
    mov esi, ecx
    sub eax, ebp
    {disp8} lea ebx, [ebp + ebp]
    dec eax
    {noimm8s} add ebx, OFFSET FLAT:_uplc
    jmp engine_at_13633
engine_at_13604:
    mov eax, edx
    shl eax, 0x10
    mov ebx, dword ptr [esp + 0x54]
    {noimm8s} add eax, 0xffff
    sub eax, ebx
    mov ebx, ecx
    mov esi, dword ptr [esp + 0x64]
    imul ebx
    shrd eax, edx, 0x10
    lea edx, [edi + eax]
    mov eax, ebp
    sub eax, esi
    lea ebx, [esi + esi]
    dec eax
    {noimm8s} add ebx, OFFSET FLAT:_dplc
    mov esi, ecx
engine_at_13633:
    mov ecx, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_13663
engine_at_13640:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_13640
    {noimm8s} test ebx, 1
    je engine_at_13669
engine_at_13663:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_13669:
    mov eax, dword ptr [esp + 0x58]
    lea ebp, [eax - 1]
    mov dword ptr [esp + 0x58], ebp
engine_at_13674:
    mov ebx, dword ptr [esp + 0x58]
    test ebx, ebx
    {disp32} jge engine_at_13544
    movsx eax, word ptr [esp + 0x7c]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_13694
    call loadtile_
engine_at_13694:
    movsx eax, word ptr [esp + 0x7c]
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [esp + 0x7c]
    mov eax, dword ptr [eax*4 + _waloff]
    mov dword ptr [esp + 0x38], eax
    movsx eax, word ptr [_numpalookups]
    movsx edx, byte ptr [esp + 0x80]
    dec eax
    cmp edx, eax
    jge engine_at_136d1
    mov eax, edx
engine_at_136d1:
    test eax, eax
    jle engine_at_136ed
    movsx eax, word ptr [_numpalookups]
    movsx edx, byte ptr [esp + 0x80]
    dec eax
    cmp edx, eax
    jge engine_at_136ef
    mov eax, edx
    jmp engine_at_136ef
engine_at_136ed:
    xor eax, eax
engine_at_136ef:
    mov byte ptr [esp + 0x80], al
    xor eax, eax
    movsx edx, byte ptr [esp + 0x80]
    mov al, byte ptr [esp + 0x84]
    shl edx, 8
    mov ebp, dword ptr [eax*4 + _palookup]
    mov ebx, dword ptr [esp + 0x34]
    add ebp, edx
    {noimm8s} mov edx, 1
    xor eax, eax
    idiv ebx
    mov esi, eax
    mov ebx, eax
    mov eax, dword ptr [esp + 0x1c]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_yxaspect]
    mov ecx, eax
    mov dword ptr [esp], eax
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [esp + 0x40], eax
    mov ebx, esi
    mov eax, dword ptr [esp + 0x20]
    imul ebx
    shrd eax, edx, 0xe
    mov ebx, dword ptr [_yxaspect]
    mov dword ptr [esp + 4], eax
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [esp + 0x3c], eax
    mov al, byte ptr [esp + 0x88]
    and al, 4
    {noimm8s} and eax, 0xff
    jne engine_at_13777
    mov eax, ecx
    jmp engine_at_1377b
engine_at_13777:
    mov eax, ecx
    neg eax
engine_at_1377b:
    mov dl, byte ptr [esp + 0x88]
    and dl, 1
    mov ebx, dword ptr [esp + 4]
    mov esi, dword ptr [esp + 0x48]
    sar ebx, 0x10
    imul ebx, esi
    mov ecx, dword ptr [esp + 4]
    {noimm8s} and edx, 0xff
    shl ecx, 0x10
    test edx, edx
    jne engine_at_137b5
    mov edx, dword ptr [esp + 0x48]
    mov esi, eax
    xor edi, edi
    mov eax, ebp
    call setupspritevline_
    jmp engine_at_137c4
engine_at_137b5:
    mov edx, dword ptr [esp + 0x48]
    mov esi, eax
    xor edi, edi
    mov eax, ebp
    call tsetupspritevline_
engine_at_137c4:
    mov eax, dword ptr [esp + 0x50]
    sar eax, 0x10
    mov dword ptr [esp + 0x68], eax
    mov eax, dword ptr [esp + 0x4c]
    sar eax, 0x10
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x68]
    mov ebp, dword ptr [esp + 0x14]
    shl eax, 0x10
    {noimm8s} mov ecx, 0xffff
    {noimm8s} add eax, 0xffff
    mov ebx, dword ptr [esp + 0x40]
    sub eax, ebp
    xor edi, edi
    mov ebp, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 8], edi
    sub ecx, eax
    mov edi, dword ptr [esp + 4]
    mov esi, ecx
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov edi, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x3c]
    mov dword ptr [esp + 0x60], eax
    mov eax, ebp
    mov esi, ecx
    neg eax
    mov ebp, dword ptr [esp + 0x68]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x10
    mov dword ptr [esp + 0x5c], eax
    {disp32} jmp engine_at_139cc
engine_at_13847:
    mov dl, byte ptr [esp + 0x88]
    {disp8} lea eax, [ebp + ebp]
    and dl, 8
    movsx esi, word ptr [eax + _uplc]
    movsx edi, word ptr [eax + _dplc]
    {noimm8s} and edx, 0xff
    jne engine_at_13886
    movsx eax, word ptr [eax + _startumost]
    cmp esi, eax
    jg engine_at_13878
    mov esi, eax
engine_at_13878:
    movsx eax, word ptr [ebp*2 + _startdmost]
    cmp edi, eax
    jl engine_at_13886
    mov edi, eax
engine_at_13886:
    cmp edi, esi
    {disp32} jle engine_at_139af
    mov edx, dword ptr [esp + 8]
    cmp esi, edx
    je engine_at_138bd
    mov eax, esi
    sub eax, edx
    mov edx, dword ptr [esp + 4]
    imul edx, eax
    mov ecx, dword ptr [esp + 0x60]
    add ecx, edx
    imul eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 8], esi
    add ebx, eax
    mov dword ptr [esp + 0x60], ecx
    mov dword ptr [esp + 0x5c], ebx
engine_at_138bd:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_13915
    mov ebx, ebp
    and ebx, 3
    {noimm8s} mov eax, 0x100
    mov cl, bl
    shl eax, cl
    {noimm8s} mov edx, 0x3c4
    add eax, 2
    out dx, ax
    mov al, byte ptr [esp + 0x88]
    and al, 1
    {noimm8s} and eax, 0xff
    je engine_at_138fd
    mov eax, ebx
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    out dx, ax
engine_at_138fd:
    mov edx, ebp
    mov ebx, dword ptr [esi*4 + _ylookup]
    sar edx, 2
    mov ecx, dword ptr [_chainplace]
    add edx, ebx
    add edx, ecx
    jmp engine_at_13925
engine_at_13915:
    mov edx, dword ptr [esi*4 + _ylookup]
    mov eax, dword ptr [_frameplace]
    add edx, ebp
    add edx, eax
engine_at_13925:
    mov al, byte ptr [esp + 0x88]
    and al, 4
    {noimm8s} and eax, 0xff
    jne engine_at_1393b
    mov eax, dword ptr [esp + 0x5c]
    jmp engine_at_13949
engine_at_1393b:
    mov eax, dword ptr [esp + 0x48]
    shl eax, 0x10
    mov ebx, dword ptr [esp + 0x5c]
    dec eax
    sub eax, ebx
engine_at_13949:
    mov bl, byte ptr [esp + 0x88]
    and bl, 1
    {noimm8s} and ebx, 0xff
    mov dword ptr [esp + 0xc], ebx
    mov ebx, dword ptr [esp + 0x60]
    sar ebx, 0x10
    mov dword ptr [esp + 0x44], ebx
    mov ecx, edi
    mov edi, dword ptr [esp + 0x44]
    imul edi, dword ptr [esp + 0x48]
    sub ecx, esi
    mov esi, eax
    inc ecx
    sar esi, 0x10
    mov ebx, eax
    mov eax, dword ptr [esp + 0x60]
    add esi, edi
    mov edi, dword ptr [esp + 0x38]
    shl ebx, 0x10
    add esi, edi
    mov edi, dword ptr [esp + 0xc]
    shl eax, 0x10
    test edi, edi
    jne engine_at_139a4
    mov edi, edx
    mov edx, eax
    xor eax, eax
    call spritevline_
    jmp engine_at_139af
engine_at_139a4:
    mov edi, edx
    mov edx, eax
    xor eax, eax
    call tspritevline_
engine_at_139af:
    mov eax, dword ptr [esp + 0x40]
    mov edx, dword ptr [esp + 0x60]
    mov ebx, dword ptr [esp + 0x5c]
    add edx, eax
    mov eax, dword ptr [esp + 0x3c]
    inc ebp
    sub ebx, eax
    mov dword ptr [esp + 0x60], edx
    mov dword ptr [esp + 0x5c], ebx
engine_at_139cc:
    cmp ebp, dword ptr [esp + 0x54]
    {disp32} jl engine_at_13847
    call faketimerhandler_
engine_at_139db:
    add esp, 0x6c
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x20
clippoly4_:
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    push ebx
    push ecx
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 4]
    mov esi, dword ptr [esp]
    mov edx, eax
    xor ebp, ebp
    xor edi, edi
    shl edx, 0x10
    shl ebx, 0x10
    shl ecx, 0x10
    shl esi, 0x10
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp], esi
engine_at_13a1a:
    lea esi, [edi + 1]
    mov ebx, edi
    shl ebx, 2
    mov eax, dword ptr [ebx + _rx1]
    mov dword ptr [esp + 0x24], eax
    and esi, 3
    mov edx, dword ptr [esp + 0x24]
    mov eax, dword ptr [esi*4 + _rx1]
    sub eax, edx
    mov dword ptr [esp + 0x18], eax
    cmp edx, dword ptr [esp + 0xc]
    jl engine_at_13a65
    mov eax, edx
    cmp eax, dword ptr [esp + 4]
    jg engine_at_13a65
    inc ebp
    mov edx, eax
    mov dword ptr [ebp*4 + _yb1 + 8188], edx
    mov edx, dword ptr [ebx + _ry1]
    mov dword ptr [ebp*4 + _sqrtable + 4092], edx
engine_at_13a65:
    cmp dword ptr [esp + 0x18], 0
    jg engine_at_13a72
    mov ebx, dword ptr [esp + 4]
    jmp engine_at_13a76
engine_at_13a72:
    mov ebx, dword ptr [esp + 0xc]
engine_at_13a76:
    mov ecx, dword ptr [esp + 0x24]
    mov eax, ebx
    sub eax, ecx
    mov ecx, dword ptr [esp + 0x18]
    mov edx, eax
    sub edx, ecx
    xor edx, eax
    test edx, edx
    jge engine_at_13ad0
    mov edx, ebp
    shl edx, 2
    mov dword ptr [esp + 0x14], edx
    mov dword ptr [edx + _rx2], ebx
    mov edx, edi
    shl edx, 2
    mov ebx, dword ptr [esi*4 + _ry1]
    sub ebx, dword ptr [edx + _ry1]
    mov ecx, dword ptr [esp + 0x18]
    mov dword ptr [esp + 0x10], edx
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x10]
    mov ebx, dword ptr [edx + _ry1]
    mov edx, dword ptr [esp + 0x14]
    add eax, ebx
    inc ebp
    mov dword ptr [edx + _ry2], eax
engine_at_13ad0:
    cmp dword ptr [esp + 0x18], 0
    jg engine_at_13add
    mov ebx, dword ptr [esp + 0xc]
    jmp engine_at_13ae1
engine_at_13add:
    mov ebx, dword ptr [esp + 4]
engine_at_13ae1:
    mov edx, dword ptr [esp + 0x24]
    mov eax, ebx
    sub eax, edx
    mov ecx, dword ptr [esp + 0x18]
    mov edx, eax
    sub edx, ecx
    xor edx, eax
    test edx, edx
    jge engine_at_13b2c
    mov edx, ebp
    shl edx, 2
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [edx + _rx2], ebx
    mov ebx, dword ptr [esi*4 + _ry1]
    sub ebx, dword ptr [edi*4 + _ry1]
    imul ebx
    idiv ecx
    mov ebx, dword ptr [edi*4 + _ry1]
    mov edx, dword ptr [esp + 0x10]
    add eax, ebx
    inc ebp
    mov dword ptr [edx + _ry2], eax
engine_at_13b2c:
    mov edi, esi
    test esi, esi
    {disp32} jne engine_at_13a1a
    cmp ebp, 3
    jge engine_at_13b42
    xor ebx, ebx
    {disp32} jmp engine_at_13c82
engine_at_13b42:
    mov dword ptr [esp + 0x28], esi
engine_at_13b46:
    lea esi, [edi + 1]
    cmp esi, ebp
    jne engine_at_13b4f
    xor esi, ebp
engine_at_13b4f:
    mov eax, edi
    shl eax, 2
    mov edx, dword ptr [eax + _ry2]
    mov dword ptr [esp + 0x1c], edx
    mov ebx, dword ptr [esp + 0x1c]
    mov edx, dword ptr [esi*4 + _ry2]
    sub edx, ebx
    mov dword ptr [esp + 0x20], edx
    cmp ebx, dword ptr [esp + 8]
    jl engine_at_13b9b
    mov edx, ebx
    cmp edx, dword ptr [esp]
    jg engine_at_13b9b
    mov ebx, dword ptr [esp + 0x28]
    mov eax, dword ptr [eax + _rx2]
    lea ecx, [ebx + 1]
    mov dword ptr [ebx*4 + _ry1], edx
    mov dword ptr [ebx*4 + _rx1], eax
    mov dword ptr [esp + 0x28], ecx
engine_at_13b9b:
    cmp dword ptr [esp + 0x20], 0
    jg engine_at_13ba7
    mov ebx, dword ptr [esp]
    jmp engine_at_13bab
engine_at_13ba7:
    mov ebx, dword ptr [esp + 8]
engine_at_13bab:
    mov edx, dword ptr [esp + 0x1c]
    mov eax, ebx
    sub eax, edx
    mov ecx, dword ptr [esp + 0x20]
    mov edx, eax
    sub edx, ecx
    xor edx, eax
    test edx, edx
    jge engine_at_13c0f
    mov edx, dword ptr [esp + 0x28]
    shl edx, 2
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [edx + _ry1], ebx
    mov edx, edi
    shl edx, 2
    mov ebx, dword ptr [esi*4 + _rx2]
    sub ebx, dword ptr [edx + _rx2]
    mov ecx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x14], edx
    imul ebx
    idiv ecx
    mov ecx, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x14]
    inc ecx
    mov ebx, dword ptr [edx + _rx2]
    mov edx, dword ptr [esp + 0x10]
    add eax, ebx
    mov dword ptr [esp + 0x28], ecx
    mov dword ptr [edx + _rx1], eax
engine_at_13c0f:
    cmp dword ptr [esp + 0x20], 0
    jg engine_at_13c1c
    mov ebx, dword ptr [esp + 8]
    jmp engine_at_13c1f
engine_at_13c1c:
    mov ebx, dword ptr [esp]
engine_at_13c1f:
    mov edx, dword ptr [esp + 0x1c]
    mov eax, ebx
    sub eax, edx
    mov ecx, dword ptr [esp + 0x20]
    mov edx, eax
    sub edx, ecx
    xor edx, eax
    test edx, edx
    jge engine_at_13c74
    mov edx, dword ptr [esp + 0x28]
    shl edx, 2
    mov dword ptr [esp + 0x14], edx
    mov dword ptr [edx + _ry1], ebx
    mov ebx, dword ptr [esi*4 + _rx2]
    sub ebx, dword ptr [edi*4 + _rx2]
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x28]
    mov ebx, dword ptr [edi*4 + _rx2]
    inc ecx
    add eax, ebx
    mov dword ptr [esp + 0x28], ecx
    mov dword ptr [edx + _rx1], eax
engine_at_13c74:
    mov edi, esi
    test esi, esi
    {disp32} jne engine_at_13b46
    mov ebx, dword ptr [esp + 0x28]
engine_at_13c82:
    mov eax, ebx
    add esp, 0x2c
    pop ebp
    pop edi
    pop esi
    ret
makepalookup_:
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov esi, eax
    mov dword ptr [esp], edx
    mov byte ptr [esp + 0x1c], bl
    mov byte ptr [esp + 0x18], cl
    cmp byte ptr [_paletteloaded], 0
    {disp32} je engine_at_12257
    mov ebx, esi
    shl ebx, 2
    cmp dword ptr [ebx + _palookup], 0
    jne engine_at_13d09
    movsx eax, word ptr [_numpalookups]
    shl eax, 8
    call _nmalloc_
    mov dword ptr [ebx + _palookup], eax
    test eax, eax
    jne engine_at_13d09
    movsx eax, word ptr [_numpalookups]
    mov ecx, dword ptr [_cachesize]
    shl eax, 8
    sub ecx, eax
    mov eax, dword ptr [_pic]
    mov edx, ecx
    mov dword ptr [_cachesize], ecx
    call initcache_
    mov eax, dword ptr [_pic]
    mov edi, dword ptr [_cachesize]
    add eax, edi
    mov dword ptr [ebx + _palookup], eax
engine_at_13d09:
    cmp byte ptr [esp + 0x3c], 0
    {disp32} je engine_at_12257
    movsx eax, byte ptr [esp + 0x1c]
    movsx edx, byte ptr [esp + 0x18]
    or edx, eax
    movsx eax, byte ptr [esp + 0x38]
    or eax, edx
    mov edx, eax
    or dl, 0x3f
    cmp edx, 0x3f
    {disp32} jne engine_at_12257
    test eax, eax
    jne engine_at_13d9f
    mov dword ptr [esp + 8], eax
    jmp engine_at_13d8e
engine_at_13d3f:
    mov eax, dword ptr [esp]
    mov edi, dword ptr [_palookup]
    mov ecx, ebx
    mov ebp, dword ptr [esi*4 + _palookup]
    xor edx, edx
    add eax, ebx
    xor ecx, ebx
    mov dword ptr [esp + 4], edx
    mov cl, byte ptr [eax]
    add ebp, ebx
    add ecx, edi
    jmp engine_at_13d7b
engine_at_13d63:
    lea edi, [ebx + 1]
    mov al, byte ptr [ecx]
    {noimm8s} add ecx, 0x100
    mov dword ptr [esp + 4], edi
    {disp8} mov byte ptr [ebp], al
    {noimm8s} add ebp, 0x100
engine_at_13d7b:
    mov ebx, dword ptr [esp + 4]
    movsx eax, word ptr [_numpalookups]
    cmp eax, ebx
    jg engine_at_13d63
    inc dword ptr [esp + 8]
engine_at_13d8e:
    mov ebx, dword ptr [esp + 8]
    {noimm8s} cmp ebx, 0x100
    jl engine_at_13d3f
    {disp32} jmp engine_at_12257
engine_at_13d9f:
    xor eax, eax
    mov ebp, dword ptr [esi*4 + _palookup]
    mov dword ptr [esp + 8], eax
    {disp32} jmp engine_at_13ed5
engine_at_13db1:
    mov ax, word ptr [_numpalookups]
    movsx ebx, ax
    mov eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    xor ebx, ebx
    mov dword ptr [esp + 0xc], eax
    mov dword ptr [esp + 4], ebx
    {disp32} jmp engine_at_13ec1
engine_at_13dd9:
    mov eax, dword ptr [esp]
    add eax, ecx
    xor edx, edx
    mov dl, byte ptr [eax]
    mov eax, edx
    shl eax, 2
    {noimm8s} mov ecx, OFFSET FLAT:_palette
    sub eax, edx
    add ecx, eax
    xor edx, edx
    movsx eax, byte ptr [esp + 0x1c]
    mov dl, byte ptr [ecx]
    mov ebx, dword ptr [esp + 0xc]
    sub eax, edx
    imul ebx
    shrd eax, edx, 0x10
    add al, byte ptr [ecx]
    mov ah, 0x40
    sub ah, al
    mov byte ptr [esp + 0x10], ah
    xor eax, eax
    movsx edx, byte ptr [esp + 0x18]
    mov al, byte ptr [ecx + 1]
    sub edx, eax
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    add al, byte ptr [ecx + 1]
    mov ah, 0x40
    xor edx, edx
    sub ah, al
    mov dl, byte ptr [ecx + 2]
    mov byte ptr [esp + 0x24], ah
    movsx eax, byte ptr [esp + 0x38]
    mov ebx, dword ptr [esp + 0xc]
    sub eax, edx
    imul ebx
    shrd eax, edx, 0x10
    add al, byte ptr [ecx + 2]
    {noimm8s} mov edx, 0xff
    mov ah, 0x40
    {noimm8s} mov ecx, OFFSET FLAT:_palette + 765
    sub ah, al
    {noimm8s} mov ebx, 0x7fffffff
    mov byte ptr [esp + 0x14], ah
    jmp engine_at_13eac
engine_at_13e60:
    xor eax, eax
    movzx esi, byte ptr [esp + 0x24]
    mov al, byte ptr [ecx + 1]
    add eax, esi
    mov eax, dword ptr [eax*4 + _gdist]
    cmp eax, ebx
    jge engine_at_13ea8
    movzx esi, byte ptr [esp + 0x10]
    movzx edi, byte ptr [ecx]
    add esi, edi
    add eax, dword ptr [esi*4 + _rdist]
    cmp eax, ebx
    jge engine_at_13ea8
    movzx edi, byte ptr [esp + 0x14]
    movzx esi, byte ptr [ecx + 2]
    add esi, edi
    add eax, dword ptr [esi*4 + _bdist]
    cmp eax, ebx
    jge engine_at_13ea8
    mov ebx, eax
    mov byte ptr [esp + 0x20], dl
engine_at_13ea8:
    dec edx
    sub ecx, 3
engine_at_13eac:
    test edx, edx
    jge engine_at_13e60
    mov al, byte ptr [esp + 0x20]
    {disp8} mov byte ptr [ebp], al
    mov eax, dword ptr [esp + 4]
    inc eax
    inc ebp
    mov dword ptr [esp + 4], eax
engine_at_13ec1:
    mov ecx, dword ptr [esp + 4]
    {noimm8s} cmp ecx, 0x100
    {disp32} jl engine_at_13dd9
    inc dword ptr [esp + 8]
engine_at_13ed5:
    mov edx, dword ptr [esp + 8]
    movsx eax, word ptr [_numpalookups]
    cmp eax, edx
    {disp32} jg engine_at_13db1
    {disp32} jmp engine_at_12257
setvesamode_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 0x28
    mov esi, eax
    {noimm8s} mov ebx, 0xc
    lea eax, [esp + 0x1c]
    xor edx, edx
    lea ecx, [esp + 0x1c]
    call memset_
    {noimm8s} mov edx, 0x100
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov eax, 0x31
    mov word ptr [esp], dx
    mov word ptr [esp + 4], bx
    mov ebx, esp
    mov edx, esp
    call int386x_
    mov edi, dword ptr [esp]
    {noimm8s} mov ebx, 0x32
    {noimm8s} mov eax, OFFSET FLAT:_showinvisibility + 1
    xor edx, edx
    {noimm8s} mov ecx, 0x300
    call memset_
    {noimm8s} mov edx, 0x4f01
    movsx eax, si
    mov word ptr [_showinvisibility + 35], di
    mov word ptr [esp], cx
    xor ebx, ebx
    {noimm8s} mov ecx, OFFSET FLAT:_showinvisibility + 1
    mov dword ptr [_showinvisibility + 29], edx
    mov dword ptr [_showinvisibility + 25], eax
    mov dword ptr [_showinvisibility + 1], ebx
    mov ah, 0x10
    xor dl, dl
    mov byte ptr [esp + 4], ah
    mov byte ptr [esp + 5], dl
    xor eax, eax
    mov edx, ds
    mov word ptr [esp + 8], ax
    {noimm8s} mov eax, OFFSET FLAT:_showinvisibility + 1
    mov ebx, esp
    {noimm8s} mov eax, 0x31
    mov word ptr [esp + 0x1c], dx
    mov dword ptr [esp + 0x14], ecx
    lea ecx, [esp + 0x1c]
    mov edx, esp
    call int386x_
    mov eax, dword ptr [_showinvisibility + 29]
    {noimm8s} and eax, 0xffff
    cmp eax, 0x4f
    je engine_at_13fbb
engine_at_13fb4:
    {noimm8s} mov eax, 0xffffffff
    jmp engine_at_1400b
engine_at_13fbb:
    movsx eax, di
    shl eax, 4
    add eax, 4
    movsx ebx, word ptr [eax]
    {noimm8s} mov eax, 0x40
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    xor dh, dh
    mov byte ptr [_vesapageshift], dh
engine_at_13fdb:
    movsx edx, ax
    cmp edx, 1
    jle engine_at_13ff6
    mov bl, byte ptr [_vesapageshift]
    inc bl
    sar ax, 1
    mov byte ptr [_vesapageshift], bl
    jmp engine_at_13fdb
engine_at_13ff6:
    movsx ebx, si
    {noimm8s} mov ax, 0x4f02
    int 0x10
    {noimm8s} and eax, 0xffff
    cmp eax, 0x4f
    jne engine_at_13fb4
    xor eax, eax
engine_at_1400b:
    add esp, 0x28
    {disp32} jmp engine_at_630a
stereoinit_:
    push ebx
    push ecx
    push edx
    {noimm8s} push 0x1df
    {noimm8s} mov ecx, 0x1df
    {noimm8s} mov edx, 0x1e7
    push 0xc
    {noimm8s} mov eax, 0x1fe
    xor ebx, ebx
    call setverts_
    {noimm8s} mov edx, 0x38
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov edx, 0x48
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 0x39
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov edx, 0xa5
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 0x31
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    call inp_
    or al, 9
    mov edx, eax
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    call inp_
    mov edx, eax
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xfe
    call outp_
    pop edx
    pop ecx
    pop ebx
    ret
setverts_:
    push esi
    push edi
    push ebp
    mov esi, eax
    mov edi, edx
    mov ebp, ebx
    {noimm8s} mov edx, 0x11
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    call inp_
    mov edx, eax
    {noimm8s} mov eax, 0x3d5
    and edx, 0x7f
    call outp_
    {noimm8s} mov edx, 6
    {noimm8s} mov eax, 0x3d4
    call outp_
    mov edx, esi
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xff
    call outp_
    mov eax, esi
    {noimm8s} and eax, 0x100
    sar eax, 8
    mov bl, al
    mov eax, dword ptr [esp + 0x14]
    {noimm8s} and eax, 0x100
    sar eax, 7
    {noimm8s} and ebx, 0xff
    add ebx, eax
    mov eax, ecx
    {noimm8s} and eax, 0x100
    sar eax, 6
    {noimm8s} and ebx, 0xff
    add ebx, eax
    mov eax, edi
    {noimm8s} and eax, 0x100
    sar eax, 5
    {noimm8s} and ebx, 0xff
    add ebx, eax
    mov eax, esi
    {noimm8s} and eax, 0x200
    sar eax, 4
    {noimm8s} and ebx, 0xff
    add ebx, eax
    mov eax, dword ptr [esp + 0x14]
    {noimm8s} and eax, 0x200
    sar eax, 3
    {noimm8s} and ebx, 0xff
    add ebx, eax
    mov eax, ecx
    {noimm8s} and eax, 0x200
    sar eax, 2
    {noimm8s} and ebx, 0xff
    {noimm8s} mov edx, 7
    add ebx, eax
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    call inp_
    xor edx, edx
    and eax, 0x10
    mov dl, bl
    or edx, eax
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    mov edx, edi
    call inp_
    {noimm8s} and edx, 0x200
    {noimm8s} and eax, 0xdf
    sar edx, 4
    or edx, eax
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 0x10
    {noimm8s} mov eax, 0x3d4
    call outp_
    mov edx, ecx
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xff
    call outp_
    {noimm8s} mov edx, 0x11
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    mov edx, dword ptr [esp + 0x10]
    call inp_
    {noimm8s} and eax, 0xf0
    and edx, 0xf
    add edx, eax
    {noimm8s} mov eax, 0x3d5
    call outp_
    {noimm8s} mov edx, 0x12
    {noimm8s} mov eax, 0x3d4
    call outp_
    mov edx, dword ptr [esp + 0x14]
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xff
    call outp_
    {noimm8s} mov edx, 0x15
    {noimm8s} mov eax, 0x3d4
    call outp_
    mov edx, edi
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xff
    call outp_
    {noimm8s} mov edx, 0x16
    {noimm8s} mov eax, 0x3d4
    call outp_
    mov edx, ebp
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xff
    call outp_
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    call inp_
    mov edx, eax
    {noimm8s} mov eax, 0x3d5
    {noimm8s} and edx, 0xfe
    call outp_
    {disp32} jmp engine_at_1225a
stereoblit_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, edx
    cmp dword ptr [_stereopixelwidth], 0
    {disp32} jl engine_at_14387
    test eax, eax
    jne engine_at_14325
    {noimm8s} mov edx, 0x35
    {noimm8s} mov eax, 0x3d4
    call outp_
    {noimm8s} mov eax, 0x3d5
    mov edx, dword ptr [_page]
    {noimm8s} mov ecx, 0x3e80
    call outp_
    mov esi, dword ptr [_stereopixelwidth]
    {noimm8s} mov edi, 0xa0000
    add esi, ebx
    jmp engine_at_14385
engine_at_14325:
    {noimm8s} mov edx, 0x35
    {noimm8s} mov eax, 0x3d4
    {noimm8s} mov ecx, 0x3000
    {noimm8s} mov edi, 0xa4000
    call outp_
    mov edx, dword ptr [_page]
    {noimm8s} mov eax, 0x3d5
    inc edx
    mov esi, ebx
    call outp_
    rep movsd dword ptr es:[edi], dword ptr [esi]
    {noimm8s} mov edx, 0x35
    {noimm8s} mov eax, 0x3d4
    {noimm8s} mov ecx, 0xe80
    {noimm8s} mov edi, 0xa0000
    call outp_
    mov edx, dword ptr [_page]
    {noimm8s} mov eax, 0x3d5
    add edx, 2
    lea esi, [ebx + 0xc000]
    call outp_
engine_at_14385:
    rep movsd dword ptr es:[edi], dword ptr [esi]
engine_at_14387:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
setbrightness_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 4
    {noimm8s} and eax, 0xff
    mov dword ptr [_curbrightness], eax
    test eax, eax
    jge engine_at_143a9
    xor ebx, ebx
    mov dword ptr [_curbrightness], ebx
engine_at_143a9:
    cmp dword ptr [_curbrightness], 0xf
    jle engine_at_143bc
    {noimm8s} mov dword ptr [_curbrightness], 0xf
engine_at_143bc:
    cmp dword ptr [_ooption0], 6
    {disp32} jne engine_at_1448d
    xor ecx, ecx
    jmp engine_at_1442b
engine_at_143cd:
    mov eax, ecx
    shl eax, 2
    mov edx, ecx
    sub eax, ecx
    xor ebx, ebx
    xor edx, ecx
    mov bl, byte ptr [eax + _palette + 1]
    mov dl, byte ptr [eax + _palette]
    movzx esi, byte ptr [eax + _palette + 2]
    add edx, ebx
    mov eax, dword ptr [_palookup]
    add esi, edx
    add eax, ecx
    xor ebx, ebx
    sar esi, 1
    jmp engine_at_14425
engine_at_143fe:
    {noimm8s} mov edx, 0x1f
    sub edx, ebx
    imul edx, esi
    sar edx, 7
    mov dword ptr [esp], edx
    cmp edx, 0xf
    jle engine_at_1441a
    {noimm8s} mov dword ptr [esp], 0xf
engine_at_1441a:
    mov dl, byte ptr [esp]
    inc ebx
    mov byte ptr [eax], dl
    {noimm8s} add eax, 0x100
engine_at_14425:
    cmp ebx, 0x20
    jl engine_at_143fe
    inc ecx
engine_at_1442b:
    {noimm8s} cmp ecx, 0x100
    jl engine_at_143cd
    {noimm8s} mov edx, 0x3c8
    xor eax, eax
    out dx, al
    xor ebx, ebx
    jmp engine_at_14486
engine_at_1443f:
    xor ecx, ecx
    jmp engine_at_14480
engine_at_14443:
    mov eax, dword ptr [_curbrightness]
    mov edx, ecx
    shl eax, 6
    mov al, byte ptr [eax + edx*4 + _britable]
    {noimm8s} mov edx, 0x3c9
    {noimm8s} and eax, 0xff
    out dx, al
    xor eax, eax
    out dx, al
    mov edx, dword ptr [_curbrightness]
    mov eax, ebx
    shl edx, 6
    mov al, byte ptr [edx + eax*4 + _britable]
    {noimm8s} mov edx, 0x3c9
    {noimm8s} and eax, 0xff
    out dx, al
    inc ecx
engine_at_14480:
    cmp ecx, 0x10
    jl engine_at_14443
    inc ebx
engine_at_14486:
    cmp ebx, 0x10
    jl engine_at_1443f
    jmp engine_at_144c4
engine_at_1448d:
    {noimm8s} mov edx, 0x3c8
    xor eax, eax
    out dx, al
    xor ecx, ecx
    jmp engine_at_144bc
engine_at_14499:
    mov eax, dword ptr [_curbrightness]
    xor edx, edx
    shl eax, 6
    mov dl, byte ptr [ecx + _palette]
    mov al, byte ptr [edx + eax + _britable]
    {noimm8s} mov edx, 0x3c9
    {noimm8s} and eax, 0xff
    out dx, al
    inc ecx
engine_at_144bc:
    {noimm8s} cmp ecx, 0x300
    jl engine_at_14499
engine_at_144c4:
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
drawmapview_:
    push esi
    push edi
    push ebp
    {noimm8s} sub esp, 0x88
    push eax
    push edx
    mov esi, ebx
    mov edx, ecx
    movsx ecx, word ptr [_numsectors]
    {noimm8s} mov edi, OFFSET FLAT:_gotsector
    add ecx, 0x1f
    xor eax, eax
    sar ecx, 5
    rep stosd dword ptr es:[edi], eax
    {noimm8s} mov ecx, 0x600
    movsx edi, dx
    sub ecx, edi
    {noimm8s} and ecx, 0x7ff
    add ecx, ecx
    mov ax, word ptr [ecx + _sintable]
    shl ebx, 8
    cwde
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1c
    shl eax, 0x1c
    idiv ebx
    mov dword ptr [esp + 0x5c], eax
    {noimm8s} mov eax, 0x800
    sub eax, edi
    mov edi, eax
    {noimm8s} and edi, 0x7ff
    mov ax, word ptr [edi*2 + _sintable]
    cwde
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1c
    shl eax, 0x1c
    idiv ebx
    mov dword ptr [esp + 0x60], eax
    mov ax, word ptr [edi*2 + _sintable]
    cwde
    imul ebx
    shrd eax, edx, 8
    mov edi, eax
    mov dword ptr [esp + 0x70], eax
    mov ax, word ptr [ecx + _sintable]
    cwde
    imul ebx
    shrd eax, edx, 8
    mov ebx, dword ptr [_yxaspect]
    mov ecx, eax
    mov dword ptr [esp + 0x6c], eax
    mov eax, edi
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [_yxaspect]
    mov dword ptr [esp + 0x74], eax
    mov eax, ecx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_chainnumpages]
    mov dword ptr [esp + 0x68], eax
    test edx, edx
    jle engine_at_145ac
    {noimm8s} mov eax, 2
    {noimm8s} mov edx, 0x3c4
    out dx, al
engine_at_145ac:
    xor ebx, ebx
    {noimm8s} mov esi, OFFSET FLAT:_sector
    mov dword ptr [esp + 0x14], ebx
    mov dword ptr [esp + 0x78], ebx
    mov dword ptr [esp + 0x24], esi
    {disp32} jmp engine_at_14d73
engine_at_145c4:
    mov eax, edi
    mov ecx, edi
    xor edx, edx
    sar eax, 3
    and ecx, 7
    mov dl, byte ptr [eax + _show2dsector]
    {noimm8s} mov eax, 1
    shl eax, cl
    test edx, eax
    {disp32} je engine_at_14d5f
    mov edx, dword ptr [esp + 0x24]
    xor eax, eax
    mov ax, word ptr [edx]
    mov dword ptr [esp + 0x7c], eax
    xor eax, eax
    mov ax, word ptr [edx + 2]
    mov edx, dword ptr [esp + 0x7c]
    xor ebp, ebp
    add edx, eax
    mov eax, dword ptr [esp + 0x7c]
    mov dword ptr [esp + 0x64], edx
    {noimm8s} mov edx, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x10], eax
    shl eax, 5
    mov dword ptr [esp + 0x84], ebp
    add edx, eax
    mov dword ptr [esp + 0x28], ebp
    mov dword ptr [esp + 0x88], edx
    {disp32} jmp engine_at_14752
engine_at_1462d:
    mov eax, dword ptr [esp + 0x88]
    mov ebx, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0x88]
    mov ecx, dword ptr [esp]
    mov edi, dword ptr [esp + 0x6c]
    mov ebp, dword ptr [ebp + 4]
    mov eax, dword ptr [eax]
    sub ebp, ecx
    sub eax, ebx
    mov esi, ebp
    mov ebx, dword ptr [esp + 0x70]
    neg esi
    mov dword ptr [esp + 0x18], eax
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_xdim]
    mov edi, dword ptr [esp + 0x68]
    shl edx, 0xf
    mov esi, dword ptr [esp + 0x18]
    add eax, edx
    mov ebx, dword ptr [esp + 0x74]
    mov dword ptr [esp + 0x8c], eax
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov ebx, dword ptr [_ydim]
    shl ebx, 0xf
    add ebx, eax
    mov eax, dword ptr [_xdim]
    mov esi, dword ptr [esp + 0x8c]
    shl eax, 0x10
    cmp eax, esi
    setle cl
    {noimm8s} mov eax, 4
    {noimm8s} mov edx, 1
    shl eax, cl
    test esi, esi
    setl cl
    shl edx, cl
    mov ebp, dword ptr [esp + 0x28]
    or eax, edx
    or ebp, eax
    mov eax, dword ptr [_ydim]
    {noimm8s} mov edx, 0x40
    shl eax, 0x10
    mov dword ptr [esp + 0x28], ebp
    cmp ebx, eax
    setge cl
    {noimm8s} mov eax, 0x10
    shl edx, cl
    test ebx, ebx
    setl cl
    shl eax, cl
    mov edi, dword ptr [esp + 0x88]
    or eax, edx
    mov edx, ebp
    add edi, 0x20
    or edx, eax
    mov eax, dword ptr [esp + 0x84]
    mov dword ptr [esp + 0x28], edx
    mov edx, dword ptr [esp + 0x88]
    lea ecx, [eax + 1]
    mov dword ptr [eax*4 + _rx1], esi
    mov dword ptr [eax*4 + _ry1], ebx
    mov ebx, dword ptr [esp + 0x7c]
    mov esi, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x84], ecx
    mov dword ptr [esp + 0x88], edi
    movsx edx, word ptr [edx + 8]
    inc esi
    sub edx, ebx
    mov dword ptr [esp + 0x10], esi
    mov dword ptr [eax*4 + _xb1], edx
engine_at_14752:
    mov eax, dword ptr [esp + 0x10]
    cmp eax, dword ptr [esp + 0x64]
    {disp32} jl engine_at_1462d
    test byte ptr [esp + 0x28], 0x55
    {disp32} je engine_at_14d5f
    mov eax, dword ptr [_rx1]
    mov dword ptr [esp + 0x58], eax
    mov eax, dword ptr [_ydim]
    mov edx, dword ptr [_ry1]
    shl eax, 0xf
    sub edx, eax
    mov ebx, dword ptr [_xyaspect]
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ydim]
    shl edx, 0xf
    add eax, edx
    mov dl, byte ptr [esp + 0x28]
    mov dword ptr [esp + 0x54], eax
    test dl, 0xaa
    je engine_at_147ca
    mov edx, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x84]
    call clippoly_
    mov dword ptr [esp + 0x84], eax
    cmp eax, 3
    {disp32} jl engine_at_14d5f
engine_at_147ca:
    mov eax, dword ptr [esp + 0x78]
    movsx eax, word ptr [eax*2 + _headspritesect]
    jmp engine_at_14825
engine_at_147d8:
    imul eax, ebp, 0x2b
    mov dx, word ptr [eax + _sprite + 12]
    xor dh, dh
    and dl, 0x30
    movsx edx, dx
    cmp edx, 0x20
    jne engine_at_14819
    mov ax, word ptr [eax + _sprite + 12]
    xor ah, ah
    and al, 0x48
    cwde
    cmp eax, 0x48
    je engine_at_14819
    mov ebx, dword ptr [esp + 0x14]
    imul eax, ebx, 0x2b
    mov edx, dword ptr [esp + 0x28]
    lea ecx, [ebx + 1]
    mov word ptr [eax + _tsprite + 31], dx
    mov dword ptr [esp + 0x14], ecx
engine_at_14819:
    mov eax, dword ptr [esp + 0x28]
    movsx eax, word ptr [eax*2 + _nextspritesect]
engine_at_14825:
    mov dword ptr [esp + 0x28], eax
    mov ebp, dword ptr [esp + 0x28]
    test ebp, ebp
    jge engine_at_147d8
    mov eax, dword ptr [esp + 0x78]
    mov cl, byte ptr [esp + 0x78]
    mov dl, 1
    and cl, 7
    sar eax, 3
    shl dl, cl
    or byte ptr [eax + _gotsector], dl
    mov edx, dword ptr [esp + 0x24]
    xor eax, eax
    mov al, byte ptr [edx + 0x1b]
    mov dword ptr [_globalorientation], eax
    test byte ptr [_globalorientation], 1
    {disp32} jne engine_at_14d5f
    xor eax, eax
    mov al, byte ptr [edx + 0x1d]
    shl eax, 2
    mov ebx, dword ptr [_globalpalwritten]
    mov edx, dword ptr [eax + _palookup]
    cmp edx, ebx
    je engine_at_14889
    mov eax, edx
    mov dword ptr [_globalpalwritten], edx
    call setpalookupaddress_
engine_at_14889:
    mov eax, dword ptr [esp + 0x24]
    mov ax, word ptr [eax + 6]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_148a8
    xor edx, edx
    mov word ptr [_globalpicnum], dx
engine_at_148a8:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    lea edx, [eax + eax]
    cmp word ptr [edx + _tilesizx], 0
    {disp32} jle engine_at_14d5f
    cmp word ptr [edx + _tilesizy], 0
    {disp32} jle engine_at_14d5f
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_14902
    movsx edx, word ptr [esp + 0x78]
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_14902:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_14918
    call loadtile_
engine_at_14918:
    movsx eax, word ptr [_globalpicnum]
    mov eax, dword ptr [eax*4 + _waloff]
    movsx edx, word ptr [_numpalookups]
    mov dword ptr [_globalbufplc], eax
    mov eax, dword ptr [esp + 0x24]
    dec edx
    movsx eax, byte ptr [eax + 0x15]
    cmp eax, edx
    jl engine_at_14941
    mov eax, edx
engine_at_14941:
    test eax, eax
    jle engine_at_1495d
    movsx eax, word ptr [_numpalookups]
    mov edx, dword ptr [esp + 0x24]
    dec eax
    movsx edx, byte ptr [edx + 0x15]
    cmp edx, eax
    jge engine_at_1495f
    mov eax, edx
    jmp engine_at_1495f
engine_at_1495d:
    xor eax, eax
engine_at_1495f:
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x24]
    mov cl, byte ptr [eax + 0x1e]
    test cl, cl
    je engine_at_14991
    mov al, cl
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_14991:
    xor ch, ch
    mov al, byte ptr [_globalorientation]
    mov byte ptr [_globalpolytype], ch
    test al, 0x40
    jne engine_at_149dc
    mov eax, dword ptr [esp + 4]
    mov dword ptr [_globalposx], eax
    mov eax, dword ptr [esp + 0x5c]
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [_globaly1], eax
    mov eax, dword ptr [esp]
    mov dword ptr [_globalposy], eax
    mov eax, dword ptr [esp + 0x5c]
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [esp + 0x60]
    mov dword ptr [_globaly2], eax
    {disp32} jmp engine_at_14b5a
engine_at_149dc:
    mov eax, dword ptr [esp + 0x7c]
    shl eax, 5
    movsx edx, word ptr [eax + _wall + 8]
    shl edx, 5
    mov esi, dword ptr [eax + _wall]
    mov ebx, dword ptr [edx + _wall]
    sub ebx, esi
    mov ebp, dword ptr [edx + _wall + 4]
    mov edx, ebx
    imul edx, ebx
    mov edi, dword ptr [eax + _wall + 4]
    sub ebp, edi
    mov eax, ebp
    imul eax, ebp
    add eax, edx
    mov dword ptr [esp + 0x18], ebx
    test eax, eax
    jns engine_at_14a1f
    neg eax
engine_at_14a1f:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_14a31
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_14a45
engine_at_14a31:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_14a45:
    sar eax, 0xa
    mov ebx, eax
    test eax, eax
    {disp32} je engine_at_14d5f
    {noimm8s} mov eax, 0x100000
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov edi, dword ptr [esp + 0x60]
    mov esi, ebp
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x5c]
    imul ebx
    shrd eax, edx, 0xa
    mov esi, ebp
    mov ebx, dword ptr [esp + 0x60]
    mov dword ptr [_globalx1], eax
    neg esi
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    mov ebp, dword ptr [esp + 0x54]
    imul ebx
    shrd eax, edx, 0xa
    mov edx, dword ptr [esp + 0x58]
    mov ebx, dword ptr [_xdim]
    sar edx, 8
    shl ebx, 7
    sar ebp, 8
    sub edx, ebx
    mov dword ptr [_globaly1], eax
    mov dword ptr [esp + 0x18], edx
    mov edx, dword ptr [_ydim]
    mov edi, eax
    shl edx, 7
    mov ebx, dword ptr [_globalx1]
    sub ebp, edx
    mov ecx, dword ptr [esp + 0x18]
    mov edx, ebp
    neg ecx
    neg edx
    mov esi, ecx
    mov eax, edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x1c
    mov edi, dword ptr [_globaly1]
    mov ebx, dword ptr [_globalx1]
    mov dword ptr [_globalposx], eax
    mov esi, ebp
    mov eax, ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x1c
    mov dword ptr [_globalposy], eax
    mov eax, dword ptr [_globalx1]
    mov dword ptr [_globalx2], eax
    mov edx, eax
    mov eax, dword ptr [_globaly1]
    neg edx
    mov ebx, eax
    mov dword ptr [_globaly2], eax
    neg ebx
    mov dword ptr [_globalx2], edx
    mov dword ptr [_globaly2], ebx
engine_at_14b5a:
    movsx eax, word ptr [_globalpicnum]
    mov dl, byte ptr [eax + _picsiz]
    and dl, 0xf
    mov dh, 8
    sub dh, dl
    mov al, byte ptr [eax + _picsiz]
    mov byte ptr [_globalxshift], dh
    {noimm8s} and eax, 0xff
    {noimm8s} mov edx, 8
    sar eax, 4
    sub edx, eax
    mov ah, byte ptr [_globalorientation]
    mov byte ptr [_globalyshift], dl
    test ah, 8
    je engine_at_14ba6
    inc byte ptr [_globalxshift]
    inc byte ptr [_globalyshift]
engine_at_14ba6:
    movsx eax, word ptr [_globalpicnum]
    xor ebx, ebx
    mov ecx, dword ptr [_globalbufplc]
    mov bl, byte ptr [eax + _picsiz]
    mov al, byte ptr [eax + _picsiz]
    sar ebx, 4
    and al, 0xf
    {noimm8s} and eax, 0xff
    call sethlinesizes_
    mov eax, dword ptr [_globalorientation]
    and eax, 4
    test eax, eax
    jle engine_at_14c58
    mov eax, dword ptr [_globalposx]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [_globalposy]
    mov dword ptr [_globalposx], eax
    mov ecx, eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [_globalposy], eax
    mov esi, eax
    mov eax, dword ptr [_globalx2]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [_globaly1]
    neg ecx
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [_globalposx], ecx
    mov dword ptr [_globaly1], eax
    mov eax, dword ptr [_globalx1]
    neg esi
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [_globalposy], esi
    mov dword ptr [_globalx1], eax
    mov edi, eax
    mov eax, dword ptr [esp + 0x28]
    neg edi
    mov ebp, eax
    mov dword ptr [_globaly2], eax
    neg ebp
    mov dword ptr [_globalx1], edi
    mov dword ptr [_globaly2], ebp
engine_at_14c58:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x10
    test eax, eax
    jle engine_at_14c8c
    mov eax, dword ptr [_globalx1]
    mov edx, dword ptr [_globaly1]
    mov ebx, dword ptr [_globalposx]
    neg eax
    neg edx
    neg ebx
    mov dword ptr [_globalx1], eax
    mov dword ptr [_globaly1], edx
    mov dword ptr [_globalposx], ebx
engine_at_14c8c:
    mov eax, dword ptr [_globalorientation]
    and eax, 0x20
    test eax, eax
    jle engine_at_14cc2
    mov ecx, dword ptr [_globalx2]
    mov esi, dword ptr [_globaly2]
    mov edi, dword ptr [_globalposy]
    neg ecx
    neg esi
    neg edi
    mov dword ptr [_globalx2], ecx
    mov dword ptr [_globaly2], esi
    mov dword ptr [_globalposy], edi
engine_at_14cc2:
    mov al, byte ptr [_globalxshift]
    mov edx, dword ptr [_globaly1]
    mov cl, al
    shl edx, cl
    mov dword ptr [_asm1], edx
    mov dl, byte ptr [_globalyshift]
    mov ebx, dword ptr [_globalx2]
    mov cl, dl
    shl ebx, cl
    mov ebp, dword ptr [_globalx1]
    mov dword ptr [_asm2], ebx
    mov cl, al
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_globaly2]
    shl ebp, cl
    mov cl, dl
    mov dword ptr [_globalx1], ebp
    shl eax, cl
    xor edx, edx
    xor ecx, ecx
    mov dword ptr [_globaly2], eax
    mov cl, byte ptr [_globalxshift]
    mov eax, dword ptr [_globalposx]
    mov dl, byte ptr [ebx + 0x17]
    add ecx, 0x14
    shl edx, 0x18
    shl eax, cl
    xor ecx, ecx
    add eax, edx
    mov cl, byte ptr [_globalyshift]
    mov edx, dword ptr [_globalposy]
    mov dword ptr [_globalposx], eax
    xor eax, eax
    add ecx, 0x14
    mov al, byte ptr [ebx + 0x19]
    shl edx, cl
    shl eax, 0x18
    sub edx, eax
    mov eax, dword ptr [esp + 0x84]
    mov dword ptr [_globalposy], edx
    call fillpolygon_
engine_at_14d5f:
    mov esi, dword ptr [esp + 0x78]
    mov edi, dword ptr [esp + 0x24]
    inc esi
    add edi, 0x25
    mov dword ptr [esp + 0x78], esi
    mov dword ptr [esp + 0x24], edi
engine_at_14d73:
    mov edi, dword ptr [esp + 0x78]
    movsx eax, word ptr [_numsectors]
    cmp eax, edi
    {disp32} jg engine_at_145c4
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x1c], eax
engine_at_14d8e:
    mov ebp, dword ptr [esp + 0x1c]
    xor eax, eax
    sar ebp, 1
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [esp + 0x1c], ebp
    jmp engine_at_14df3
engine_at_14da0:
    mov eax, dword ptr [esp + 0x1c]
    add eax, ebx
    imul edx, ebx, 0x2b
    imul eax, eax, 0x2b
    movsx edi, word ptr [edx + _tsprite + 31]
    imul ecx, edi, 0x2b
    movsx esi, word ptr [eax + _tsprite + 31]
    imul esi, esi, 0x2b
    mov ecx, dword ptr [ecx + _sprite + 8]
    cmp ecx, dword ptr [esi + _sprite + 8]
    jle engine_at_14def
    test ebx, ebx
    jl engine_at_14def
    mov cx, word ptr [eax + _tsprite + 31]
    mov word ptr [edx + _tsprite + 31], cx
    mov edx, dword ptr [esp + 0x1c]
    mov word ptr [eax + _tsprite + 31], di
    sub ebx, edx
    jmp engine_at_14da0
engine_at_14def:
    inc dword ptr [esp + 0x28]
engine_at_14df3:
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [esp + 0x28]
    sub eax, edx
    cmp eax, ebx
    jg engine_at_14da0
    cmp edx, 1
    jg engine_at_14d8e
    mov eax, dword ptr [esp + 0x14]
    dec eax
    mov dword ptr [esp + 0x78], eax
    {disp32} jmp engine_at_1586e
engine_at_14e18:
    imul eax, esi, 0x2b
    movsx eax, word ptr [eax + _tsprite + 31]
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    add edx, eax
    mov ax, word ptr [edx + 0xc]
    xor ah, ah
    and al, 0x30
    cwde
    mov dword ptr [esp + 0x80], edx
    cmp eax, 0x20
    {disp32} jne engine_at_1586a
    movsx ecx, word ptr [edx + 0x15]
    mov ebx, dword ptr [esp + 0x80]
    mov edx, dword ptr [ecx*4 + _picanm]
    movsx ebx, byte ptr [ebx + 0x13]
    sar edx, 8
    mov eax, dword ptr [ecx*4 + _picanm]
    {noimm8s} and edx, 0xff
    sar eax, 0x10
    movsx edx, dl
    {noimm8s} and eax, 0xff
    add ebx, edx
    mov edx, dword ptr [esp + 0x80]
    movsx eax, al
    movsx edx, byte ptr [edx + 0x14]
    add edx, eax
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0xc]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    jle engine_at_14e9e
    neg ebx
engine_at_14e9e:
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0xc]
    xor ah, ah
    and al, 8
    cwde
    test eax, eax
    jle engine_at_14eb4
    neg edx
engine_at_14eb4:
    mov edi, dword ptr [esp + 0x80]
    movsx edi, word ptr [edi + 0x17]
    lea eax, [edi + 0x200]
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0xc], eax
    movsx eax, word ptr [edi*2 + _sintable]
    mov dword ptr [esp + 0x44], eax
    mov eax, ecx
    movsx eax, word ptr [eax*2 + _tilesizy]
    movsx ecx, word ptr [ecx*2 + _tilesizx]
    mov dword ptr [esp + 8], eax
    mov eax, ecx
    mov esi, dword ptr [esp + 0x80]
    sar eax, 1
    movzx esi, byte ptr [esi + 0x11]
    add eax, ebx
    imul eax, esi
    mov ebp, dword ptr [esp + 8]
    mov edi, dword ptr [esp + 0x80]
    sar ebp, 1
    movzx edi, byte ptr [edi + 0x12]
    add ebp, edx
    imul ebp, edi
    mov dword ptr [esp + 0x4c], ecx
    {noimm8s} mov ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov ebx, eax
    mov eax, dword ptr [esp + 0x44]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x80]
    mov edx, dword ptr [edx]
    mov ebx, ebp
    add edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x20], edx
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x80]
    add edx, eax
    mov eax, dword ptr [esp + 0x44]
    mov dword ptr [esp + 0x48], edx
    imul ebx
    shrd eax, edx, cl
    mov ebp, dword ptr [ebp + 4]
    mov ebx, dword ptr [esp + 0x18]
    add ebp, eax
    mov eax, dword ptr [esp + 0xc]
    imul ebx
    shrd eax, edx, cl
    mov ebx, esi
    mov esi, dword ptr [esp + 8]
    imul esi, edi
    sub ebp, eax
    mov dword ptr [esp + 0x50], ebp
    imul ebx, dword ptr [esp + 0x4c]
    mov eax, dword ptr [esp + 0x44]
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x48]
    sub edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x3c], edx
    imul ebx
    shrd eax, edx, cl
    mov edx, dword ptr [esp + 0x50]
    mov ebx, esi
    add edx, eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x40], edx
    imul ebx
    shrd eax, edx, cl
    mov edi, eax
    neg edi
    mov eax, dword ptr [esp + 0x3c]
    add eax, edi
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esp + 0x48]
    add eax, edi
    {noimm8s} mov esi, 4
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [esp + 0x44]
    mov ebp, dword ptr [esp + 4]
    imul ebx
    shrd eax, edx, cl
    mov edi, eax
    mov eax, dword ptr [esp + 0x40]
    neg edi
    mov dword ptr [esp + 0x84], esi
    add eax, edi
    {noimm8s} mov edx, 2
    mov dword ptr [esp + 0x2c], eax
    mov eax, dword ptr [esp + 0x50]
    {noimm8s} mov ebx, 3
    add eax, edi
    xor ecx, ecx
    mov dword ptr [esp + 0x30], eax
    {noimm8s} mov eax, 1
    mov dword ptr [_xb1 + 4], edx
    mov dword ptr [_xb1], eax
    mov eax, dword ptr [esp + 0x48]
    mov dword ptr [_xb1 + 8], ebx
    sub eax, ebp
    mov ebp, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 0x70]
    sub ebp, eax
    mov edi, dword ptr [esp + 0x6c]
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    neg esi
    mov dword ptr [_xb1 + 12], ecx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_xdim]
    mov edi, dword ptr [esp + 0x68]
    shl edx, 0xf
    mov esi, dword ptr [esp + 0x18]
    add eax, edx
    mov ebx, dword ptr [esp + 0x74]
    mov dword ptr [esp + 0x8c], eax
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov ebx, dword ptr [_ydim]
    shl ebx, 0xf
    add ebx, eax
    mov eax, dword ptr [_xdim]
    mov edx, dword ptr [esp + 0x8c]
    shl eax, 0x10
    mov dword ptr [esp + 0x28], ecx
    cmp eax, edx
    setle cl
    {noimm8s} mov eax, 4
    shl eax, cl
    test edx, edx
    setl cl
    {noimm8s} mov edx, 1
    shl edx, cl
    mov esi, dword ptr [esp + 0x28]
    or eax, edx
    or esi, eax
    mov eax, dword ptr [_ydim]
    {noimm8s} mov edx, 0x40
    shl eax, 0x10
    mov dword ptr [esp + 0x28], esi
    cmp ebx, eax
    setge cl
    shl edx, cl
    test ebx, ebx
    setl al
    xor ecx, ecx
    mov cl, al
    {noimm8s} mov eax, 0x10
    shl eax, cl
    mov edi, esi
    or eax, edx
    mov ebp, dword ptr [esp + 4]
    or edi, eax
    mov eax, dword ptr [esp + 0x8c]
    mov dword ptr [_ry1], ebx
    mov dword ptr [_rx1], eax
    mov eax, dword ptr [esp + 0x3c]
    mov ebx, dword ptr [esp + 0x70]
    sub eax, ebp
    mov ebp, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp]
    mov dword ptr [esp + 0x28], edi
    sub ebp, eax
    mov edi, dword ptr [esp + 0x6c]
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_xdim]
    mov edi, dword ptr [esp + 0x68]
    shl edx, 0xf
    mov esi, dword ptr [esp + 0x18]
    add eax, edx
    mov ebx, dword ptr [esp + 0x74]
    mov dword ptr [esp + 0x8c], eax
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov ebx, dword ptr [_ydim]
    shl ebx, 0xf
    add ebx, eax
    mov eax, dword ptr [_xdim]
    mov edx, dword ptr [esp + 0x8c]
    shl eax, 0x10
    cmp eax, edx
    setle cl
    {noimm8s} mov edx, 4
    shl edx, cl
    mov ecx, dword ptr [esp + 0x8c]
    test ecx, ecx
    setl al
    mov cl, al
    {noimm8s} mov eax, 1
    shl eax, cl
    mov esi, dword ptr [esp + 0x28]
    or eax, edx
    or esi, eax
    mov eax, dword ptr [_ydim]
    {noimm8s} mov edx, 0x40
    shl eax, 0x10
    mov dword ptr [esp + 0x28], esi
    cmp ebx, eax
    setge cl
    {noimm8s} mov eax, 0x10
    shl edx, cl
    test ebx, ebx
    setl cl
    shl eax, cl
    mov edi, esi
    or eax, edx
    mov ebp, dword ptr [esp + 4]
    or edi, eax
    mov eax, dword ptr [esp + 0x8c]
    mov dword ptr [_ry1 + 4], ebx
    mov dword ptr [_rx1 + 4], eax
    mov eax, dword ptr [esp + 0x34]
    mov ebx, dword ptr [esp + 0x70]
    sub eax, ebp
    mov ebp, dword ptr [esp + 0x2c]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp]
    mov dword ptr [esp + 0x28], edi
    sub ebp, eax
    mov edi, dword ptr [esp + 0x6c]
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov edx, dword ptr [_xdim]
    mov edi, dword ptr [esp + 0x68]
    shl edx, 0xf
    mov esi, dword ptr [esp + 0x18]
    add eax, edx
    mov ebx, dword ptr [esp + 0x74]
    mov dword ptr [esp + 0x8c], eax
    mov eax, ebp
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xc
    mov ebx, dword ptr [_ydim]
    shl ebx, 0xf
    add ebx, eax
    mov eax, dword ptr [_xdim]
    mov edx, dword ptr [esp + 0x8c]
    shl eax, 0x10
    cmp eax, edx
    setle cl
    {noimm8s} mov edx, 4
    shl edx, cl
    cmp dword ptr [esp + 0x8c], 0
    setl al
    xor ecx, ecx
    mov cl, al
    {noimm8s} mov eax, 1
    shl eax, cl
    mov esi, dword ptr [esp + 0x28]
    or eax, edx
    mov ebp, dword ptr [esp + 0x8c]
    or esi, eax
    mov eax, dword ptr [_ydim]
    {noimm8s} mov edx, 0x40
    shl eax, 0x10
    mov dword ptr [esp + 0x28], esi
    cmp ebx, eax
    setge cl
    {noimm8s} mov eax, 0x10
    shl edx, cl
    test ebx, ebx
    setl cl
    mov edi, esi
    shl eax, cl
    mov esi, dword ptr [_ry1 + 4]
    or eax, edx
    mov dword ptr [_ry1 + 8], ebx
    or edi, eax
    mov eax, dword ptr [esp + 0x8c]
    mov ecx, dword ptr [_ry1]
    mov dword ptr [_rx1 + 8], eax
    mov eax, dword ptr [_rx1]
    mov edx, dword ptr [_rx1 + 4]
    add eax, ebp
    add ebx, ecx
    sub eax, edx
    mov dword ptr [esp + 0x28], edi
    mov dword ptr [esp + 0x8c], eax
    mov eax, dword ptr [_xdim]
    mov edi, dword ptr [esp + 0x8c]
    shl eax, 0x10
    sub ebx, esi
    cmp eax, edi
    setle cl
    {noimm8s} mov edx, 4
    {noimm8s} mov eax, 1
    shl edx, cl
    test edi, edi
    setl cl
    shl eax, cl
    or eax, edx
    mov edx, dword ptr [esp + 0x28]
    or edx, eax
    mov eax, dword ptr [_ydim]
    mov dword ptr [esp + 0x28], edx
    shl eax, 0x10
    {noimm8s} mov edx, 0x40
    cmp ebx, eax
    setge cl
    {noimm8s} mov eax, 0x10
    shl edx, cl
    test ebx, ebx
    setl cl
    shl eax, cl
    mov ecx, dword ptr [esp + 0x28]
    or eax, edx
    or ecx, eax
    mov dword ptr [esp + 0x28], ecx
    mov dword ptr [_ry1 + 12], ebx
    mov bl, byte ptr [esp + 0x28]
    mov dword ptr [_rx1 + 12], edi
    test bl, 0x55
    {disp32} je engine_at_1586a
    mov eax, dword ptr [_rx1]
    mov dword ptr [esp + 0x58], eax
    mov eax, dword ptr [_ydim]
    mov edx, dword ptr [_ry1]
    shl eax, 0xf
    sub edx, eax
    mov ebx, dword ptr [_xyaspect]
    mov eax, edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_ydim]
    shl edx, 0xf
    add eax, edx
    mov bh, byte ptr [esp + 0x28]
    mov dword ptr [esp + 0x54], eax
    test bh, 0xaa
    je engine_at_153ec
    mov eax, dword ptr [esp + 0x84]
    mov edx, ecx
    call clippoly_
    mov dword ptr [esp + 0x84], eax
    cmp eax, 3
    {disp32} jl engine_at_1586a
engine_at_153ec:
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0x15]
    mov word ptr [_globalpicnum], ax
    cwde
    {noimm8s} test eax, 0xfffff000
    je engine_at_1540e
    xor edi, edi
    mov word ptr [_globalpicnum], di
engine_at_1540e:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    lea edx, [eax + eax]
    cmp word ptr [edx + _tilesizx], 0
    {disp32} jle engine_at_1586a
    cmp word ptr [edx + _tilesizy], 0
    {disp32} jle engine_at_1586a
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_15468
    movsx edx, word ptr [esp + 0x78]
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_15468:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_1547e
    call loadtile_
engine_at_1547e:
    movsx eax, word ptr [_globalpicnum]
    mov eax, dword ptr [eax*4 + _waloff]
    mov edx, dword ptr [esp + 0x80]
    mov dword ptr [_globalbufplc], eax
    movsx edx, word ptr [edx + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov dl, byte ptr [eax + _sector + 26]
    and dl, 1
    {noimm8s} and edx, 0xff
    test edx, edx
    jle engine_at_154c4
    movsx eax, byte ptr [eax + _sector + 20]
    jmp engine_at_154cb
engine_at_154c4:
    movsx eax, byte ptr [eax + _sector + 21]
engine_at_154cb:
    mov dword ptr [_globalshade], eax
    mov eax, dword ptr [esp + 0x80]
    mov edi, dword ptr [_globalshade]
    movsx eax, byte ptr [eax + 0xe]
    movsx edx, word ptr [_numpalookups]
    add eax, edi
    dec edx
    add eax, 6
    cmp eax, edx
    jl engine_at_154f4
    mov eax, edx
engine_at_154f4:
    test eax, eax
    jle engine_at_1551e
    mov edx, dword ptr [esp + 0x80]
    mov ebp, dword ptr [_globalshade]
    movsx edx, byte ptr [edx + 0xe]
    movsx eax, word ptr [_numpalookups]
    add edx, ebp
    dec eax
    add edx, 6
    cmp edx, eax
    jge engine_at_15520
    mov eax, edx
    jmp engine_at_15520
engine_at_1551e:
    xor eax, eax
engine_at_15520:
    mov ebx, dword ptr [esp + 0x80]
    mov dword ptr [_globalshade], eax
    xor edx, edx
    mov dl, byte ptr [ebx + 0xf]
    shl eax, 8
    mov edx, dword ptr [edx*4 + _palookup]
    add edx, eax
    mov eax, dword ptr [_globalhisibility]
    mov dword ptr [_globvis], eax
    mov eax, dword ptr [esp + 0x24]
    mov dword ptr [_asm3], edx
    mov ch, byte ptr [eax + 0x1e]
    test ch, ch
    je engine_at_15570
    mov al, ch
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_15570:
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0xc]
    xor ah, ah
    and al, 2
    cwde
    sar eax, 1
    inc eax
    mov edx, dword ptr [esp + 0x48]
    mov byte ptr [_globalpolytype], al
    mov eax, dword ptr [esp + 0x3c]
    sub eax, edx
    mov edx, eax
    imul edx, eax
    mov ebp, dword ptr [esp + 0x40]
    sub ebp, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x18], eax
    mov eax, ebp
    imul eax, ebp
    add edx, eax
    mov dword ptr [esp + 0x28], edx
    {disp32} je engine_at_1586a
    {noimm8s} mov eax, 0x40000000
    mov edx, eax
    mov edi, dword ptr [esp + 0x28]
    sar edx, 0x1f
    idiv edi
    mov ebx, dword ptr [esp + 0x5c]
    mov esi, ebp
    mov edi, dword ptr [esp + 0x60]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x5c]
    imul ebx
    shrd eax, edx, 0xa
    mov esi, ebp
    mov ebx, dword ptr [esp + 0x60]
    mov dword ptr [_globalx1], eax
    neg esi
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    mov ebp, dword ptr [esp + 0x30]
    imul ebx
    shrd eax, edx, 0xa
    mov dword ptr [_globaly1], eax
    mov eax, dword ptr [esp + 0x50]
    sub eax, ebp
    mov dword ptr [esp + 0x18], eax
    mov edx, dword ptr [esp + 0x18]
    imul edx, edx
    mov ebp, dword ptr [esp + 0x38]
    mov eax, dword ptr [esp + 0x48]
    sub ebp, eax
    mov eax, ebp
    imul eax, ebp
    add edx, eax
    mov dword ptr [esp + 0x28], edx
    {disp32} je engine_at_1586a
    {noimm8s} mov eax, 0x40000000
    mov edx, eax
    mov esi, dword ptr [esp + 0x28]
    sar edx, 0x1f
    idiv esi
    mov edi, dword ptr [esp + 0x60]
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x28], eax
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x5c]
    imul ebx
    shrd eax, edx, 0xa
    mov esi, ebp
    mov ebx, dword ptr [esp + 0x60]
    mov dword ptr [_globalx2], eax
    neg esi
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xa
    mov ebx, dword ptr [esp + 0x28]
    imul ebx
    shrd eax, edx, 0xa
    mov dword ptr [_globaly2], eax
    movsx eax, word ptr [_globalpicnum]
    mov al, byte ptr [eax + _picsiz]
    {noimm8s} and eax, 0xff
    mov edx, dword ptr [esp + 0x4c]
    mov edi, eax
    mov dword ptr [esp + 0x18], eax
    and edi, 0xf
    mov ebp, eax
    mov dword ptr [esp + 0x18], edi
    {noimm8s} mov eax, 1
    mov cl, byte ptr [esp + 0x18]
    sar ebp, 4
    shl eax, cl
    and ebp, 0xf
    cmp eax, edx
    je engine_at_15723
    lea ebx, [edi + 1]
    mov eax, dword ptr [_globalx1]
    mov dword ptr [esp + 0x18], ebx
    mov ecx, ebx
    mov ebx, edx
    imul ebx
    shrd eax, edx, cl
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [_globaly1]
    imul ebx
    shrd eax, edx, cl
    mov dword ptr [_globaly1], eax
engine_at_15723:
    mov eax, dword ptr [esp + 0x58]
    mov edx, dword ptr [_xdim]
    sar eax, 8
    shl edx, 7
    sub eax, edx
    mov edx, dword ptr [esp + 0x54]
    mov dword ptr [esp + 0x58], eax
    mov eax, dword ptr [_ydim]
    sar edx, 8
    shl eax, 7
    mov edi, dword ptr [_globaly1]
    sub edx, eax
    mov ebx, dword ptr [_globalx1]
    mov ecx, edx
    mov esi, dword ptr [esp + 0x58]
    neg ecx
    neg esi
    mov eax, ecx
    mov dword ptr [esp + 0x54], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x1c
    mov edi, dword ptr [_globaly2]
    mov ebx, dword ptr [_globalx2]
    mov dword ptr [_globalposx], eax
    mov esi, ecx
    mov eax, dword ptr [esp + 0x58]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x1c
    mov dword ptr [_globalposy], eax
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0xc]
    xor ah, ah
    and al, 2
    cwde
    test eax, eax
    jne engine_at_157c1
    mov eax, dword ptr [esp + 0x18]
    mov ebx, ebp
    call msethlineshift_
    jmp engine_at_157cc
engine_at_157c1:
    mov eax, dword ptr [esp + 0x18]
    mov ebx, ebp
    call tsethlineshift_
engine_at_157cc:
    mov eax, dword ptr [esp + 0x80]
    mov ax, word ptr [eax + 0xc]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    jle engine_at_1580a
    mov ecx, dword ptr [_globalx1]
    mov esi, dword ptr [_globaly1]
    mov edi, dword ptr [_globalposx]
    neg ecx
    neg esi
    neg edi
    mov dword ptr [_globalx1], ecx
    mov dword ptr [_globaly1], esi
    mov dword ptr [_globalposx], edi
engine_at_1580a:
    mov eax, dword ptr [_globaly1]
    mov ebp, dword ptr [_globalx1]
    mov edx, dword ptr [_globaly2]
    mov ebx, dword ptr [_globalposy]
    shl eax, 2
    shl ebp, 2
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [_globalposx]
    shl edx, 2
    shl eax, 0x16
    shl ebx, 0x16
    mov dword ptr [_globalposx], eax
    mov eax, dword ptr [_globalx2]
    mov dword ptr [_globalx1], ebp
    shl eax, 2
    mov dword ptr [_globaly2], edx
    mov dword ptr [_asm2], eax
    mov eax, dword ptr [esp + 0x84]
    mov dword ptr [_globalposy], ebx
    call fillpolygon_
engine_at_1586a:
    dec dword ptr [esp + 0x78]
engine_at_1586e:
    mov esi, dword ptr [esp + 0x78]
    test esi, esi
    {disp32} jge engine_at_14e18
    {noimm8s} add esp, 0x90
    pop ebp
    pop edi
    pop esi
    ret
clippoly_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x50
    push eax
    push edx
    mov eax, dword ptr [_windowx1]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [_windowy1]
    mov edx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x24], eax
    shl edx, 0x10
    mov ebx, dword ptr [esp + 0x24]
    mov eax, dword ptr [_windowx2]
    mov dword ptr [esp + 0x20], edx
    inc eax
    shl ebx, 0x10
    mov dword ptr [esp + 0x1c], eax
    mov dword ptr [esp + 0x24], ebx
    mov eax, dword ptr [_windowy2]
    mov ecx, dword ptr [esp + 0x1c]
    inc eax
    shl ecx, 0x10
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 0x1c], ecx
    mov esi, eax
    mov eax, dword ptr [esp]
    shl esi, 0x10
    and eax, 0x22
    mov dword ptr [esp + 0x18], esi
    test eax, eax
    {disp32} jle engine_at_15f70
    xor edi, edi
    xor ebx, ebx
    mov dword ptr [esp + 0x50], edi
    mov dword ptr [esp + 0x28], edi
    mov dword ptr [esp + 0x4c], edi
engine_at_158fc:
    mov ebp, dword ptr [esp + 0x20]
    sub ebp, dword ptr [ebx*4 + _rx1]
engine_at_15907:
    mov ecx, ebx
    shl ecx, 2
    mov edi, dword ptr [ecx + _xb1]
    {noimm8s} mov esi, 0xffffffff
    mov edx, dword ptr [edi*4 + _rx1]
    mov dword ptr [ecx + _xb1], esi
    mov esi, ebp
    mov ebp, dword ptr [esp + 0x20]
    sub ebp, edx
    test esi, esi
    jge engine_at_1595c
    mov edx, dword ptr [esp + 0x50]
    mov eax, dword ptr [ecx + _rx1]
    mov dword ptr [edx*4 + _rx2], eax
    mov eax, dword ptr [ecx + _ry1]
    mov dword ptr [edx*4 + _ry2], eax
    lea eax, [edx + 1]
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [edx*4 + _xb2], eax
engine_at_1595c:
    mov eax, esi
    xor eax, ebp
    test eax, eax
    {disp32} jge engine_at_15a1a
    mov eax, esi
    sub eax, ebp
    shl ebx, 2
    mov dword ptr [esp + 0x10], eax
    mov eax, edi
    mov dword ptr [esp + 0x54], ebx
    shl eax, 2
    mov ebx, dword ptr [ebx + _rx1]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [eax + _rx1]
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _rx1]
    mov edx, dword ptr [esp + 0x50]
    shl edx, 2
    add eax, ecx
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [edx + _rx2], eax
    mov edx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [edx + _ry1]
    mov ebx, dword ptr [eax + _ry1]
    mov eax, edx
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _ry1]
    mov edx, dword ptr [esp + 0xc]
    add eax, ecx
    mov dword ptr [edx + _ry2], eax
    test esi, esi
    jge engine_at_15a08
    mov eax, dword ptr [esp + 0x4c]
    mov edx, dword ptr [esp + 0x50]
    lea esi, [eax + 1]
    mov word ptr [eax*2 + _p2], dx
    mov dword ptr [esp + 0x4c], esi
engine_at_15a08:
    mov edx, dword ptr [esp + 0x50]
    lea eax, [edx + 1]
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [edx*4 + _xb2], eax
engine_at_15a1a:
    mov eax, dword ptr [edi*4 + _xb1]
    mov ebx, edi
    test eax, eax
    {disp32} jge engine_at_15907
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x50]
    add eax, 3
    cmp eax, edx
    jg engine_at_15a4d
    mov eax, edx
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [eax*4 + _radarang2 + 3196], edx
    jmp engine_at_15a55
engine_at_15a4d:
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x50], eax
engine_at_15a55:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [esp + 4]
engine_at_15a5e:
    cmp ebx, ecx
    jge engine_at_15a6f
    cmp dword ptr [ebx*4 + _xb1], 0
    jge engine_at_15a6f
    inc ebx
    jmp engine_at_15a5e
engine_at_15a6f:
    cmp ebx, dword ptr [esp + 4]
    {disp32} jl engine_at_158fc
    cmp dword ptr [esp + 0x50], 2
    jg engine_at_15a87
engine_at_15a80:
    xor ebx, ebx
    {disp32} jmp engine_at_16607
engine_at_15a87:
    {noimm8s} mov ebx, 1
    {disp32} jmp engine_at_15c26
engine_at_15a91:
    xor edi, edi
    {disp32} jmp engine_at_15c1d
engine_at_15a98:
    lea eax, [ebx + ebx]
    lea ecx, [edi + edi]
    mov dword ptr [esp + 0x3c], eax
    mov dword ptr [esp + 0x44], ecx
    movsx edx, word ptr [eax + _p2]
    movsx ecx, word ptr [ecx + _p2]
    mov eax, dword ptr [edx*4 + _xb2]
    mov esi, dword ptr [ecx*4 + _xb2]
    shl eax, 2
    mov dword ptr [esp + 8], esi
    mov dword ptr [esp + 0x14], eax
    mov esi, dword ptr [edx*4 + _rx2]
    mov ebp, dword ptr [eax + _rx2]
    mov eax, esi
    sub eax, ebp
    test eax, eax
    jns engine_at_15ae4
    neg eax
engine_at_15ae4:
    mov ebp, eax
    mov eax, dword ptr [esp + 0x14]
    mov esi, dword ptr [edx*4 + _ry2]
    sub esi, dword ptr [eax + _ry2]
    mov eax, esi
    test eax, eax
    jns engine_at_15aff
    neg eax
engine_at_15aff:
    lea esi, [eax + ebp]
    mov eax, dword ptr [ecx*4 + _rx2]
    mov ebp, dword ptr [esp + 8]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _rx2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15b26
    neg eax
engine_at_15b26:
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [ecx*4 + _ry2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _ry2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15b4a
    neg eax
engine_at_15b4a:
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    add eax, dword ptr [esp + 0xc]
    add esi, eax
    mov eax, dword ptr [edx*4 + _rx2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _rx2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15b78
    neg eax
engine_at_15b78:
    mov dword ptr [esp + 0xc], eax
    mov edx, dword ptr [edx*4 + _ry2]
    mov eax, dword ptr [ebp*4 + _ry2]
    sub edx, eax
    mov eax, edx
    mov ebp, dword ptr [esp + 0xc]
    test eax, eax
    jns engine_at_15b98
    neg eax
engine_at_15b98:
    add ebp, eax
    mov eax, dword ptr [ecx*4 + _rx2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _rx2]
    sub edx, eax
    mov eax, edx
    test eax, eax
    jns engine_at_15bbd
    neg eax
engine_at_15bbd:
    mov edx, eax
    mov eax, dword ptr [ecx*4 + _ry2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _ry2]
    sub ecx, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_15be2
    neg eax
engine_at_15be2:
    add eax, edx
    add ebp, eax
    cmp ebp, esi
    jge engine_at_15c1c
    mov ecx, dword ptr [esp + 0x44]
    mov edx, dword ptr [esp + 0x3c]
    movsx ecx, word ptr [ecx + _p2]
    movsx edx, word ptr [edx + _p2]
    mov eax, dword ptr [ecx*4 + _xb2]
    mov esi, dword ptr [edx*4 + _xb2]
    mov dword ptr [edx*4 + _xb2], eax
    mov dword ptr [ecx*4 + _xb2], esi
engine_at_15c1c:
    inc edi
engine_at_15c1d:
    cmp edi, ebx
    {disp32} jl engine_at_15a98
    inc ebx
engine_at_15c26:
    cmp ebx, dword ptr [esp + 0x4c]
    {disp32} jl engine_at_15a91
    xor edx, edx
    xor ebx, ebx
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0x28], edx
    mov dword ptr [esp + 0x4c], edx
engine_at_15c40:
    mov ebp, dword ptr [esp + 0x24]
    sub ebp, dword ptr [ebx*4 + _ry2]
engine_at_15c4b:
    mov ecx, ebx
    shl ecx, 2
    {noimm8s} mov eax, 0xffffffff
    mov edi, dword ptr [ecx + _xb2]
    mov esi, ebp
    mov ebp, dword ptr [esp + 0x24]
    mov edx, dword ptr [edi*4 + _ry2]
    mov dword ptr [ecx + _xb2], eax
    sub ebp, edx
    test esi, esi
    jge engine_at_15ca0
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [ecx + _rx2]
    mov dword ptr [edx*4 + _rx1], eax
    mov eax, dword ptr [ecx + _ry2]
    mov dword ptr [edx*4 + _ry1], eax
    lea eax, [edx + 1]
    mov dword ptr [esp + 4], eax
    mov dword ptr [edx*4 + _xb1], eax
engine_at_15ca0:
    mov eax, esi
    xor eax, ebp
    test eax, eax
    {disp32} jge engine_at_15d5e
    mov eax, esi
    sub eax, ebp
    shl ebx, 2
    mov dword ptr [esp + 0x10], eax
    mov eax, edi
    mov dword ptr [esp + 0x54], ebx
    shl eax, 2
    mov ebx, dword ptr [ebx + _rx2]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [eax + _rx2]
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _rx2]
    mov edx, dword ptr [esp + 4]
    shl edx, 2
    add eax, ecx
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [edx + _rx1], eax
    mov edx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [edx + _ry2]
    mov ebx, dword ptr [eax + _ry2]
    mov eax, edx
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _ry2]
    mov edx, dword ptr [esp + 0xc]
    add eax, ecx
    mov dword ptr [edx + _ry1], eax
    test esi, esi
    jge engine_at_15d4c
    mov eax, dword ptr [esp + 0x4c]
    mov edx, dword ptr [esp + 4]
    lea esi, [eax + 1]
    mov word ptr [eax*2 + _p2], dx
    mov dword ptr [esp + 0x4c], esi
engine_at_15d4c:
    mov edx, dword ptr [esp + 4]
    lea eax, [edx + 1]
    mov dword ptr [esp + 4], eax
    mov dword ptr [edx*4 + _xb1], eax
engine_at_15d5e:
    mov eax, dword ptr [edi*4 + _xb2]
    mov ebx, edi
    test eax, eax
    {disp32} jge engine_at_15c4b
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 4]
    add eax, 3
    cmp eax, edx
    jg engine_at_15d91
    mov eax, edx
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [eax*4 + _xb2 + 8188], edx
    jmp engine_at_15d99
engine_at_15d91:
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 4], eax
engine_at_15d99:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [esp + 0x50]
engine_at_15da2:
    cmp ebx, ecx
    jge engine_at_15db3
    cmp dword ptr [ebx*4 + _xb2], 0
    jge engine_at_15db3
    inc ebx
    jmp engine_at_15da2
engine_at_15db3:
    cmp ebx, dword ptr [esp + 0x50]
    {disp32} jl engine_at_15c40
    cmp dword ptr [esp + 4], 2
    {disp32} jle engine_at_15a80
    {noimm8s} mov ebx, 1
    {disp32} jmp engine_at_15f66
engine_at_15dd2:
    xor edi, edi
    {disp32} jmp engine_at_15f5d
engine_at_15dd9:
    lea eax, [ebx + ebx]
    lea edx, [edi + edi]
    mov dword ptr [esp + 0x38], eax
    mov dword ptr [esp + 0x48], edx
    movsx ebp, word ptr [eax + _p2]
    movsx edx, word ptr [edx + _p2]
    mov eax, dword ptr [ebp*4 + _xb1]
    mov ecx, dword ptr [edx*4 + _xb1]
    shl eax, 2
    mov dword ptr [esp + 8], ecx
    mov dword ptr [esp + 0x14], eax
    mov ecx, dword ptr [ebp*4 + _rx1]
    mov esi, dword ptr [eax + _rx1]
    mov eax, ecx
    sub eax, esi
    test eax, eax
    jns engine_at_15e25
    neg eax
engine_at_15e25:
    mov esi, eax
    mov eax, dword ptr [esp + 0x14]
    mov ecx, dword ptr [ebp*4 + _ry1]
    sub ecx, dword ptr [eax + _ry1]
    mov eax, ecx
    test eax, eax
    jns engine_at_15e40
    neg eax
engine_at_15e40:
    add esi, eax
    mov eax, dword ptr [edx*4 + _rx1]
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _rx1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15e66
    neg eax
engine_at_15e66:
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [edx*4 + _ry1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _ry1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15e8a
    neg eax
engine_at_15e8a:
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    add eax, dword ptr [esp + 0xc]
    add esi, eax
    mov eax, dword ptr [ebp*4 + _rx1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _rx1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_15eb8
    neg eax
engine_at_15eb8:
    mov dword ptr [esp + 0xc], eax
    mov ebp, dword ptr [ebp*4 + _ry1]
    mov eax, dword ptr [ecx*4 + _ry1]
    sub ebp, eax
    mov eax, ebp
    mov ebp, dword ptr [esp + 0xc]
    test eax, eax
    jns engine_at_15ed8
    neg eax
engine_at_15ed8:
    add ebp, eax
    mov eax, dword ptr [edx*4 + _rx1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _rx1]
    sub ecx, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_15efd
    neg eax
engine_at_15efd:
    mov ecx, eax
    mov eax, dword ptr [edx*4 + _ry1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _ry1]
    sub edx, eax
    mov eax, edx
    test eax, eax
    jns engine_at_15f22
    neg eax
engine_at_15f22:
    add eax, ecx
    add ebp, eax
    cmp ebp, esi
    jge engine_at_15f5c
    mov ecx, dword ptr [esp + 0x48]
    mov edx, dword ptr [esp + 0x38]
    movsx ecx, word ptr [ecx + _p2]
    movsx edx, word ptr [edx + _p2]
    mov esi, dword ptr [ecx*4 + _xb1]
    mov eax, dword ptr [edx*4 + _xb1]
    mov dword ptr [edx*4 + _xb1], esi
    mov dword ptr [ecx*4 + _xb1], eax
engine_at_15f5c:
    inc edi
engine_at_15f5d:
    cmp edi, ebx
    {disp32} jl engine_at_15dd9
    inc ebx
engine_at_15f66:
    cmp ebx, dword ptr [esp + 0x4c]
    {disp32} jl engine_at_15dd2
engine_at_15f70:
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x88
    test eax, eax
    {disp32} jle engine_at_16603
    xor ebx, ebx
    mov dword ptr [esp + 0x50], ebx
    mov dword ptr [esp + 0x28], ebx
    mov dword ptr [esp + 0x4c], ebx
engine_at_15f8e:
    mov edi, dword ptr [esp + 0x1c]
    mov ebp, dword ptr [ebx*4 + _rx1]
    sub ebp, edi
engine_at_15f9b:
    mov edx, ebx
    shl edx, 2
    {noimm8s} mov eax, 0xffffffff
    mov edi, dword ptr [edx + _xb1]
    mov ecx, dword ptr [esp + 0x1c]
    mov esi, ebp
    mov ebp, dword ptr [edi*4 + _rx1]
    mov dword ptr [edx + _xb1], eax
    sub ebp, ecx
    test esi, esi
    jge engine_at_15ff0
    mov ecx, dword ptr [esp + 0x50]
    mov eax, dword ptr [edx + _rx1]
    mov dword ptr [ecx*4 + _rx2], eax
    mov eax, dword ptr [edx + _ry1]
    mov dword ptr [ecx*4 + _ry2], eax
    lea eax, [ecx + 1]
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [ecx*4 + _xb2], eax
engine_at_15ff0:
    mov eax, esi
    xor eax, ebp
    test eax, eax
    {disp32} jge engine_at_160ae
    mov eax, esi
    sub eax, ebp
    shl ebx, 2
    mov dword ptr [esp + 0x10], eax
    mov eax, edi
    mov dword ptr [esp + 0x54], ebx
    shl eax, 2
    mov ebx, dword ptr [ebx + _rx1]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [eax + _rx1]
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _rx1]
    mov edx, dword ptr [esp + 0x50]
    shl edx, 2
    add eax, ecx
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [edx + _rx2], eax
    mov edx, dword ptr [esp + 0x14]
    mov eax, dword ptr [esp + 0x54]
    mov edx, dword ptr [edx + _ry1]
    mov ebx, dword ptr [eax + _ry1]
    mov eax, edx
    mov ecx, dword ptr [esp + 0x10]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x54]
    mov ecx, dword ptr [edx + _ry1]
    mov edx, dword ptr [esp + 0xc]
    add eax, ecx
    mov dword ptr [edx + _ry2], eax
    test esi, esi
    jge engine_at_1609c
    mov eax, dword ptr [esp + 0x4c]
    mov edx, dword ptr [esp + 0x50]
    lea esi, [eax + 1]
    mov word ptr [eax*2 + _p2], dx
    mov dword ptr [esp + 0x4c], esi
engine_at_1609c:
    mov edx, dword ptr [esp + 0x50]
    lea eax, [edx + 1]
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [edx*4 + _xb2], eax
engine_at_160ae:
    mov eax, dword ptr [edi*4 + _xb1]
    mov ebx, edi
    test eax, eax
    {disp32} jge engine_at_15f9b
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 0x50]
    add eax, 3
    cmp eax, edx
    jg engine_at_160e1
    mov eax, edx
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [eax*4 + _radarang2 + 3196], edx
    jmp engine_at_160e9
engine_at_160e1:
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x50], eax
engine_at_160e9:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [esp + 4]
engine_at_160f2:
    cmp ebx, ecx
    jge engine_at_16103
    cmp dword ptr [ebx*4 + _xb1], 0
    jge engine_at_16103
    inc ebx
    jmp engine_at_160f2
engine_at_16103:
    cmp ebx, dword ptr [esp + 4]
    {disp32} jl engine_at_15f8e
    cmp dword ptr [esp + 0x50], 2
    {disp32} jle engine_at_15a80
    {noimm8s} mov ebx, 1
    {disp32} jmp engine_at_162b7
engine_at_16122:
    xor edi, edi
    {disp32} jmp engine_at_162ae
engine_at_16129:
    lea eax, [ebx + ebx]
    lea ecx, [edi + edi]
    mov dword ptr [esp + 0x2c], eax
    mov dword ptr [esp + 0x34], ecx
    movsx edx, word ptr [eax + _p2]
    movsx ecx, word ptr [ecx + _p2]
    mov eax, dword ptr [edx*4 + _xb2]
    mov esi, dword ptr [ecx*4 + _xb2]
    shl eax, 2
    mov dword ptr [esp + 8], esi
    mov dword ptr [esp + 0x14], eax
    mov esi, dword ptr [edx*4 + _rx2]
    mov ebp, dword ptr [eax + _rx2]
    mov eax, esi
    sub eax, ebp
    test eax, eax
    jns engine_at_16175
    neg eax
engine_at_16175:
    mov ebp, eax
    mov eax, dword ptr [esp + 0x14]
    mov esi, dword ptr [edx*4 + _ry2]
    sub esi, dword ptr [eax + _ry2]
    mov eax, esi
    test eax, eax
    jns engine_at_16190
    neg eax
engine_at_16190:
    lea esi, [eax + ebp]
    mov eax, dword ptr [ecx*4 + _rx2]
    mov ebp, dword ptr [esp + 8]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _rx2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_161b7
    neg eax
engine_at_161b7:
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [ecx*4 + _ry2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _ry2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_161db
    neg eax
engine_at_161db:
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esp + 0x10]
    add eax, dword ptr [esp + 0xc]
    add esi, eax
    mov eax, dword ptr [edx*4 + _rx2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ebp*4 + _rx2]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_16209
    neg eax
engine_at_16209:
    mov dword ptr [esp + 0xc], eax
    mov edx, dword ptr [edx*4 + _ry2]
    mov eax, dword ptr [ebp*4 + _ry2]
    sub edx, eax
    mov eax, edx
    mov ebp, dword ptr [esp + 0xc]
    test eax, eax
    jns engine_at_16229
    neg eax
engine_at_16229:
    add ebp, eax
    mov eax, dword ptr [ecx*4 + _rx2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _rx2]
    sub edx, eax
    mov eax, edx
    test eax, eax
    jns engine_at_1624e
    neg eax
engine_at_1624e:
    mov edx, eax
    mov eax, dword ptr [ecx*4 + _ry2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _ry2]
    sub ecx, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_16273
    neg eax
engine_at_16273:
    add eax, edx
    add ebp, eax
    cmp ebp, esi
    jge engine_at_162ad
    mov ecx, dword ptr [esp + 0x34]
    mov edx, dword ptr [esp + 0x2c]
    movsx ecx, word ptr [ecx + _p2]
    movsx edx, word ptr [edx + _p2]
    mov eax, dword ptr [ecx*4 + _xb2]
    mov esi, dword ptr [edx*4 + _xb2]
    mov dword ptr [edx*4 + _xb2], eax
    mov dword ptr [ecx*4 + _xb2], esi
engine_at_162ad:
    inc edi
engine_at_162ae:
    cmp edi, ebx
    {disp32} jl engine_at_16129
    inc ebx
engine_at_162b7:
    cmp ebx, dword ptr [esp + 0x4c]
    {disp32} jl engine_at_16122
    xor edx, edx
    xor ebx, ebx
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0x28], edx
    mov dword ptr [esp + 0x4c], edx
engine_at_162d1:
    mov esi, dword ptr [esp + 0x18]
    mov ebp, dword ptr [ebx*4 + _ry2]
    sub ebp, esi
engine_at_162de:
    mov edx, ebx
    shl edx, 2
    {noimm8s} mov eax, 0xffffffff
    mov edi, dword ptr [edx + _xb2]
    mov ecx, dword ptr [esp + 0x18]
    mov esi, ebp
    mov ebp, dword ptr [edi*4 + _ry2]
    mov dword ptr [edx + _xb2], eax
    sub ebp, ecx
    test esi, esi
    jge engine_at_16333
    mov ecx, dword ptr [esp + 4]
    mov eax, dword ptr [edx + _rx2]
    mov dword ptr [ecx*4 + _rx1], eax
    mov eax, dword ptr [edx + _ry2]
    mov dword ptr [ecx*4 + _ry1], eax
    lea eax, [ecx + 1]
    mov dword ptr [esp + 4], eax
    mov dword ptr [ecx*4 + _xb1], eax
engine_at_16333:
    mov eax, esi
    xor eax, ebp
    test eax, eax
    {disp32} jge engine_at_163f1
    mov eax, esi
    sub eax, ebp
    shl ebx, 2
    mov dword ptr [esp + 0x14], eax
    mov eax, edi
    mov dword ptr [esp + 0xc], ebx
    shl eax, 2
    mov ebx, dword ptr [ebx + _rx2]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [eax + _rx2]
    mov ecx, dword ptr [esp + 0x14]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0xc]
    mov ecx, dword ptr [edx + _rx2]
    mov edx, dword ptr [esp + 4]
    shl edx, 2
    add eax, ecx
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [edx + _rx1], eax
    mov edx, dword ptr [esp + 0x54]
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [edx + _ry2]
    mov ebx, dword ptr [eax + _ry2]
    mov eax, edx
    mov ecx, dword ptr [esp + 0x14]
    sub eax, ebx
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0xc]
    mov ecx, dword ptr [edx + _ry2]
    mov edx, dword ptr [esp + 0x10]
    add eax, ecx
    mov dword ptr [edx + _ry1], eax
    test esi, esi
    jge engine_at_163df
    mov eax, dword ptr [esp + 0x4c]
    mov edx, dword ptr [esp + 4]
    lea esi, [eax + 1]
    mov word ptr [eax*2 + _p2], dx
    mov dword ptr [esp + 0x4c], esi
engine_at_163df:
    mov edx, dword ptr [esp + 4]
    lea eax, [edx + 1]
    mov dword ptr [esp + 4], eax
    mov dword ptr [edx*4 + _xb1], eax
engine_at_163f1:
    mov eax, dword ptr [edi*4 + _xb2]
    mov ebx, edi
    test eax, eax
    {disp32} jge engine_at_162de
    mov eax, dword ptr [esp + 0x28]
    mov edx, dword ptr [esp + 4]
    add eax, 3
    cmp eax, edx
    jg engine_at_16424
    mov eax, edx
    mov edx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 0x28], eax
    mov dword ptr [eax*4 + _xb2 + 8188], edx
    jmp engine_at_1642c
engine_at_16424:
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp + 4], eax
engine_at_1642c:
    {noimm8s} mov ebx, 1
    mov ecx, dword ptr [esp + 0x50]
engine_at_16435:
    cmp ebx, ecx
    jge engine_at_16446
    cmp dword ptr [ebx*4 + _xb2], 0
    jge engine_at_16446
    inc ebx
    jmp engine_at_16435
engine_at_16446:
    cmp ebx, dword ptr [esp + 0x50]
    {disp32} jl engine_at_162d1
    cmp dword ptr [esp + 4], 2
    {disp32} jle engine_at_15a80
    {noimm8s} mov ebx, 1
    {disp32} jmp engine_at_165f9
engine_at_16465:
    xor edi, edi
    {disp32} jmp engine_at_165f0
engine_at_1646c:
    lea eax, [ebx + ebx]
    lea edx, [edi + edi]
    mov dword ptr [esp + 0x40], eax
    mov dword ptr [esp + 0x30], edx
    movsx ebp, word ptr [eax + _p2]
    movsx edx, word ptr [edx + _p2]
    mov eax, dword ptr [ebp*4 + _xb1]
    mov ecx, dword ptr [edx*4 + _xb1]
    shl eax, 2
    mov dword ptr [esp + 8], ecx
    mov dword ptr [esp + 0x10], eax
    mov ecx, dword ptr [ebp*4 + _rx1]
    mov esi, dword ptr [eax + _rx1]
    mov eax, ecx
    sub eax, esi
    test eax, eax
    jns engine_at_164b8
    neg eax
engine_at_164b8:
    mov esi, eax
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [ebp*4 + _ry1]
    sub ecx, dword ptr [eax + _ry1]
    mov eax, ecx
    test eax, eax
    jns engine_at_164d3
    neg eax
engine_at_164d3:
    add esi, eax
    mov eax, dword ptr [edx*4 + _rx1]
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _rx1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_164f9
    neg eax
engine_at_164f9:
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [edx*4 + _ry1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _ry1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_1651d
    neg eax
engine_at_1651d:
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x14]
    add eax, dword ptr [esp + 0x54]
    add esi, eax
    mov eax, dword ptr [ebp*4 + _rx1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [ecx*4 + _rx1]
    sub dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_1654b
    neg eax
engine_at_1654b:
    mov dword ptr [esp + 0x54], eax
    mov ebp, dword ptr [ebp*4 + _ry1]
    mov eax, dword ptr [ecx*4 + _ry1]
    sub ebp, eax
    mov eax, ebp
    mov ebp, dword ptr [esp + 0x54]
    test eax, eax
    jns engine_at_1656b
    neg eax
engine_at_1656b:
    add ebp, eax
    mov eax, dword ptr [edx*4 + _rx1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _rx1]
    sub ecx, eax
    mov eax, ecx
    test eax, eax
    jns engine_at_16590
    neg eax
engine_at_16590:
    mov ecx, eax
    mov eax, dword ptr [edx*4 + _ry1]
    mov dword ptr [esp + 0x54], eax
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x54]
    mov eax, dword ptr [eax + _ry1]
    sub edx, eax
    mov eax, edx
    test eax, eax
    jns engine_at_165b5
    neg eax
engine_at_165b5:
    add eax, ecx
    add ebp, eax
    cmp ebp, esi
    jge engine_at_165ef
    mov edx, dword ptr [esp + 0x30]
    mov ecx, dword ptr [esp + 0x40]
    movsx edx, word ptr [edx + _p2]
    movsx ecx, word ptr [ecx + _p2]
    mov eax, dword ptr [edx*4 + _xb1]
    mov esi, dword ptr [ecx*4 + _xb1]
    mov dword ptr [ecx*4 + _xb1], eax
    mov dword ptr [edx*4 + _xb1], esi
engine_at_165ef:
    inc edi
engine_at_165f0:
    cmp edi, ebx
    {disp32} jl engine_at_1646c
    inc ebx
engine_at_165f9:
    cmp ebx, dword ptr [esp + 0x4c]
    {disp32} jl engine_at_16465
engine_at_16603:
    mov ebx, dword ptr [esp + 4]
engine_at_16607:
    mov eax, ebx
    add esp, 0x58
    {disp32} jmp engine_at_0d15
fillpolygon_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x58
    mov ebx, eax
    {noimm8s} mov edx, 0x7fffffff
    {noimm8s} mov ecx, 0x80000000
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0xc], ecx
    lea ecx, [eax - 1]
    jmp engine_at_16663
engine_at_16633:
    mov eax, dword ptr [ecx*4 + _ry1]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 4]
    mov esi, dword ptr [esp + 0x28]
    cmp eax, esi
    jl engine_at_1664c
    mov eax, esi
engine_at_1664c:
    mov edi, dword ptr [esp + 0x28]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 0xc]
    cmp eax, edi
    jg engine_at_1665e
    mov eax, edi
engine_at_1665e:
    mov dword ptr [esp + 0xc], eax
    dec ecx
engine_at_16663:
    test ecx, ecx
    jge engine_at_16633
    mov esi, dword ptr [esp + 4]
    mov edi, dword ptr [esp + 0xc]
    sar esi, 0x10
    sar edi, 0x10
    mov dword ptr [esp + 4], esi
    mov dword ptr [esp + 0xc], edi
    test esi, esi
    jge engine_at_16687
    xor eax, eax
    mov dword ptr [esp + 4], eax
engine_at_16687:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [_ydim]
    cmp eax, edx
    jl engine_at_1669c
    lea eax, [edx - 1]
    mov dword ptr [esp + 0xc], eax
engine_at_1669c:
    mov eax, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0xc]
    jmp engine_at_166bc
engine_at_166a6:
    {noimm8s} mov edx, OFFSET FLAT:_smost
    shl eax, 5
    add edx, eax
    mov eax, dword ptr [esp + 0x28]
    inc eax
    mov dword ptr [eax*4 + _tilefileoffs + 16380], edx
engine_at_166bc:
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [esp + 0x28]
    cmp eax, ebp
    jle engine_at_166a6
    lea ecx, [ebx - 1]
    {disp32} jmp engine_at_16807
engine_at_166d0:
    mov eax, ecx
    shl eax, 2
    mov edx, dword ptr [eax + _xb1]
    mov dword ptr [esp + 0x48], edx
    mov edx, dword ptr [eax + _ry1]
    mov dword ptr [esp + 8], edx
    mov ebp, edx
    mov edx, dword ptr [esp + 0x48]
    shl edx, 2
    mov esi, dword ptr [edx + _ry1]
    mov ebx, esi
    sar ebx, 0x10
    sar ebp, 0x10
    mov dword ptr [esp + 0x10], ebx
    cmp ebp, ebx
    {disp32} je engine_at_16806
    mov edi, dword ptr [esp + 8]
    mov eax, dword ptr [eax + _rx1]
    mov ebx, esi
    mov dword ptr [esp + 0x50], eax
    sub ebx, edi
    mov eax, dword ptr [edx + _rx1]
    mov edx, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x4c], eax
    sub eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x10
    shl eax, 0x10
    idiv ebx
    mov ebx, dword ptr [esp + 0x10]
    mov edi, eax
    cmp ebp, ebx
    jge engine_at_167a7
    mov edx, ebp
    shl edx, 0x10
    mov ebx, dword ptr [esp + 8]
    {noimm8s} add edx, 0xffff
    sub edx, ebx
    mov ebx, eax
    mov eax, edx
    mov esi, dword ptr [esp + 0x50]
    imul ebx
    shrd eax, edx, 0x10
    add esi, eax
    mov dword ptr [esp + 0x28], ebp
    mov dword ptr [esp + 0x50], esi
    jmp engine_at_1679b
engine_at_16771:
    mov ebx, dword ptr [esp + 0x50]
    mov ebp, dword ptr [esp + 0x50]
    mov edx, dword ptr [eax*4 + _dotp]
    inc eax
    sar ebx, 0x10
    lea esi, [edx + 2]
    mov dword ptr [esp + 0x28], eax
    add ebp, edi
    mov dword ptr [eax*4 + _tilefileoffs + 16380], esi
    mov dword ptr [esp + 0x50], ebp
    mov word ptr [edx], bx
engine_at_1679b:
    mov eax, dword ptr [esp + 0x28]
    cmp eax, dword ptr [esp + 0x10]
    jl engine_at_16771
    jmp engine_at_16806
engine_at_167a7:
    mov edx, ebx
    shl edx, 0x10
    {noimm8s} add edx, 0xffff
    sub edx, esi
    mov ebx, eax
    mov eax, edx
    mov esi, dword ptr [esp + 0x4c]
    imul ebx
    shrd eax, edx, 0x10
    add esi, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x4c], esi
    mov dword ptr [esp + 0x28], eax
    jmp engine_at_167fe
engine_at_167d2:
    mov edx, dword ptr [eax*4 + _dotp]
    mov ebx, dword ptr [esp + 0x4c]
    lea esi, [edx + 2]
    sar ebx, 0x10
    mov dword ptr [eax*4 + _dotp], esi
    mov word ptr [edx], bx
    mov edx, dword ptr [esp + 0x4c]
    lea ebx, [eax + 1]
    add edx, edi
    mov dword ptr [esp + 0x28], ebx
    mov dword ptr [esp + 0x4c], edx
engine_at_167fe:
    mov eax, dword ptr [esp + 0x28]
    cmp ebp, eax
    jg engine_at_167d2
engine_at_16806:
    dec ecx
engine_at_16807:
    test ecx, ecx
    {disp32} jge engine_at_166d0
    mov eax, dword ptr [esp + 4]
    {noimm8s} mov edx, OFFSET FLAT:_smost
    shl eax, 5
    mov ebx, dword ptr [_xyaspect]
    add edx, eax
    mov eax, dword ptr [_globalx1]
    mov dword ptr [esp + 0x34], edx
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [_xyaspect]
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [_globaly2]
    imul ebx
    shrd eax, edx, 0x10
    mov ebx, dword ptr [_ydim]
    mov edx, dword ptr [esp + 4]
    sar ebx, 1
    inc edx
    sub edx, ebx
    mov ebx, dword ptr [_globalx1]
    mov dword ptr [esp + 0x2c], edx
    imul edx, ebx
    mov esi, dword ptr [esp + 0x2c]
    mov dword ptr [_globaly2], eax
    imul eax, esi
    mov ecx, dword ptr [_globalposx]
    add ecx, edx
    mov edi, dword ptr [_globalposy]
    mov dword ptr [_globalposx], ecx
    add edi, eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [_globalposy], edi
    mov dword ptr [esp + 0x28], eax
    {disp32} jmp engine_at_16de1
engine_at_16899:
    mov ebx, dword ptr [esp + 0x34]
    mov edi, dword ptr [eax*4 + _dotp]
    sub edi, ebx
    sar edi, 1
    test edi, edi
    {disp32} je engine_at_16da7
    cmp edi, 2
    jle engine_at_168fd
    lea ecx, [edi - 1]
    jmp engine_at_168f9
engine_at_168ba:
    lea eax, [ecx - 1]
    mov dword ptr [esp + 0x48], eax
    jmp engine_at_168f0
engine_at_168c3:
    mov ebp, dword ptr [esp + 0x34]
    lea eax, [ecx + ecx]
    mov edx, dword ptr [esp + 0x34]
    add eax, ebp
    lea ebp, [esi + esi]
    add ebp, edx
    mov dx, word ptr [eax]
    {disp8} cmp dx, word ptr [ebp]
    jge engine_at_168ec
    movsx ebx, dx
    {disp8} mov dx, word ptr [ebp]
    mov word ptr [eax], dx
    {disp8} mov word ptr [ebp], bx
engine_at_168ec:
    dec dword ptr [esp + 0x48]
engine_at_168f0:
    mov esi, dword ptr [esp + 0x48]
    test esi, esi
    jge engine_at_168c3
    dec ecx
engine_at_168f9:
    test ecx, ecx
    jg engine_at_168ba
engine_at_168fd:
    sub edi, 2
    mov dword ptr [esp + 0x48], edi
    {disp32} jmp engine_at_16d9b
engine_at_16909:
    mov esi, dword ptr [esp + 0x34]
    lea eax, [ecx + ecx]
    add eax, esi
    movsx edx, word ptr [eax]
    movsx eax, word ptr [eax + 2]
    mov dword ptr [esp + 0x50], edx
    mov dword ptr [esp + 0x4c], eax
    cmp edx, eax
    jle engine_at_1692d
    mov dword ptr [esp + 0x50], eax
    mov dword ptr [esp + 0x4c], edx
engine_at_1692d:
    mov ebp, dword ptr [esp + 0x4c]
    dec ebp
    mov edx, dword ptr [esp + 0x50]
    mov dword ptr [esp + 0x4c], ebp
    cmp ebp, edx
    {disp32} jl engine_at_16d96
    mov eax, dword ptr [_xdim]
    inc edx
    sar eax, 1
    sub edx, eax
    mov ebx, dword ptr [_asm1]
    mov eax, edx
    imul eax, ebx
    mov dword ptr [esp + 0x30], edx
    mov ecx, dword ptr [_asm2]
    mov ebp, dword ptr [esp + 0x30]
    imul ebp, ecx
    mov edi, dword ptr [esp + 0x50]
    mov esi, dword ptr [_globalposy]
    mov edx, dword ptr [_globalposx]
    mov ebx, dword ptr [esp + 0x4c]
    add edx, eax
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [esp], edx
    sub ebp, esi
    xor edx, edx
    sub ebx, edi
    mov dl, byte ptr [_globalpolytype]
    shl eax, 2
    cmp edx, 1
    {disp32} jge engine_at_16b0c
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_16ad0
    mov eax, dword ptr [_asm1]
    mov dword ptr [esp + 0x30], eax
    shl eax, 2
    mov dword ptr [_asm1], eax
    mov eax, ecx
    shl eax, 2
    mov edx, dword ptr [esp + 0x4c]
    mov dword ptr [_asm2], eax
    mov eax, dword ptr [esp + 0x50]
    inc edx
    add eax, 4
    mov dword ptr [esp + 0x2c], ecx
    cmp edx, eax
    jge engine_at_169db
    mov eax, edx
engine_at_169db:
    mov edx, dword ptr [esp + 0x28]
    mov esi, dword ptr [_chainplace]
    mov edx, dword ptr [edx*4 + _ylookup]
    mov edi, dword ptr [esp + 0x50]
    add edx, esi
    mov dword ptr [esp + 0x24], eax
    mov dword ptr [esp + 0x44], edx
    cmp eax, edi
    jle engine_at_16a63
    mov eax, dword ptr [_viewoffset]
    lea ecx, [edi + eax]
    {noimm8s} mov eax, 1
    and ecx, 3
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    mov edx, dword ptr [_viewoffset]
    lea eax, [edi + edx]
    mov ebx, dword ptr [esp + 0x50]
    mov edi, dword ptr [esp + 0x44]
    sar eax, 2
    mov esi, dword ptr [esp]
    add edi, eax
    mov eax, dword ptr [esp + 0x4c]
    mov ecx, dword ptr [_globalshade]
    sub eax, ebx
    mov edx, ebp
    sar eax, 2
    xor ebx, ebx
engine_at_16a42:
    inc eax
    call hlineasm64_
    mov eax, dword ptr [esp + 0x30]
    mov ecx, dword ptr [esp]
    mov edi, dword ptr [esp + 0x50]
    mov esi, dword ptr [esp + 0x2c]
    inc edi
    add ecx, eax
    add ebp, esi
    mov dword ptr [esp], ecx
    mov dword ptr [esp + 0x50], edi
engine_at_16a63:
    mov eax, dword ptr [esp + 0x50]
    cmp eax, dword ptr [esp + 0x24]
    jge engine_at_16ab9
    mov esi, dword ptr [_viewoffset]
    {noimm8s} mov edx, 0x3c5
    lea ecx, [eax + esi]
    mov edi, dword ptr [esp + 0x50]
    {noimm8s} mov eax, 1
    and ecx, 3
    mov ebx, dword ptr [esp + 0x50]
    shl eax, cl
    mov esi, dword ptr [esp]
    out dx, al
    mov eax, dword ptr [_viewoffset]
    mov edx, dword ptr [esp + 0x44]
    add edi, eax
    mov ecx, dword ptr [_globalshade]
    sar edi, 2
    mov eax, dword ptr [esp + 0x4c]
    add edi, edx
    sub eax, ebx
    {noimm8s} mov ebx, 0xffffffff
    sar eax, 2
    mov edx, ebp
    jmp engine_at_16a42
engine_at_16ab9:
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [esp + 0x2c]
engine_at_16ac6:
    mov dword ptr [_asm2], eax
    {disp32} jmp engine_at_16d96
engine_at_16ad0:
    mov edx, dword ptr [esp + 0x50]
    mov eax, dword ptr [eax + _ylookup]
    mov ecx, dword ptr [_frameplace]
    add eax, edx
    mov edx, dword ptr [_viewoffset]
    add eax, ecx
    mov esi, dword ptr [esp]
    add edx, eax
    mov ecx, dword ptr [_globalshade]
    mov dword ptr [esp + 0x44], edx
    lea eax, [ebx + 1]
    mov edi, edx
    mov edx, ebp
    xor ebx, ebx
    call hlineasm64_
    {disp32} jmp engine_at_16d96
engine_at_16b0c:
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_16d4c
    mov edx, dword ptr [_asm1]
    mov edi, dword ptr [_chainplace]
    mov eax, dword ptr [eax + _ylookup]
    mov dword ptr [esp + 0x38], edx
    add eax, edi
    shl edx, 2
    mov dword ptr [esp + 0x44], eax
    mov eax, dword ptr [esp + 0x50]
    mov dword ptr [_asm1], edx
    mov edx, dword ptr [_asm2]
    add eax, 3
    mov dword ptr [esp + 0x3c], edx
    mov dword ptr [esp + 0x40], eax
    shl edx, 2
    mov eax, dword ptr [esp + 0x4c]
    mov dword ptr [_asm2], edx
    cmp eax, dword ptr [esp + 0x40]
    jge engine_at_16b6a
    mov dword ptr [esp + 0x40], eax
engine_at_16b6a:
    mov edx, dword ptr [esp + 0x50]
    mov ebx, dword ptr [esp + 0x38]
    mov ecx, dword ptr [esp + 0x50]
    mov esi, dword ptr [esp + 0x44]
    inc edx
    xor eax, eax
    mov dword ptr [esp + 0x20], edx
    mov edx, dword ptr [esp + 0x3c]
    mov al, byte ptr [_globalpolytype]
    add edx, ebp
    mov edi, ecx
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [esp]
    sar edi, 2
    add edx, ebx
    mov ebx, ecx
    mov dword ptr [esp + 0x1c], edx
    and ebx, 3
    mov edx, dword ptr [esp + 0x4c]
    mov dword ptr [esp + 0x18], ebx
    sub edx, ecx
    mov cl, byte ptr [esp + 0x18]
    {noimm8s} mov ebx, 1
    sar edx, 2
    shl ebx, cl
    mov ecx, edx
    add edi, esi
    shl ecx, 0x10
    cmp eax, 1
    {disp32} jne engine_at_16c7a
    mov eax, dword ptr [esp + 0x50]
    mov esi, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x54], eax
    cmp eax, esi
    jg engine_at_16c0b
    {noimm8s} mov eax, 0x3c5
    mov edx, ebx
    call outp_
    mov esi, ebp
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [_globalbufplc]
    xor edx, edx
    call mhline_
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x14]
    mov dword ptr [esp + 0x54], eax
engine_at_16c0b:
    mov eax, dword ptr [esp + 0x54]
    cmp eax, dword ptr [esp + 0x40]
    {disp32} jg engine_at_16d3a
    {noimm8s} mov edx, 1
    mov edi, dword ptr [esp + 0x54]
    mov ebx, dword ptr [esp + 0x44]
    mov ecx, eax
    mov esi, dword ptr [esp + 0x54]
    and ecx, 3
    {noimm8s} mov eax, 0x3c5
    shl edx, cl
    sar edi, 2
    call outp_
    add edi, ebx
    mov ecx, dword ptr [esp + 0x4c]
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [_globalbufplc]
    sub ecx, esi
    xor edx, edx
    sar ecx, 2
    mov esi, ebp
    shl ecx, 0x10
    call mhlineskipmodify_
    mov eax, dword ptr [esp + 0x38]
    mov edx, dword ptr [esp + 0x54]
    mov edi, dword ptr [esp]
    inc edx
    add edi, eax
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [esp], edi
    mov dword ptr [esp + 0x54], edx
    add ebp, eax
    jmp engine_at_16c0b
engine_at_16c7a:
    {noimm8s} mov eax, 4
    {noimm8s} mov edx, 0x3ce
    out dx, al
    mov eax, dword ptr [esp + 0x50]
    mov edx, dword ptr [esp + 0x40]
    mov dword ptr [esp + 0x54], eax
    cmp eax, edx
    jg engine_at_16ccb
    {noimm8s} mov edx, 0x3c5
    mov eax, ebx
    out dx, al
    mov esi, ebp
    mov eax, dword ptr [esp + 0x18]
    {noimm8s} mov edx, 0x3cf
    mov ebx, dword ptr [esp]
    out dx, al
    mov eax, dword ptr [_globalbufplc]
    xor edx, edx
    call thline_
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x20]
    mov ebp, dword ptr [esp + 0x14]
engine_at_16cc7:
    mov dword ptr [esp + 0x54], eax
engine_at_16ccb:
    mov eax, dword ptr [esp + 0x54]
    cmp eax, dword ptr [esp + 0x40]
    jg engine_at_16d3a
    {noimm8s} mov edx, 0x3c5
    mov ebx, eax
    mov edi, dword ptr [esp + 0x54]
    and ebx, 3
    {noimm8s} mov eax, 1
    mov cl, bl
    mov esi, ebp
    shl eax, cl
    sar edi, 2
    out dx, al
    {noimm8s} mov edx, 0x3cf
    mov eax, ebx
    mov ecx, dword ptr [esp + 0x54]
    out dx, al
    mov ebx, dword ptr [esp + 0x44]
    mov eax, dword ptr [esp + 0x4c]
    xor edx, edx
    sub eax, ecx
    add edi, ebx
    mov ecx, eax
    mov ebx, dword ptr [esp]
    sar ecx, 2
    mov eax, dword ptr [_globalbufplc]
    shl ecx, 0x10
    call thlineskipmodify_
    mov eax, dword ptr [esp + 0x38]
    mov esi, dword ptr [esp]
    mov edi, dword ptr [esp + 0x3c]
    add esi, eax
    mov eax, dword ptr [esp + 0x54]
    add ebp, edi
    inc eax
    mov dword ptr [esp], esi
    jmp engine_at_16cc7
engine_at_16d3a:
    mov eax, dword ptr [esp + 0x38]
    mov dword ptr [_asm1], eax
    mov eax, dword ptr [esp + 0x3c]
    {disp32} jmp engine_at_16ac6
engine_at_16d4c:
    mov eax, dword ptr [eax + _ylookup]
    mov ecx, dword ptr [_frameplace]
    add eax, edi
    add ecx, eax
    mov dword ptr [esp + 0x44], ecx
    mov ecx, ebx
    shl ecx, 0x10
    cmp edx, 1
    jne engine_at_16d81
    mov edi, dword ptr [esp + 0x44]
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [_globalbufplc]
    mov esi, ebp
    xor edx, edx
    call mhline_
    jmp engine_at_16d96
engine_at_16d81:
    mov edi, dword ptr [esp + 0x44]
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [_globalbufplc]
    mov esi, ebp
    xor edx, edx
    call thline_
engine_at_16d96:
    sub dword ptr [esp + 0x48], 2
engine_at_16d9b:
    mov ecx, dword ptr [esp + 0x48]
    test ecx, ecx
    {disp32} jge engine_at_16909
engine_at_16da7:
    mov ecx, dword ptr [esp + 0x34]
    mov esi, dword ptr [esp + 0x28]
    mov eax, dword ptr [_globalx1]
    mov edx, dword ptr [_globalposx]
    mov ebx, dword ptr [_globalposy]
    add ecx, 0x20
    inc esi
    add edx, eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [_globalposx], edx
    mov dword ptr [esp + 0x34], ecx
    add ebx, eax
    mov dword ptr [esp + 0x28], esi
    mov dword ptr [_globalposy], ebx
engine_at_16de1:
    mov eax, dword ptr [esp + 0x28]
    cmp eax, dword ptr [esp + 0xc]
    {disp32} jle engine_at_16899
    call faketimerhandler_
    add esp, 0x58
    {disp32} jmp engine_at_6309
setxmode_:
    push ebx
    {noimm8s} mov eax, 0x11
    {noimm8s} mov edx, 0x3d4
    out dx, al
    {noimm8s} mov edx, 0x3d5
    in al, dx
    and eax, 0x7f
    out dx, al
    {noimm8s} mov eax, 0x14
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0xe317
    out dx, ax
    {noimm8s} mov eax, 0x604
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    mov eax, dword ptr [_xdim]
    {noimm8s} cmp eax, 0x140
    jb engine_at_16e60
    jbe engine_at_16eb0
    {noimm8s} cmp eax, 0x168
    {disp32} jb engine_at_16f90
    {disp32} jbe engine_at_16ef5
    {noimm8s} cmp eax, 0x190
    {disp32} je engine_at_16f3f
    {disp32} jmp engine_at_16f90
engine_at_16e60:
    {noimm8s} cmp eax, 0x100
    {disp32} jne engine_at_16f90
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    {noimm8s} mov edx, 0x3c2
    {noimm8s} and eax, 0xf3
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x5f00
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x8203
    out dx, ax
    {noimm8s} mov eax, 0x4e04
    out dx, ax
    {noimm8s} mov eax, 0x9605
engine_at_16ea9:
    out dx, ax
    {disp32} jmp engine_at_16f97
engine_at_16eb0:
    {noimm8s} mov eax, 0x100
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    {noimm8s} mov edx, 0x3c2
    {noimm8s} and eax, 0xf3
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x5f00
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x8203
    out dx, ax
    {noimm8s} mov eax, 0x5404
    out dx, ax
    {noimm8s} mov eax, 0x8005
    jmp engine_at_16ea9
engine_at_16ef5:
    {noimm8s} mov eax, 0x100
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    {noimm8s} and eax, 0xf3
    {noimm8s} mov edx, 0x3c2
    or al, 4
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x6b00
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x8e03
    out dx, ax
    {noimm8s} mov eax, 0x5e04
    out dx, ax
    {noimm8s} mov eax, 0x8a05
    {disp32} jmp engine_at_16ea9
engine_at_16f3f:
    {noimm8s} mov eax, 0x100
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    {noimm8s} and eax, 0xf3
    {noimm8s} mov edx, 0x3c2
    or al, 4
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x7400
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x9203
    out dx, ax
    {noimm8s} mov eax, 0x6504
    out dx, ax
    {noimm8s} mov eax, 0x6c04
    out dx, ax
    {noimm8s} mov eax, 0x8105
    {disp32} jmp engine_at_16ea9
engine_at_16f90:
    {noimm8s} mov eax, 0xffffffff
    pop ebx
    ret
engine_at_16f97:
    mov eax, dword ptr [_xdim]
    sar eax, 2
    shl eax, 8
    {noimm8s} mov edx, 0x3d4
    {noimm8s} sub eax, 0xff
    out dx, ax
    mov eax, dword ptr [_xdim]
    sar eax, 2
    shl eax, 8
    add eax, 2
    out dx, ax
    mov eax, dword ptr [_xdim]
    sar eax, 3
    shl eax, 8
    add eax, 0x13
    out dx, ax
    mov eax, dword ptr [_ydim]
    {noimm8s} cmp eax, 0x15e
    jb engine_at_1702f
    {disp32} jbe engine_at_170e3
    {noimm8s} cmp eax, 0x1e0
    jb engine_at_1700e
    {disp32} jbe engine_at_1721e
    {noimm8s} cmp eax, 0x200
    {disp32} jb engine_at_17353
    {disp32} jbe engine_at_17287
    {noimm8s} cmp eax, 0x21c
    {disp32} je engine_at_172ed
    {disp32} jmp engine_at_17353
engine_at_1700e:
    {noimm8s} cmp eax, 0x168
    {disp32} jb engine_at_17353
    {disp32} jbe engine_at_1714c
    {noimm8s} cmp eax, 0x190
    {disp32} je engine_at_171b5
    {disp32} jmp engine_at_17353
engine_at_1702f:
    {noimm8s} cmp eax, 0x100
    jb engine_at_17059
    {disp32} jbe engine_at_17287
    {noimm8s} cmp eax, 0x10e
    {disp32} jb engine_at_17353
    {disp32} jbe engine_at_172ed
    {noimm8s} cmp eax, 0x12c
    je engine_at_1707a
    {disp32} jmp engine_at_17353
engine_at_17059:
    {noimm8s} cmp eax, 0xc8
    {disp32} jb engine_at_17353
    {disp32} jbe engine_at_171b5
    {noimm8s} cmp eax, 0xf0
    {disp32} je engine_at_1721e
    {disp32} jmp engine_at_17353
engine_at_1707a:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0x80
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x4606
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x1f07
    out dx, ax
    {noimm8s} mov eax, 0x4009
    out dx, ax
    {noimm8s} mov eax, 0x3110
    out dx, ax
    {noimm8s} mov eax, 0x8011
    out dx, ax
    {noimm8s} mov eax, 0x2b12
    out dx, ax
    {noimm8s} mov eax, 0x2f15
    out dx, ax
    {noimm8s} mov eax, 0x4416
    {disp32} jmp engine_at_17351
engine_at_170e3:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0x80
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x7c06
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x1f07
    out dx, ax
    {noimm8s} mov eax, 0x4009
    out dx, ax
    {noimm8s} mov eax, 0x6210
    out dx, ax
    {noimm8s} mov eax, 0x8011
    out dx, ax
    {noimm8s} mov eax, 0x5d12
    out dx, ax
    {noimm8s} mov eax, 0x5d15
    out dx, ax
    {noimm8s} mov eax, 0x7a16
    {disp32} jmp engine_at_17351
engine_at_1714c:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0x40
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0xbf06
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x1f07
    out dx, ax
    {noimm8s} mov eax, 0x4009
    out dx, ax
    {noimm8s} mov eax, 0x8810
    out dx, ax
    {noimm8s} mov eax, 0x8511
    out dx, ax
    {noimm8s} mov eax, 0x6712
    out dx, ax
    {noimm8s} mov eax, 0x6d15
    out dx, ax
    {noimm8s} mov eax, 0xba16
    {disp32} jmp engine_at_17351
engine_at_171b5:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0x40
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0xbf06
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x1f07
    out dx, ax
    {noimm8s} mov eax, 0x4009
    out dx, ax
    {noimm8s} mov eax, 0x9c10
    out dx, ax
    {noimm8s} mov eax, 0x8e11
    out dx, ax
    {noimm8s} mov eax, 0x8f12
    out dx, ax
    {noimm8s} mov eax, 0x9615
    out dx, ax
    {noimm8s} mov eax, 0xb916
    {disp32} jmp engine_at_17351
engine_at_1721e:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0xc0
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0xd06
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0x3e07
    out dx, ax
    {noimm8s} mov eax, 0x4009
    out dx, ax
    {noimm8s} mov eax, 0xea10
    out dx, ax
    {noimm8s} mov eax, 0xac11
    out dx, ax
    {noimm8s} mov eax, 0xdf12
    out dx, ax
    {noimm8s} mov eax, 0xe715
    out dx, ax
    {noimm8s} mov eax, 0x616
    {disp32} jmp engine_at_17351
engine_at_17287:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0xc0
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x2306
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0xb207
    out dx, ax
    {noimm8s} mov eax, 0x6009
    out dx, ax
    {noimm8s} mov eax, 0xa10
    out dx, ax
    {noimm8s} mov eax, 0xac11
    out dx, ax
    {noimm8s} mov eax, 0xff12
    out dx, ax
    {noimm8s} mov eax, 0x715
    out dx, ax
    {noimm8s} mov eax, 0x1a16
    jmp engine_at_17351
engine_at_172ed:
    {noimm8s} mov eax, 0x100
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov edx, 0x3cc
    in al, dx
    and eax, 0x3f
    {noimm8s} mov edx, 0x3c2
    or al, 0xc0
    out dx, al
    {noimm8s} mov eax, 0x300
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    {noimm8s} mov eax, 0x3006
    {noimm8s} mov edx, 0x3d4
    out dx, ax
    {noimm8s} mov eax, 0xf007
    out dx, ax
    {noimm8s} mov eax, 0x6009
    out dx, ax
    {noimm8s} mov eax, 0x2010
    out dx, ax
    {noimm8s} mov eax, 0xa911
    out dx, ax
    {noimm8s} mov eax, 0x1b12
    out dx, ax
    {noimm8s} mov eax, 0x1f15
    out dx, ax
    {noimm8s} mov eax, 0x2f16
engine_at_17351:
    out dx, ax
engine_at_17353:
    mov eax, dword ptr [_ydim]
    {noimm8s} cmp eax, 0x15e
    jb engine_at_17398
    {disp32} jbe engine_at_173c8
    {noimm8s} cmp eax, 0x1e0
    jb engine_at_17388
    {disp32} jbe engine_at_173c8
    {noimm8s} cmp eax, 0x200
    {disp32} jb engine_at_173ca
    jbe engine_at_173c8
    {noimm8s} cmp eax, 0x21c
engine_at_17384:
    je engine_at_173c8
    jmp engine_at_173ca
engine_at_17388:
    {noimm8s} cmp eax, 0x168
    jb engine_at_173ca
    jbe engine_at_173c8
    {noimm8s} cmp eax, 0x190
    jmp engine_at_17384
engine_at_17398:
    {noimm8s} cmp eax, 0x100
    jb engine_at_173b1
    jbe engine_at_173c1
    {noimm8s} cmp eax, 0x10e
    jb engine_at_173ca
    jbe engine_at_173c1
    {noimm8s} cmp eax, 0x12c
    jmp engine_at_17384
engine_at_173b1:
    {noimm8s} cmp eax, 0xc8
    jb engine_at_173ca
    jbe engine_at_173c1
    {noimm8s} cmp eax, 0xf0
    jne engine_at_173ca
engine_at_173c1:
    {noimm8s} mov ebx, 1
    jmp engine_at_173ca
engine_at_173c8:
    xor ebx, ebx
engine_at_173ca:
    {noimm8s} mov eax, 9
    {noimm8s} mov edx, 0x3d4
    out dx, al
    {noimm8s} mov edx, 0x3d5
    in al, dx
    mov edx, eax
    mov eax, ebx
    {noimm8s} and edx, 0xe0
    and eax, 0x1f
    or eax, edx
    {noimm8s} mov edx, 0x3d5
    out dx, al
    xor eax, eax
    pop ebx
    ret
clearview_:
    push ebx
    push ecx
    push edx
    push edi
    mov ecx, eax
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    {disp32} jne engine_at_17486
    shl eax, 8
    add ecx, eax
    mov eax, ecx
    shl eax, 0x10
    mov ebx, dword ptr [_stereofps]
    add ecx, eax
    test ebx, ebx
    je engine_at_1742f
    mov edi, dword ptr [_screen]
    mov eax, ecx
    {noimm8s} mov ecx, 0x7d00
    jmp engine_at_1747f
engine_at_1742f:
    cmp dword ptr [_chainnumpages], 2
    jl engine_at_17462
    {noimm8s} mov eax, 0xf02
    {noimm8s} mov edx, 0x3c4
    out dx, ax
    mov edi, dword ptr [_xdim]
    imul edi, dword ptr [_ydim]
    mov edx, dword ptr [_chainplace]
    sar edi, 4
    mov eax, ecx
    mov ecx, edi
    mov edi, edx
    jmp engine_at_1747f
engine_at_17462:
    mov eax, dword ptr [_xdim]
    mov edi, dword ptr [_ydim]
    imul edi, eax
    mov edx, dword ptr [_frameplace]
    sar edi, 2
    mov eax, ecx
    mov ecx, edi
    mov edi, edx
engine_at_1747f:
    rep stosd dword ptr es:[edi], eax
    call faketimerhandler_
engine_at_17486:
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
clearallviews_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov esi, eax
    {noimm8s} cmp dword ptr [_qsetmode], 0xc8
    {disp32} jne engine_at_630a
    shl eax, 8
    add esi, eax
    mov eax, esi
    shl eax, 0x10
    mov ebx, dword ptr [_stereofps]
    add esi, eax
    test ebx, ebx
    je engine_at_174fc
    cmp dword ptr [_ooption0], 5
    jne engine_at_174e8
    {noimm8s} mov edx, 0x3d4
    xor ebx, ebx
    jmp engine_at_174e3
engine_at_174ca:
    mov eax, ebx
    shl eax, 8
    {noimm8s} mov ecx, 0x4000
    add eax, 0x35
    {noimm8s} mov edi, 0xa0000
    out dx, ax
    xor eax, eax
    inc ebx
    rep stosd dword ptr es:[edi], eax
engine_at_174e3:
    cmp ebx, 4
    jl engine_at_174ca
engine_at_174e8:
    {noimm8s} mov ecx, 0x7d00
    mov edi, dword ptr [_screen]
    mov eax, esi
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_175d8
engine_at_174fc:
    cmp byte ptr [_vidoption], 0
    jne engine_at_1751f
    {noimm8s} mov eax, 0xf02
    {noimm8s} mov edx, 0x3c4
    {noimm8s} mov ecx, 0x4000
    {noimm8s} mov edi, 0xa0000
    out dx, ax
    xor eax, eax
    rep stosd dword ptr es:[edi], eax
engine_at_1751f:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 1
    jne engine_at_17546
    mov eax, dword ptr [_xdim]
    mov ecx, dword ptr [_ydim]
    imul ecx, eax
    mov edi, dword ptr [_frameplace]
    sar ecx, 2
    xor eax, eax
    rep stosd dword ptr es:[edi], eax
engine_at_17546:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 2
    jne engine_at_17572
    {noimm8s} mov edx, 0x3cd
    xor ebx, ebx
    jmp engine_at_1756d
engine_at_1755b:
    {noimm8s} mov ecx, 0x3e80
    mov eax, ebx
    {noimm8s} mov edi, 0xa0000
    out dx, al
    xor eax, ebx
    rep stosd dword ptr es:[edi], eax
    inc ebx
engine_at_1756d:
    cmp ebx, 4
    jl engine_at_1755b
engine_at_17572:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 3
    jne engine_at_175a5
    {noimm8s} mov edx, 0x3ce
    xor ebx, ebx
    jmp engine_at_175a0
engine_at_17587:
    mov eax, ebx
    shl eax, 0xc
    {noimm8s} mov ecx, 0x3e80
    add eax, 9
    {noimm8s} mov edi, 0xa0000
    out dx, ax
    xor eax, eax
    inc ebx
    rep stosd dword ptr es:[edi], eax
engine_at_175a0:
    cmp ebx, 4
    jl engine_at_17587
engine_at_175a5:
    xor eax, eax
    mov al, byte ptr [_vidoption]
    cmp eax, 4
    jne engine_at_175d8
    {noimm8s} mov edx, 0x3d4
    xor ebx, ebx
    jmp engine_at_175d3
engine_at_175ba:
    mov eax, ebx
    shl eax, 8
    {noimm8s} mov ecx, 0x3e80
    add eax, 0x35
    {noimm8s} mov edi, 0xa0000
    out dx, ax
    xor eax, eax
    inc ebx
    rep stosd dword ptr es:[edi], eax
engine_at_175d3:
    cmp ebx, 4
    jl engine_at_175ba
engine_at_175d8:
    call faketimerhandler_
    {disp32} jmp engine_at_630a
plotpixel_:
    push ecx
    push esi
    push edi
    mov esi, eax
    mov edi, edx
    mov edx, dword ptr [_chainnumpages]
    shl edi, 2
    cmp edx, 2
    jl engine_at_17627
    mov ecx, eax
    {noimm8s} mov edx, 0x100
    and ecx, 3
    shl edx, cl
    {noimm8s} mov eax, 0x3c4
    add edx, 2
    sar esi, 2
    call outpw_
    mov ecx, dword ptr [edi + _ylookup]
    xor eax, eax
    mov edi, dword ptr [_chainplace]
    add esi, ecx
    mov al, bl
    jmp engine_at_17639
engine_at_17627:
    xor eax, eax
    mov al, bl
    mov ebx, dword ptr [edi + _ylookup]
    mov edi, dword ptr [_frameplace]
    add esi, ebx
engine_at_17639:
    add edi, esi
    mov byte ptr [edi], al
    pop edi
    pop esi
    pop ecx
    ret
getpixel_:
    push ebx
    push ecx
    push esi
    push edi
    mov ebx, eax
    mov edi, edx
    mov edx, dword ptr [_chainnumpages]
    shl edi, 2
    cmp edx, 2
    jl engine_at_1767a
    and eax, 3
    shl eax, 8
    {noimm8s} mov edx, 0x3ce
    add eax, 4
    sar ebx, 2
    out dx, ax
    mov esi, dword ptr [edi + _ylookup]
    mov edi, dword ptr [_chainplace]
    add ebx, esi
    jmp engine_at_17689
engine_at_1767a:
    mov ecx, dword ptr [edi + _ylookup]
    mov edi, dword ptr [_frameplace]
    lea ebx, [eax + ecx]
engine_at_17689:
    add edi, ebx
    mov al, byte ptr [edi]
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
permanentwritespritetile_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push ebx
    mov byte ptr [esp + 0x14], cl
    movsx ebp, bx
    movsx eax, word ptr [ebp*2 + _tilesizx]
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [esp + 0x28]
    mov edx, eax
    mov ebx, dword ptr [esp + 0x10]
    sar edx, 0x1f
    idiv ebx
    mov edi, eax
    mov eax, dword ptr [esp + 0x30]
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 0x2c]
    mov edx, eax
    movsx ebp, word ptr [ebp*2 + _tilesizy]
    sar edx, 0x1f
    idiv ebp
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x34]
    mov edx, eax
    sar edx, 0x1f
    idiv ebp
    mov dword ptr [esp + 0xc], eax
    jmp engine_at_17738
engine_at_176f4:
    mov esi, dword ptr [esp + 8]
    jmp engine_at_17731
engine_at_176fa:
    xor eax, eax
    mov al, byte ptr [esp + 0x38]
    push eax
    mov edx, dword ptr [esp + 0x38]
    push edx
    mov edx, esi
    imul edx, ebp
    mov ebx, dword ptr [esp + 0x38]
    push ebx
    mov ecx, dword ptr [esp + 0x38]
    push ecx
    mov eax, dword ptr [esp + 0x38]
    push eax
    mov eax, dword ptr [esp + 0x24]
    imul eax, edi
    movsx ebx, word ptr [esp + 0x14]
    movsx ecx, byte ptr [esp + 0x28]
    inc esi
    call permanentwritesprite_
engine_at_17731:
    cmp esi, dword ptr [esp + 0xc]
    jle engine_at_176fa
    inc edi
engine_at_17738:
    cmp edi, dword ptr [esp + 4]
    jle engine_at_176f4
    add esp, 0x18
    {disp32} jmp engine_at_cc0e
setviewtotile_:
    push ecx
    push esi
    push edi
    push ebp
    push edx
    push ebx
    movsx edx, ax
    mov ebx, dword ptr [esp + 4]
    mov word ptr [edx*2 + _tilesizx], bx
    mov ebx, dword ptr [esp]
    mov eax, dword ptr [_setviewcnt]
    mov word ptr [edx*2 + _tilesizy], bx
    mov ebx, dword ptr [esp + 4]
    mov dword ptr [eax*4 + _bakxsiz], ebx
    mov ebx, dword ptr [esp]
    mov dword ptr [eax*4 + _bakysiz], ebx
    mov ebx, dword ptr [_chainnumpages]
    mov dword ptr [eax*4 + _bakchainnumpages], ebx
    xor ebx, ebx
    mov dword ptr [_chainnumpages], ebx
    mov bl, byte ptr [_vidoption]
    mov dword ptr [eax*4 + _bakvidoption], ebx
    mov bl, 1
    mov edx, dword ptr [edx*4 + _waloff]
    mov byte ptr [_vidoption], bl
    mov ebx, dword ptr [_frameplace]
    mov dword ptr [_frameplace], edx
    mov edx, dword ptr [_windowx1]
    mov dword ptr [eax*4 + _bakwindowx1], edx
    mov edx, dword ptr [_windowy1]
    mov dword ptr [eax*4 + _bakwindowy1], edx
    mov edx, dword ptr [_windowx2]
    mov ecx, dword ptr [_windowx1]
    mov dword ptr [eax*4 + _bakwindowx2], edx
    mov edx, dword ptr [_windowy2]
    mov dword ptr [eax*4 + _bakframeplace], ebx
    mov dword ptr [eax*4 + _bakwindowy2], edx
    mov eax, dword ptr [_windowx2]
    sub eax, ecx
    lea ecx, [eax + 1]
    mov eax, dword ptr [_windowx1]
    {noimm8s} mov edi, OFFSET FLAT:_bakumost
    add eax, eax
    {noimm8s} mov esi, OFFSET FLAT:_startumost
    add edi, eax
    add esi, eax
    test cl, 1
    je engine_at_17823
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_17823:
    shr ecx, 2
    jae engine_at_1782a
    movsw word ptr es:[edi], word ptr [esi]
engine_at_1782a:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [_windowx2]
    mov esi, dword ptr [_windowx1]
    mov ebp, dword ptr [esp]
    sub eax, esi
    mov ebx, dword ptr [esp]
    lea ecx, [eax + 1]
    dec ebx
    lea eax, [esi + esi]
    {noimm8s} mov edi, OFFSET FLAT:_bakdmost
    {noimm8s} mov esi, OFFSET FLAT:_startdmost
    add edi, eax
    add esi, eax
    xor edx, edx
    test cl, 1
    je engine_at_1785c
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_1785c:
    shr ecx, 2
    jae engine_at_17863
    movsw word ptr es:[edi], word ptr [esi]
engine_at_17863:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov ecx, dword ptr [esp + 4]
    xor eax, eax
    dec ecx
    mov edi, dword ptr [esp + 4]
    call setview_
    xor edx, edx
    xor eax, eax
    jmp engine_at_17885
engine_at_1787b:
    mov dword ptr [eax*4 + _ylookup], edx
    inc eax
    add edx, ebp
engine_at_17885:
    cmp eax, edi
    jle engine_at_1787b
    mov eax, dword ptr [_ylookup + 4]
    call setvlinebpl_
    inc dword ptr [_setviewcnt]
    {disp32} jmp engine_at_10354
setviewback_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov edx, dword ptr [_setviewcnt]
    test edx, edx
    {disp32} jle engine_at_6309
    lea ebx, [edx - 1]
    mov dword ptr [_setviewcnt], ebx
    mov eax, ebx
    mov ecx, dword ptr [ebx*4 + _bakwindowy2]
    mov ebx, dword ptr [ebx*4 + _bakwindowx2]
    mov edx, dword ptr [eax*4 + _bakwindowy1]
    mov eax, dword ptr [eax*4 + _bakwindowx1]
    {noimm8s} mov edi, OFFSET FLAT:_startumost
    call setview_
    mov eax, dword ptr [_windowx2]
    mov ecx, dword ptr [_windowx1]
    mov esi, dword ptr [_windowx1]
    sub eax, ecx
    add esi, esi
    lea ecx, [eax + 1]
    add edi, esi
    {noimm8s} add esi, OFFSET FLAT:_bakumost
    test cl, 1
    je engine_at_17909
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_17909:
    shr ecx, 2
    jae engine_at_17910
    movsw word ptr es:[edi], word ptr [esi]
engine_at_17910:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [_windowx2]
    mov esi, dword ptr [_windowx1]
    {noimm8s} mov edi, OFFSET FLAT:_startdmost
    sub eax, esi
    add esi, esi
    lea ecx, [eax + 1]
    add edi, esi
    {noimm8s} add esi, OFFSET FLAT:_bakdmost
    test cl, 1
    je engine_at_17937
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_17937:
    shr ecx, 2
    jae engine_at_1793e
    movsw word ptr es:[edi], word ptr [esi]
engine_at_1793e:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov eax, dword ptr [_setviewcnt]
    mov edx, dword ptr [eax*4 + _bakchainnumpages]
    mov edi, dword ptr [_setviewcnt]
    mov dword ptr [_chainnumpages], edx
    mov dl, byte ptr [eax*4 + _bakvidoption]
    mov eax, dword ptr [eax*4 + _bakframeplace]
    mov byte ptr [_vidoption], dl
    mov dword ptr [_frameplace], eax
    xor edx, edx
    test edi, edi
    jne engine_at_1799a
    mov eax, dword ptr [_chainnumpages]
    mov esi, dword ptr [_bakxsiz]
    cmp eax, 2
    jl engine_at_17992
    mov ecx, dword ptr [_xdim]
    sar ecx, 2
    jmp engine_at_179c2
engine_at_17992:
    mov ecx, dword ptr [_xdim]
    jmp engine_at_179c2
engine_at_1799a:
    mov eax, edi
    shl eax, 2
    mov ebx, dword ptr [eax + _bakwindowx1 + 60]
    mov ebp, dword ptr [eax + _bakxsiz]
    cmp ebx, ebp
    jle engine_at_179b3
    mov esi, ebx
    jmp engine_at_179b5
engine_at_179b3:
    mov esi, ebp
engine_at_179b5:
    mov ecx, dword ptr [_setviewcnt]
    mov ecx, dword ptr [ecx*4 + _bakxsiz + 60]
engine_at_179c2:
    xor eax, eax
    jmp engine_at_179d0
engine_at_179c6:
    mov dword ptr [eax*4 + _ylookup], edx
    inc eax
    add edx, ecx
engine_at_179d0:
    cmp eax, esi
    jle engine_at_179c6
    mov eax, ecx
    call setvlinebpl_
    {disp32} jmp engine_at_6309
squarerotatetile_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    cwde
    movsx edi, word ptr [eax*2 + _tilesizx]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dword ptr [esp + 0xc], edi
    cmp eax, edi
    {disp32} jne engine_at_6306
    lea eax, [edi + edi]
    mov dword ptr [esp + 8], eax
    lea eax, [edi - 1]
    mov dword ptr [esp + 4], eax
    jmp engine_at_17a87
engine_at_17a17:
    mov ebp, dword ptr [esp + 0xc]
    inc ebp
    imul ebp, ebx
    movsx edi, word ptr [esp]
    mov edi, dword ptr [edi*4 + _waloff]
    add edi, ebp
    mov ah, byte ptr [esp + 4]
    mov ebp, edi
    test ah, 1
    je engine_at_17a4a
    mov esi, dword ptr [esp + 0xc]
    dec edi
    sub ebp, esi
    mov eax, edi
    mov ebx, ebp
    mov cl, byte ptr [eax]
    mov ch, byte ptr [ebx]
    mov byte ptr [ebx], cl
    mov byte ptr [eax], ch
engine_at_17a4a:
    mov eax, dword ptr [esp + 4]
    sar eax, 1
    dec eax
    mov dword ptr [esp + 0x10], eax
    jmp engine_at_17a7c
engine_at_17a57:
    mov ebx, dword ptr [esp + 8]
    mov esi, dword ptr [esp + 0xc]
    sub edi, 2
    sub ebp, ebx
    mov eax, edi
    mov ebx, ebp
    add esi, ebx
    mov cx, word ptr [eax]
    mov dl, byte ptr [ebx]
    mov byte ptr [ebx], cl
    mov dh, byte ptr [esi]
    mov byte ptr [esi], ch
    mov word ptr [eax], dx
    dec dword ptr [esp + 0x10]
engine_at_17a7c:
    cmp dword ptr [esp + 0x10], 0
    jge engine_at_17a57
    dec dword ptr [esp + 4]
engine_at_17a87:
    mov ebx, dword ptr [esp + 4]
    test ebx, ebx
    jge engine_at_17a17
    {disp32} jmp engine_at_6306
preparemirror_:
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push edx
    push ebx
    push ecx
    movsx edx, word ptr [esp + 0x2c]
    shl edx, 5
    mov eax, dword ptr [esp + 0x30]
    movsx edi, word ptr [edx + _wall + 8]
    mov word ptr [_mirbakdasector], ax
    shl edi, 5
    mov eax, dword ptr [edx + _wall]
    mov esi, dword ptr [edi + _wall]
    mov dword ptr [esp + 0x10], eax
    sub esi, eax
    mov eax, dword ptr [edx + _wall + 4]
    mov edi, dword ptr [edi + _wall + 4]
    mov dword ptr [esp + 0x14], eax
    sub edi, eax
    mov eax, esi
    imul eax, esi
    mov ebp, edi
    imul ebp, edi
    mov dword ptr [_mirbakdaz], ebx
    add ebp, eax
    je engine_at_17b42
    mov eax, dword ptr [esp + 0xc]
    sub eax, dword ptr [esp + 0x10]
    imul eax, esi
    mov ebx, dword ptr [esp + 0x14]
    mov edx, dword ptr [esp + 8]
    sub edx, ebx
    imul edx, edi
    add eax, edx
    mov ecx, ebp
    mov ebx, eax
    mov eax, esi
    imul ebx
    idiv ecx
    add eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0xc]
    add eax, eax
    sub eax, edx
    mov edx, dword ptr [esp + 0x34]
    mov ecx, ebp
    mov dword ptr [edx], eax
    mov eax, edi
    imul ebx
    idiv ecx
    add eax, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 8]
    add eax, eax
    mov edx, dword ptr [esp + 0x38]
    sub eax, ecx
    mov dword ptr [edx], eax
engine_at_17b42:
    mov edx, edi
    mov eax, esi
    movsx ebx, word ptr [esp + 0x30]
    call getangle_
    mov edx, dword ptr [esp]
    mov esi, ebx
    add eax, eax
    shl esi, 3
    sub eax, edx
    add esi, ebx
    mov edx, dword ptr [esp + 0x3c]
    shl esi, 2
    and ah, 7
    add esi, ebx
    mov word ptr [edx], ax
    mov eax, dword ptr [esp + 4]
    cmp eax, dword ptr [esi + _sector + 12]
    {disp32} jle engine_at_17ce9
    cmp eax, dword ptr [esi + _sector + 16]
    {disp32} jge engine_at_17ce9
    {noimm8s} mov ecx, 0x140
    mov edi, dword ptr [_windowy1]
    mov eax, dword ptr [_windowy2]
    mov edx, dword ptr [_windowx2]
    mov ebx, dword ptr [_windowx1]
    add edi, eax
    sub edx, ebx
    mov eax, dword ptr [esp + 0x28]
    mov ebx, edx
    sub eax, 0x64
    sar edi, 1
    imul ebx
    idiv ecx
    mov edx, dword ptr [esi + _sector + 12]
    add eax, edi
    mov ecx, dword ptr [esi + _sector + 16]
    mov dword ptr [_mirthoriz], eax
    mov eax, dword ptr [esp + 4]
    add edx, ecx
    add eax, eax
    cmp eax, edx
    jle engine_at_17bdf
    dec dword ptr [_mirthoriz]
    jmp engine_at_17be5
engine_at_17bdf:
    inc dword ptr [_mirthoriz]
engine_at_17be5:
    mov eax, dword ptr [_mirthoriz]
    mov ebp, dword ptr [_windowy1]
    cmp eax, ebp
    jg engine_at_17bf6
    mov eax, ebp
engine_at_17bf6:
    mov edx, dword ptr [_windowy2]
    cmp eax, edx
    jge engine_at_17c13
    mov eax, dword ptr [_mirthoriz]
    mov ebx, dword ptr [_windowy1]
    cmp eax, ebx
    jle engine_at_17c15
    mov ebx, eax
    jmp engine_at_17c15
engine_at_17c13:
    mov ebx, edx
engine_at_17c15:
    mov ecx, dword ptr [_chainnumpages]
    mov dword ptr [_mirthoriz], ebx
    cmp ecx, 2
    {disp32} jl engine_at_17cb2
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, 0x3c4
    call outp_
    mov esi, dword ptr [_mirthoriz]
    mov ebp, dword ptr [_chainplace]
    mov edx, dword ptr [_windowx1]
    mov eax, dword ptr [_windowx2]
    add edx, 4
    mov esi, dword ptr [esi*4 + _ylookup]
    inc eax
    add esi, ebp
    cmp edx, eax
    jge engine_at_17c63
    mov eax, edx
engine_at_17c63:
    lea ebx, [eax - 1]
    jmp engine_at_17ca8
engine_at_17c68:
    mov ecx, ebx
    {noimm8s} mov edx, 1
    and ecx, 3
    {noimm8s} mov eax, 0x3c5
    shl edx, cl
    mov edi, ebx
    call outp_
    mov ecx, dword ptr [_windowx2]
    sar edi, 2
    add ecx, 4
    add edi, esi
    sub ecx, ebx
    {noimm8s} mov eax, 0xffffffff
    sar ecx, 2
    test cl, 1
    je engine_at_17c9e
    stosb byte ptr es:[edi], al
engine_at_17c9e:
    shr ecx, 2
    jae engine_at_17ca5
    stosw word ptr es:[edi], ax
engine_at_17ca5:
    rep stosd dword ptr es:[edi], eax
    dec ebx
engine_at_17ca8:
    cmp ebx, dword ptr [_windowx1]
    jge engine_at_17c68
    jmp engine_at_17ce9
engine_at_17cb2:
    mov edx, dword ptr [_windowx2]
    mov esi, dword ptr [_windowx1]
    sub edx, esi
    lea ecx, [edx + 1]
    mov edi, dword ptr [ebx*4 + _ylookup]
    mov edx, dword ptr [_frameplace]
    add edx, edi
    {noimm8s} mov eax, 0xffffffff
    lea edi, [esi + edx]
    test cl, 1
    je engine_at_17ce0
    stosb byte ptr es:[edi], al
engine_at_17ce0:
    shr ecx, 2
    jae engine_at_17ce7
    stosw word ptr es:[edi], ax
engine_at_17ce7:
    rep stosd dword ptr es:[edi], eax
engine_at_17ce9:
    add esp, 0x18
    {disp32} jmp engine_at_edd5
completemirror_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    cmp dword ptr [_chainnumpages], 2
    {disp32} jl engine_at_17f7a
    {noimm8s} mov edx, 4
    {noimm8s} mov eax, 0x3ce
    call outp_
    {noimm8s} mov edx, 2
    {noimm8s} mov eax, 0x3c4
    call outp_
    mov edx, dword ptr [_windowx1]
    mov dword ptr [esp + 0x10], edx
    mov edx, dword ptr [_windowx2]
    movsx ebx, word ptr [_mirbakdasector]
    mov dword ptr [esp + 0xc], edx
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    shl edx, 2
    add edx, ebx
    mov ebx, dword ptr [_mirbakdaz]
    cmp ebx, dword ptr [edx + _sector + 12]
    {disp32} jle engine_at_17e05
    cmp ebx, dword ptr [edx + _sector + 16]
    {disp32} jge engine_at_17e05
engine_at_17d6a:
    mov edx, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x10]
    cmp edx, edi
    jl engine_at_17dba
    mov edx, edi
    {noimm8s} mov eax, 0x3cf
    and edx, 3
    call outp_
    mov ebx, dword ptr [_mirthoriz]
    mov edx, dword ptr [_chainplace]
    mov ebp, dword ptr [ebx*4 + _ylookup]
    lea ebx, [edx + ebp]
    mov edx, edi
    sar edx, 2
    mov dl, byte ptr [edx + ebx]
    {noimm8s} and edx, 0xff
    {noimm8s} cmp edx, 0xff
    jne engine_at_17dba
    lea eax, [edi + 1]
    mov dword ptr [esp + 0x10], eax
    jmp engine_at_17d6a
engine_at_17dba:
    mov edx, dword ptr [esp + 0xc]
    cmp edx, dword ptr [esp + 0x10]
    jl engine_at_17e05
    {noimm8s} mov eax, 0x3cf
    and edx, 3
    call outp_
    mov ebx, dword ptr [_mirthoriz]
    mov edx, dword ptr [_chainplace]
    mov ecx, dword ptr [ebx*4 + _ylookup]
    lea ebx, [edx + ecx]
    mov edx, dword ptr [esp + 0xc]
    sar edx, 2
    mov dl, byte ptr [edx + ebx]
    {noimm8s} and edx, 0xff
    {noimm8s} cmp edx, 0xff
    jne engine_at_17e05
    dec dword ptr [esp + 0xc]
    jmp engine_at_17dba
engine_at_17e05:
    mov edx, dword ptr [esp + 0xc]
    cmp edx, dword ptr [esp + 0x10]
    {disp32} jl engine_at_6306
    mov edx, dword ptr [_windowy1]
    mov dword ptr [esp + 8], edx
    {disp32} jmp engine_at_17f65
engine_at_17e22:
    mov edx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x10]
    inc edx
    sub edx, eax
    xor ebp, ebp
    cmp edx, 4
    jle engine_at_17e39
    {noimm8s} mov edx, 4
engine_at_17e39:
    lea ebx, [edx - 1]
    jmp engine_at_17e95
engine_at_17e3e:
    mov esi, dword ptr [esp + 0x10]
    add esi, ebx
    sub edx, esi
    add edx, 3
    sar edx, 2
    mov dword ptr [esp], edx
    mov edx, esi
    {noimm8s} mov eax, 0x3cf
    and edx, 3
    mov edi, dword ptr [esp + 8]
    call outp_
    mov edx, dword ptr [_chainplace]
    mov ecx, dword ptr [edi*4 + _ylookup]
    sar esi, 2
    add ecx, edx
    {noimm8s} mov edi, OFFSET FLAT:_tempbuf
    add esi, ecx
    add edi, ebp
    mov ecx, dword ptr [esp]
    test cl, 1
    je engine_at_17e86
    movsb byte ptr es:[edi], byte ptr [esi]
engine_at_17e86:
    shr ecx, 2
    jae engine_at_17e8d
    movsw word ptr es:[edi], word ptr [esi]
engine_at_17e8d:
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov esi, dword ptr [esp]
    dec ebx
    add ebp, esi
engine_at_17e95:
    mov edx, dword ptr [esp + 0xc]
    inc edx
    test ebx, ebx
    jge engine_at_17e3e
    sub edx, dword ptr [esp + 0x10]
    xor ebp, ebp
    mov ebx, edx
    cmp edx, 4
    jle engine_at_17eb0
    {noimm8s} mov ebx, 4
engine_at_17eb0:
    dec ebx
    {disp32} jmp engine_at_17f59
engine_at_17eb6:
    mov ecx, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0xc]
    mov edi, dword ptr [_windowx1]
    inc edx
    add ecx, ebx
    mov eax, dword ptr [_windowx2]
    sub edx, ecx
    add edi, eax
    lea esi, [edx + 3]
    {noimm8s} mov eax, 0x3c5
    sar esi, 2
    sub edi, ecx
    mov edx, esi
    add ebp, esi
    shl edx, 2
    mov dword ptr [esp + 4], ebp
    sub edx, 4
    dec ebp
    sub edi, edx
    {noimm8s} add ebp, OFFSET FLAT:_tempbuf
    mov ecx, edi
    {noimm8s} mov edx, 1
    and ecx, 3
    sar edi, 2
    shl edx, cl
    mov ecx, dword ptr [esp + 8]
    call outp_
    mov edx, dword ptr [_chainplace]
    mov eax, dword ptr [ecx*4 + _ylookup]
    mov ecx, esi
    add edx, eax
    mov esi, ebp
    add edi, edx
    dec ebx
    shr ecx, 1
    jae engine_at_17f2c
    mov al, byte ptr [esi]
    dec esi
    mov byte ptr [edi], al
    inc edi
engine_at_17f2c:
    shr ecx, 1
    jae engine_at_17f41
    mov ax, word ptr [esi - 1]
    sub esi, 2
    ror ax, 8
    mov word ptr [edi], ax
    add edi, 2
engine_at_17f41:
    test ecx, ecx
    je engine_at_17f55
engine_at_17f45:
    mov eax, dword ptr [esi - 3]
    sub esi, 4
    bswap eax
    mov dword ptr [edi], eax
    add edi, 4
    dec ecx
    jne engine_at_17f45
engine_at_17f55:
    mov ebp, dword ptr [esp + 4]
engine_at_17f59:
    test ebx, ebx
    {disp32} jge engine_at_17eb6
    inc dword ptr [esp + 8]
engine_at_17f65:
    mov edx, dword ptr [esp + 8]
    cmp edx, dword ptr [_windowy2]
    {disp32} jle engine_at_17e22
    {disp32} jmp engine_at_6306
engine_at_17f7a:
    mov edx, dword ptr [_windowx2]
    xor ebx, ebx
    mov ecx, dword ptr [_windowx1]
    mov dword ptr [esp + 0x10], ebx
    sub edx, ecx
    movsx ebx, word ptr [_mirbakdasector]
    mov dword ptr [esp + 0xc], edx
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    shl edx, 2
    add edx, ebx
    mov ebx, dword ptr [_mirbakdaz]
    cmp ebx, dword ptr [edx + _sector + 12]
    {disp32} jle engine_at_18026
    cmp ebx, dword ptr [edx + _sector + 16]
    jge engine_at_18026
    mov ebx, dword ptr [_mirthoriz]
    mov edx, dword ptr [_frameplace]
    add edx, dword ptr [ebx*4 + _ylookup]
    add edx, ecx
engine_at_17fd4:
    mov ebx, dword ptr [esp + 0x10]
    mov bl, byte ptr [edx + ebx]
    {noimm8s} and ebx, 0xff
    {noimm8s} cmp ebx, 0xff
    jne engine_at_17ffe
    mov ebx, dword ptr [esp + 0xc]
    mov edi, dword ptr [esp + 0x10]
    cmp ebx, edi
    jl engine_at_17ffe
    lea ebp, [edi + 1]
    mov dword ptr [esp + 0x10], ebp
    jmp engine_at_17fd4
engine_at_17ffe:
    mov eax, dword ptr [esp + 0x10]
engine_at_18002:
    mov ebx, dword ptr [esp + 0xc]
    mov bl, byte ptr [edx + ebx]
    {noimm8s} and ebx, 0xff
    {noimm8s} cmp ebx, 0xff
    jne engine_at_18026
    mov ebx, dword ptr [esp + 0xc]
    cmp ebx, eax
    jl engine_at_18026
    dec ebx
    mov dword ptr [esp + 0xc], ebx
    jmp engine_at_18002
engine_at_18026:
    mov edx, dword ptr [esp + 0xc]
    mov ecx, dword ptr [esp + 0x10]
    cmp edx, ecx
    {disp32} jl engine_at_6306
    mov ebx, dword ptr [_windowy1]
    mov eax, dword ptr [esp + 0xc]
    mov edi, dword ptr [_windowx1]
    mov esi, dword ptr [ebx*4 + _ylookup]
    mov ebx, dword ptr [_windowx2]
    mov edx, dword ptr [_frameplace]
    sub ebx, edi
    add edx, esi
    mov ebp, ebx
    mov esi, dword ptr [_windowy1]
    sub ebp, ecx
    mov ecx, dword ptr [_windowy2]
    add edx, edi
    sub ecx, esi
    sub ebx, eax
    mov dword ptr [esp + 8], ecx
    jmp engine_at_180e7
engine_at_18079:
    mov ecx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x10]
    sub ecx, eax
    {noimm8s} mov edi, OFFSET FLAT:_tempbuf
    add ecx, 4
    lea esi, [eax + edx]
    sar ecx, 2
    rep movsd dword ptr es:[edi], dword ptr [esi]
    mov esi, ebp
    sub esi, ebx
    lea ecx, [esi + 1]
    lea edi, [edx + ebx]
    {noimm8s} add esi, OFFSET FLAT:_tempbuf
    shr ecx, 1
    jae engine_at_180ad
    mov al, byte ptr [esi]
    dec esi
    mov byte ptr [edi], al
    inc edi
engine_at_180ad:
    shr ecx, 1
    jae engine_at_180c2
    mov ax, word ptr [esi - 1]
    sub esi, 2
    ror ax, 8
    mov word ptr [edi], ax
    add edi, 2
engine_at_180c2:
    test ecx, ecx
    je engine_at_180d6
engine_at_180c6:
    mov eax, dword ptr [esi - 3]
    sub esi, 4
    bswap eax
    mov dword ptr [edi], eax
    add edi, 4
    dec ecx
    jne engine_at_180c6
engine_at_180d6:
    mov esi, dword ptr [esp + 8]
    mov ecx, dword ptr [_ylookup + 4]
    dec esi
    add edx, ecx
    mov dword ptr [esp + 8], esi
engine_at_180e7:
    cmp dword ptr [esp + 8], 0
    jge engine_at_18079
    {disp32} jmp engine_at_6306
sectorofwall_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    test ax, ax
    jl engine_at_18107
    cmp ax, word ptr [_numwalls]
    jl engine_at_18111
engine_at_18107:
    {noimm8s} mov edx, 0xffffffff
    {disp32} jmp engine_at_181ba
engine_at_18111:
    cwde
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 12]
    test eax, eax
    jl engine_at_1812f
    shl eax, 5
    movsx edx, word ptr [eax + _wall + 10]
    {disp32} jmp engine_at_181ba
engine_at_1812f:
    movsx ebx, word ptr [_numsectors]
    sar ebx, 1
    mov eax, ebx
engine_at_1813a:
    cmp ebx, 1
    jle engine_at_18167
    mov edx, eax
    shl edx, 3
    mov ecx, eax
    add edx, eax
    sar ebx, 1
    mov dx, word ptr [ecx + edx*4 + _sector]
    {noimm8s} and edx, 0xffff
    movsx ecx, si
    cmp edx, ecx
    jge engine_at_18163
    add eax, ebx
    jmp engine_at_1813a
engine_at_18163:
    sub eax, ebx
    jmp engine_at_1813a
engine_at_18167:
    mov edx, eax
    shl edx, 3
    add edx, eax
    shl edx, 2
    mov ebx, eax
    add edx, eax
    xor ebx, eax
    mov bx, word ptr [edx + _sector]
    movsx edx, si
    cmp ebx, edx
    jle engine_at_18188
    dec eax
    jmp engine_at_18167
engine_at_18188:
    mov edx, eax
    shl edx, 3
    add edx, eax
    shl edx, 2
    mov ebx, eax
    add edx, eax
    xor ebx, eax
    mov bx, word ptr [edx + _sector + 2]
    mov dx, word ptr [edx + _sector]
    {noimm8s} and edx, 0xffff
    add ebx, edx
    movsx edx, si
    cmp ebx, edx
    jg engine_at_181b8
    inc eax
    jmp engine_at_18188
engine_at_181b8:
    mov edx, eax
engine_at_181ba:
    mov eax, edx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
getceilzofslope_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push edx
    push ebx
    cwde
    mov ebp, eax
    shl ebp, 3
    add ebp, eax
    shl ebp, 2
    add ebp, eax
    mov al, byte ptr [ebp + _sector + 26]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_181f1
engine_at_181e6:
    mov eax, dword ptr [ebp + _sector + 12]
    {disp32} jmp engine_at_810c
engine_at_181f1:
    xor esi, esi
    mov si, word ptr [ebp + _sector]
    shl esi, 5
    movsx eax, word ptr [esi + _wall + 8]
    shl eax, 5
    mov edx, dword ptr [esi + _wall]
    mov edi, dword ptr [eax + _wall]
    sub edi, edx
    mov dword ptr [esp + 8], edi
    mov edi, dword ptr [eax + _wall + 4]
    mov eax, dword ptr [esp + 8]
    imul eax, eax
    mov ebx, dword ptr [esi + _wall + 4]
    sub edi, ebx
    mov edx, edi
    imul edx, edi
    add eax, edx
    test eax, eax
    jns engine_at_1823b
    neg eax
engine_at_1823b:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_1824d
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_18261
engine_at_1824d:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_18261:
    sar eax, 0xa
    test eax, eax
    {disp32} je engine_at_181e6
    mov dx, word ptr [ebp + _sector + 8]
    mov ebx, eax
    movsx eax, dx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    imul edi, eax
    mov edx, dword ptr [esp + 8]
    imul edx, eax
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 8], edx
    mov eax, dword ptr [esi + _wall]
    mov edx, dword ptr [esp + 4]
    mov ecx, dword ptr [esi + _wall + 4]
    sub edx, eax
    mov eax, edi
    sub ebx, ecx
    neg eax
    mov edi, edx
    mov esi, eax
    mov eax, dword ptr [esp + 8]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x17
    add eax, dword ptr [ebp + _sector + 12]
    {disp32} jmp engine_at_810c
getflorzofslope_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push edx
    push ebx
    cwde
    mov ebp, eax
    shl ebp, 3
    add ebp, eax
    shl ebp, 2
    add ebp, eax
    mov al, byte ptr [ebp + _sector + 27]
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_18301
engine_at_182f6:
    mov eax, dword ptr [ebp + _sector + 16]
    {disp32} jmp engine_at_810c
engine_at_18301:
    xor esi, esi
    mov si, word ptr [ebp + _sector]
    shl esi, 5
    movsx eax, word ptr [esi + _wall + 8]
    shl eax, 5
    mov edx, dword ptr [esi + _wall]
    mov edi, dword ptr [eax + _wall]
    sub edi, edx
    mov dword ptr [esp + 8], edi
    mov edi, dword ptr [eax + _wall + 4]
    mov eax, dword ptr [esp + 8]
    imul eax, eax
    mov ebx, dword ptr [esi + _wall + 4]
    sub edi, ebx
    mov edx, edi
    imul edx, edi
    add eax, edx
    test eax, eax
    jns engine_at_1834b
    neg eax
engine_at_1834b:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_1835d
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_18371
engine_at_1835d:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_18371:
    sar eax, 0xa
    test eax, eax
    {disp32} je engine_at_182f6
    mov dx, word ptr [ebp + _sector + 10]
    mov ebx, eax
    movsx eax, dx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    imul edi, eax
    mov edx, dword ptr [esp + 8]
    imul edx, eax
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 8], edx
    mov eax, dword ptr [esi + _wall]
    mov edx, dword ptr [esp + 4]
    mov ecx, dword ptr [esi + _wall + 4]
    sub edx, eax
    mov eax, edi
    sub ebx, ecx
    neg eax
    mov edi, edx
    mov esi, eax
    mov eax, dword ptr [esp + 8]
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x17
    add eax, dword ptr [ebp + _sector + 16]
    {disp32} jmp engine_at_810c
owallmost_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov ebp, eax
    mov dword ptr [esp + 0x10], edx
    mov ecx, ebx
    mov eax, dword ptr [_globaluclip]
    mov ebx, dword ptr [edx*4 + _yb1]
    imul eax, ebx
    shl ecx, 3
    cmp ecx, eax
    setl al
    {noimm8s} and eax, 0xff
    mov esi, dword ptr [edx*4 + _yb2]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [_globaluclip]
    imul eax, esi
    cmp ecx, eax
    setl al
    {noimm8s} and eax, 0xff
    mov edi, dword ptr [esp + 0xc]
    add eax, eax
    add edi, eax
    mov eax, dword ptr [_globaldclip]
    imul eax, ebx
    mov dword ptr [esp + 0xc], edi
    cmp ecx, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 2
    lea esi, [edi + eax]
    mov eax, dword ptr [_globaldclip]
    imul eax, dword ptr [edx*4 + _yb2]
    mov dword ptr [esp + 0xc], esi
    cmp ecx, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 3
    lea edx, [esi + eax]
    mov esi, dword ptr [esp + 0x10]
    shl esi, 2
    mov eax, dword ptr [esi + _xb2]
    mov ebx, dword ptr [esi + _xb1]
    sub eax, ebx
    mov dword ptr [esp + 0xc], edx
    mov dword ptr [esp + 4], eax
    mov eax, edx
    mov edx, dword ptr [esp + 4]
    add edx, edx
    and eax, 3
    add edx, 2
    cmp eax, 3
    jne engine_at_184bb
    mov ecx, edx
    lea edi, [ebx + ebx]
    xor eax, eax
engine_at_184a5:
    add edi, ebp
    test cl, 1
    je engine_at_184ad
    stosb byte ptr es:[edi], al
engine_at_184ad:
    shr ecx, 2
    jae engine_at_184b4
    stosw word ptr es:[edi], ax
engine_at_184b4:
    rep stosd dword ptr es:[edi], eax
    {disp32} jmp engine_at_18a21
engine_at_184bb:
    mov eax, dword ptr [esp + 0xc]
    and eax, 0xc
    cmp eax, 0xc
    jne engine_at_184e3
    mov eax, dword ptr [_ydimen]
    mov ebx, dword ptr [_ydimen]
    mov ecx, edx
    mov edi, dword ptr [esi + _xb1]
    shl eax, 0x10
    add edi, edi
    add eax, ebx
    jmp engine_at_184a5
engine_at_184e3:
    mov ebx, dword ptr [_xdimenscale]
    mov eax, ecx
    imul ebx
    shrd eax, edx, 8
    mov edi, eax
    mov dword ptr [esp + 8], eax
    mov ah, byte ptr [esp + 0xc]
    test ah, 3
    {disp32} je engine_at_18740
    mov ebx, dword ptr [_globaluclip]
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esi + _ry1]
    mov edi, eax
    mov eax, dword ptr [esi + _ry2]
    sub eax, ecx
    mov edx, dword ptr [esi + _rx1]
    mov ecx, eax
    mov eax, dword ptr [esi + _rx2]
    mov ebx, dword ptr [esi + _ry1]
    sub eax, edx
    mov edx, edi
    sub edx, ebx
    mov ebx, eax
    mov eax, edx
    imul ebx
    idiv ecx
    mov esi, dword ptr [esi + _rx1]
    mov ecx, edi
    add esi, eax
    mov eax, dword ptr [_halfxdimen]
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add edx, eax
    mov dword ptr [esp + 0x14], edx
    test esi, esi
    jle engine_at_18571
    lea ecx, [edx - 1]
    mov dword ptr [esp + 0x14], ecx
engine_at_18571:
    mov eax, dword ptr [esp + 0xc]
    mov esi, dword ptr [esp + 0x10]
    and eax, 3
    shl esi, 2
    cmp eax, 2
    {disp32} jne engine_at_18659
    mov edx, dword ptr [esp + 0x14]
    cmp edx, dword ptr [esi + _xb1]
    {disp32} jl engine_at_18636
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esi + _yb1]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov ecx, eax
    mov ebx, dword ptr [esi + _xb1]
    mov eax, dword ptr [esp + 0x14]
    sub eax, ebx
    mov dword ptr [esp], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 8]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, eax
    mov ebx, dword ptr [esp]
    sub edx, ecx
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    mov edi, dword ptr [esi + _xb1]
    add edx, ecx
    mov ecx, dword ptr [esp + 0x14]
    sub ecx, edi
    lea ebx, [edi + edi]
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_18630
engine_at_1860d:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_1860d
    {noimm8s} test ebx, 1
    je engine_at_18636
engine_at_18630:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_18636:
    mov eax, dword ptr [esp + 0x14]
    inc eax
    jmp engine_at_18647
engine_at_1863d:
    mov esi, eax
    inc eax
    {noimm8s} {disp8} mov word ptr [ebp + esi*2], 0
engine_at_18647:
    mov esi, dword ptr [esp + 0x10]
    cmp eax, dword ptr [esi*4 + _xb2]
    jle engine_at_1863d
    {disp32} jmp engine_at_18722
engine_at_18659:
    mov eax, dword ptr [esp + 0x14]
    cmp eax, dword ptr [esi + _xb2]
    {disp32} jg engine_at_18703
    mov eax, dword ptr [esp + 8]
    mov ebx, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov ebx, dword ptr [esp + 0x14]
    mov ecx, eax
    mov edi, dword ptr [esi + _xb2]
    mov eax, dword ptr [esp + 8]
    sub edi, ebx
    mov ebx, dword ptr [esi + _yb2]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, eax
    sub edx, ecx
    lea ebx, [edi + 1]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    add edx, ecx
    mov ecx, dword ptr [esi + _xb2]
    mov esi, dword ptr [esp + 0x14]
    sub ecx, esi
    lea ebx, [esi + esi]
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_186fd
engine_at_186da:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_186da
    {noimm8s} test ebx, 1
    je engine_at_18703
engine_at_186fd:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_18703:
    mov eax, dword ptr [esp + 0x10]
    mov ebx, dword ptr [esp + 0x14]
    mov eax, dword ptr [eax*4 + _xb1]
    jmp engine_at_1871e
engine_at_18714:
    mov esi, eax
    inc eax
    {noimm8s} {disp8} mov word ptr [ebp + esi*2], 0
engine_at_1871e:
    cmp eax, ebx
    jl engine_at_18714
engine_at_18722:
    mov eax, dword ptr [esp + 0x14]
    add eax, eax
    add ebp, eax
    {disp8} cmp word ptr [ebp], 0
    {disp32} jge engine_at_18a21
    {noimm8s} {disp8} mov word ptr [ebp], 0
    {disp32} jmp engine_at_18a21
engine_at_18740:
    test ah, 0xc
    {disp32} je engine_at_18994
    mov eax, ecx
    mov edx, ecx
    mov ecx, dword ptr [_globaldclip]
    sar edx, 0x1f
    idiv ecx
    mov ebx, dword ptr [esi + _rx1]
    mov edi, eax
    mov ecx, dword ptr [esi + _ry2]
    mov edx, dword ptr [esi + _ry1]
    mov eax, dword ptr [esi + _rx2]
    sub ecx, edx
    mov edx, edi
    sub eax, ebx
    sub edx, dword ptr [esi + _ry1]
    mov ebx, eax
    mov eax, edx
    imul ebx
    idiv ecx
    mov esi, dword ptr [esi + _rx1]
    mov ecx, edi
    add esi, eax
    mov eax, dword ptr [_halfxdimen]
    mov ebx, esi
    imul ebx
    idiv ecx
    mov edx, dword ptr [_halfxdimen]
    add edx, eax
    mov dword ptr [esp + 0x14], edx
    test esi, esi
    jle engine_at_187b2
    lea ecx, [edx - 1]
    mov dword ptr [esp + 0x14], ecx
engine_at_187b2:
    mov eax, dword ptr [esp + 0xc]
    mov esi, dword ptr [esp + 0x10]
    and eax, 0xc
    shl esi, 2
    cmp eax, 8
    {disp32} jne engine_at_1889f
    mov edx, dword ptr [esp + 0x14]
    cmp edx, dword ptr [esi + _xb1]
    {disp32} jl engine_at_18877
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [esi + _yb1]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov ecx, eax
    mov ebx, dword ptr [esi + _xb1]
    mov eax, dword ptr [esp + 0x14]
    sub eax, ebx
    mov dword ptr [esp], eax
    mov ebx, edi
    mov eax, dword ptr [esp + 8]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, eax
    mov ebx, dword ptr [esp]
    sub edx, ecx
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    mov edi, dword ptr [esi + _xb1]
    add edx, ecx
    mov ecx, dword ptr [esp + 0x14]
    sub ecx, edi
    lea ebx, [edi + edi]
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_18871
engine_at_1884e:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_1884e
    {noimm8s} test ebx, 1
    je engine_at_18877
engine_at_18871:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_18877:
    mov eax, dword ptr [esp + 0x14]
    inc eax
    jmp engine_at_1888d
engine_at_1887e:
    mov esi, eax
    mov dx, word ptr [_ydimen]
    inc eax
    {disp8} mov word ptr [ebp + esi*2], dx
engine_at_1888d:
    mov esi, dword ptr [esp + 0x10]
    cmp eax, dword ptr [esi*4 + _xb2]
    jle engine_at_1887e
    {disp32} jmp engine_at_1896b
engine_at_1889f:
    mov eax, dword ptr [esp + 0x14]
    cmp eax, dword ptr [esi + _xb2]
    {disp32} jg engine_at_18947
    mov eax, dword ptr [esp + 8]
    mov ebx, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov ebx, dword ptr [esp + 0x14]
    mov ecx, eax
    mov edi, dword ptr [esi + _xb2]
    mov eax, dword ptr [esp + 8]
    sub edi, ebx
    mov ebx, dword ptr [esi + _yb2]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, eax
    sub edx, ecx
    inc edi
    mov eax, edx
    sar edx, 0x1f
    idiv edi
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    add edx, ecx
    mov ecx, dword ptr [esi + _xb2]
    mov esi, dword ptr [esp + 0x14]
    sub ecx, esi
    lea ebx, [esi + esi]
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_18941
engine_at_1891e:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_1891e
    {noimm8s} test ebx, 1
    je engine_at_18947
engine_at_18941:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_18947:
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [esp + 0x14]
    mov eax, dword ptr [eax*4 + _xb1]
    jmp engine_at_18967
engine_at_18958:
    mov esi, eax
    mov dx, word ptr [_ydimen]
    inc eax
    {disp8} mov word ptr [ebp + esi*2], dx
engine_at_18967:
    cmp eax, ecx
    jl engine_at_18958
engine_at_1896b:
    mov eax, dword ptr [esp + 0x14]
    add eax, eax
    add ebp, eax
    mov edx, dword ptr [_ydimen]
    {disp8} movsx eax, word ptr [ebp]
    cmp eax, edx
    {disp32} jle engine_at_18a21
    mov ax, word ptr [_ydimen]
    {disp8} mov word ptr [ebp], ax
    {disp32} jmp engine_at_18a21
engine_at_18994:
    mov eax, edi
    mov ebx, dword ptr [esi + _yb1]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov ecx, eax
    mov ebx, dword ptr [esi + _yb2]
    mov eax, edi
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 8
    shl eax, 8
    idiv ebx
    mov edx, eax
    mov ebx, dword ptr [esp + 4]
    sub edx, ecx
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_globalhoriz]
    mov ebx, dword ptr [esi + _xb1]
    shl edx, 0x10
    mov esi, eax
    add ebx, ebx
    add edx, ecx
    add ebp, ebx
    mov ecx, dword ptr [esp + 4]
    mov eax, ebp
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_18a1b
engine_at_189f8:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_189f8
    {noimm8s} test ebx, 1
    je engine_at_18a21
engine_at_18a1b:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_18a21:
    mov eax, dword ptr [esp + 0xc]
engine_at_18a25:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
grouscan_:
    push esi
    push edi
    push ebp
    sub esp, 0x40
    push eax
    push edx
    mov esi, ebx
    mov byte ptr [esp + 0x44], cl
    movsx edx, bx
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov ebp, OFFSET FLAT:_sector
    add eax, edx
    add ebp, eax
    test cl, cl
    jne engine_at_18a89
    xor eax, eax
    mov al, byte ptr [ebp + 0x1a]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 4]
    mov word ptr [_globalpicnum], ax
    movsx eax, byte ptr [ebp + 0x14]
    mov dword ptr [_globalshade], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x1c]
    mov dword ptr [_globalpal], eax
    movsx eax, word ptr [ebp + 8]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [ebp + 0xc]
    jmp engine_at_18abb
engine_at_18a89:
    xor eax, eax
    mov al, byte ptr [ebp + 0x1b]
    mov dword ptr [_globalorientation], eax
    mov ax, word ptr [ebp + 6]
    mov word ptr [_globalpicnum], ax
    movsx eax, byte ptr [ebp + 0x15]
    mov dword ptr [_globalshade], eax
    xor eax, eax
    mov al, byte ptr [ebp + 0x1d]
    mov dword ptr [_globalpal], eax
    movsx eax, word ptr [ebp + 0xa]
    mov dword ptr [esp + 0x28], eax
    mov eax, dword ptr [ebp + 0x10]
engine_at_18abb:
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [_globalvisibility]
    mov dword ptr [_globvis], eax
    mov dl, byte ptr [ebp + 0x1e]
    test dl, dl
    je engine_at_18ae8
    mov al, dl
    xor ebx, ebx
    add al, 0x10
    mov bl, al
    mov eax, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 4
    mov dword ptr [_globvis], eax
engine_at_18ae8:
    movsx eax, word ptr [_globalpicnum]
    test byte ptr [eax*4 + _picanm], 0xc0
    je engine_at_18b08
    movsx edx, si
    call animateoffs_
    add word ptr [_globalpicnum], ax
engine_at_18b08:
    movsx eax, word ptr [_globalpicnum]
    cmp dword ptr [eax*4 + _waloff], 0
    jne engine_at_18b1e
    call loadtile_
engine_at_18b1e:
    mov ax, word ptr [_globalpicnum]
    cwde
    mov ecx, eax
    shr eax, 3
    {noimm8s} mov ebx, 0x1010101
    rol ebx, cl
    or byte ptr [eax + _gotpic], bl
    movsx eax, word ptr [_globalpicnum]
    mov edx, dword ptr [eax*4 + _waloff]
    mov dword ptr [esp + 0x14], edx
    mov dl, byte ptr [eax + _picsiz]
    and dl, 0xf
    {noimm8s} and edx, 0xff
    mov al, byte ptr [eax + _picsiz]
    mov dword ptr [esp + 0x40], edx
    {noimm8s} and eax, 0xff
    sar eax, 4
    mov dword ptr [esp + 0x38], eax
    {noimm8s} mov eax, 0x20
    mov esi, dword ptr [esp + 0x38]
    sub eax, edx
    sub eax, esi
    mov dword ptr [esp + 0x1c], eax
    {noimm8s} mov eax, 0x20
    sub eax, esi
    mov cl, byte ptr [esp + 0x40]
    mov dword ptr [esp + 0x20], eax
    {noimm8s} mov eax, 1
    shl eax, cl
    mov cl, byte ptr [esp + 0x38]
    dec eax
    shl eax, cl
    mov dword ptr [esp + 0x18], eax
    xor eax, eax
    mov ebx, dword ptr [_globvis]
    mov dword ptr [esp + 0x40], eax
    imul ebx
    shrd eax, edx, 0x19
    add eax, dword ptr [_globalshade]
    test eax, eax
    jle engine_at_18bd2
    mov ebx, dword ptr [_globvis]
    xor eax, eax
    imul ebx
    shrd eax, edx, 0x19
    add eax, dword ptr [_globalshade]
    jmp engine_at_18bd4
engine_at_18bd2:
    xor eax, eax
engine_at_18bd4:
    movsx edx, word ptr [_numpalookups]
    dec edx
    cmp eax, edx
    jge engine_at_18c16
    mov eax, dword ptr [esp + 0x40]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x19
    add eax, dword ptr [_globalshade]
    test eax, eax
    jle engine_at_18c12
    mov eax, dword ptr [esp + 0x40]
    mov ebx, dword ptr [_globvis]
    imul ebx
    shrd eax, edx, 0x19
    add eax, dword ptr [_globalshade]
    jmp engine_at_18c18
engine_at_18c12:
    xor eax, eax
    jmp engine_at_18c18
engine_at_18c16:
    mov eax, edx
engine_at_18c18:
    mov ebx, dword ptr [esp + 0x18]
    mov edx, dword ptr [_globalpal]
    mov edi, dword ptr [_ylookup + 4]
    shl eax, 8
    mov esi, dword ptr [edx*4 + _palookup]
    xor ecx, ecx
    add esi, eax
    mov eax, dword ptr [esp + 0x20]
    mov edx, dword ptr [esp + 0x1c]
    shl eax, 8
    neg edi
    add eax, edx
    mov edx, dword ptr [esp + 0x14]
    call setupslopevlin_
    xor eax, eax
    {disp8} mov ax, word ptr [ebp]
    {noimm8s} mov edx, OFFSET FLAT:_wall
    mov dword ptr [esp + 0x40], eax
    shl eax, 5
    add edx, eax
    movsx eax, word ptr [edx + 8]
    mov dword ptr [esp + 0x2c], edx
    shl eax, 5
    mov ebx, dword ptr [esp + 0x2c]
    mov edx, dword ptr [eax + _wall]
    mov esi, dword ptr [ebx + 4]
    mov eax, dword ptr [eax + _wall + 4]
    mov ecx, dword ptr [ebx]
    sub eax, esi
    sub edx, ecx
    mov dword ptr [esp + 0x30], eax
    mov eax, edx
    imul eax, edx
    mov dword ptr [esp + 0x34], edx
    mov edx, dword ptr [esp + 0x30]
    imul edx, edx
    add eax, edx
    test eax, eax
    jns engine_at_18ca2
    neg eax
engine_at_18ca2:
    bsr ecx, eax
    cmp cl, 0xb
    jge engine_at_18cb4
    movzx eax, word ptr [eax*2 + _sqrtable]
    jmp engine_at_18cc8
engine_at_18cb4:
    sub cl, 9
    and cl, 0xfe
    sar eax, cl
    movzx eax, word ptr [eax*2 + _sqrtable]
    sar cl, 1
    shl eax, cl
engine_at_18cc8:
    sar eax, 0xa
    test eax, eax
    {disp32} je engine_at_19109
    mov ebx, eax
    mov eax, dword ptr [esp + 0x28]
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x14
    shl eax, 0x14
    idiv ebx
    mov edx, dword ptr [esp + 0x34]
    imul edx, eax
    mov dword ptr [esp + 0x34], edx
    mov edx, dword ptr [esp + 0x30]
    imul edx, eax
    mov eax, dword ptr [_globalposx]
    shl eax, 8
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [_globalposy]
    shl eax, 8
    mov dword ptr [_globaly1], eax
    neg eax
    mov dword ptr [_globaly1], eax
    {noimm8s} mov eax, 0x40000000
    mov dword ptr [esp + 0x30], edx
    mov edx, eax
    mov ebx, dword ptr [_halfxdimen]
    sar edx, 0x1f
    idiv ebx
    mov dword ptr [esp + 0x40], eax
    mov ebx, dword ptr [esp + 0x40]
    mov eax, dword ptr [_singlobalang]
    imul ebx
    shrd eax, edx, 0x16
    mov ebp, eax
    mov eax, dword ptr [_cosglobalang]
    imul ebx
    shrd eax, edx, 0x16
    mov esi, dword ptr [_halfxdimen]
    mov ecx, eax
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 4]
    mov edx, ebx
    sub eax, esi
    imul edx, eax
    mov eax, dword ptr [_singlobalang]
    mov ebx, edx
    mov dword ptr [esp + 0x40], edx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [_cosglobalang]
    sub edx, eax
    mov eax, dword ptr [_cosglobalang]
    mov dword ptr [_globalx2], edx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [_singlobalang]
    add eax, edx
    mov dword ptr [_globaly2], eax
    mov eax, dword ptr [_xdimscale]
    shl eax, 3
    mov edi, dword ptr [_globalhoriz]
    mov dword ptr [_globalzd], eax
    {noimm8s} mov eax, 1
    mov edx, dword ptr [_globalzd]
    sub eax, edi
    imul edx, eax
    neg ebp
    mov eax, dword ptr [esp + 0x30]
    mov ebx, dword ptr [_globaly2]
    mov dword ptr [esp + 0xc], eax
    neg eax
    mov edi, dword ptr [_globalx2]
    mov dword ptr [esp + 0xc], eax
    mov esi, eax
    mov eax, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x10], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xf
    mov edx, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0xc]
    mov edi, ebp
    mov ebx, ecx
    sub edx, eax
    mov eax, dword ptr [esp + 0x34]
    mov dword ptr [_globalzx], edx
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0x17
    mov edx, eax
    mov dword ptr [esp + 0x3c], eax
    neg edx
    mov bh, byte ptr [_globalorientation]
    mov dword ptr [esp + 0x3c], edx
    test bh, 4
    je engine_at_18e96
    mov eax, edi
    mov dword ptr [esp + 0x40], ebp
    mov dword ptr [esp + 8], eax
    mov ebx, eax
    mov eax, dword ptr [_globalx1]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [_globaly1]
    mov ebp, ecx
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [esp + 0x40]
    neg ebp
    mov dword ptr [_globaly1], eax
    mov eax, dword ptr [_globalx2]
    neg ebx
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [esp + 8], ebx
    mov dword ptr [_globalx2], eax
    mov ecx, eax
    mov eax, dword ptr [esp + 0x40]
    neg ecx
    mov esi, eax
    mov dword ptr [_globaly2], eax
    neg esi
    mov dword ptr [_globalx2], ecx
    mov dword ptr [_globaly2], esi
engine_at_18e96:
    test byte ptr [_globalorientation], 0x10
    je engine_at_18ebb
    mov edi, dword ptr [_globalx1]
    mov eax, dword ptr [_globalx2]
    neg ebp
    neg edi
    neg eax
    mov dword ptr [_globalx1], edi
    mov dword ptr [_globalx2], eax
engine_at_18ebb:
    test byte ptr [_globalorientation], 0x20
    je engine_at_18eea
    mov ecx, dword ptr [esp + 8]
    mov edx, dword ptr [_globaly1]
    mov ebx, dword ptr [_globaly2]
    neg edx
    neg ebx
    neg ecx
    mov dword ptr [_globaly1], edx
    mov dword ptr [_globaly2], ebx
    mov dword ptr [esp + 8], ecx
engine_at_18eea:
    mov edx, dword ptr [esp + 0x2c]
    mov edi, dword ptr [_globalposx]
    mov eax, dword ptr [_globalposy]
    mov esi, dword ptr [edx]
    mov ebx, dword ptr [edx + 4]
    sub edi, esi
    sub eax, ebx
    mov esi, dword ptr [esp + 0x30]
    mov ebx, eax
    mov eax, dword ptr [esp + 0x34]
    neg esi
    imul ebx
    xchg esi, eax
    mov ebx, edx
    imul edi
    add eax, esi
    adc edx, ebx
    shrd eax, edx, 0xb
    mov edx, dword ptr [esp + 0x24]
    sub edx, dword ptr [_globalposz]
    shl edx, 0xc
    add eax, edx
    mov dword ptr [esp + 0x40], eax
    mov ebx, dword ptr [esp + 0x40]
    mov eax, dword ptr [_globalx2]
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [_globalx2], eax
    mov eax, ebp
    imul ebx
    shrd eax, edx, 0x18
    mov ebp, eax
    mov eax, dword ptr [_globaly2]
    imul ebx
    shrd eax, edx, 0x10
    mov dword ptr [_globaly2], eax
    mov eax, dword ptr [esp + 8]
    imul ebx
    shrd eax, edx, 0x18
    mov dword ptr [esp + 8], eax
    movsx eax, word ptr [_globalpicnum]
    mov dl, byte ptr [eax + _picsiz]
    and dl, 0xf
    {noimm8s} mov ebx, 0xc
    {noimm8s} and edx, 0xff
    sub ebx, edx
    mov al, byte ptr [eax + _picsiz]
    mov dword ptr [esp + 0x40], ebx
    {noimm8s} and eax, 0xff
    {noimm8s} mov edx, 0xc
    sar eax, 4
    sub edx, eax
    mov al, byte ptr [_globalorientation]
    mov dword ptr [esp + 0x38], edx
    test al, 8
    je engine_at_18fbd
    lea esi, [ebx + 1]
    lea edi, [edx + 1]
    mov dword ptr [esp + 0x40], esi
    mov dword ptr [esp + 0x38], edi
engine_at_18fbd:
    mov cl, byte ptr [esp + 0x40]
    mov eax, dword ptr [_globalx1]
    mov edi, dword ptr [esp + 8]
    shl eax, cl
    mov edx, dword ptr [_globalx2]
    mov dword ptr [_globalx1], eax
    mov eax, dword ptr [esp + 0x40]
    mov ebx, dword ptr [_globaly1]
    sub eax, 4
    mov esi, dword ptr [_globaly2]
    mov cl, al
    mov eax, dword ptr [esp + 0x38]
    shl edx, cl
    shl ebp, cl
    mov cl, byte ptr [esp + 0x38]
    mov dword ptr [_globalx2], edx
    shl ebx, cl
    sub eax, 4
    mov dword ptr [_globaly1], ebx
    mov cl, al
    mov ah, byte ptr [esp + 0x44]
    shl esi, cl
    shl edi, cl
    mov dword ptr [_globaly2], esi
    mov dword ptr [esp + 8], edi
    test ah, ah
    {disp32} jne engine_at_19099
    mov ecx, dword ptr [esp + 4]
    mov edi, dword ptr [esp]
    jmp engine_at_19090
engine_at_1902e:
    lea eax, [ecx + ecx]
    mov bx, word ptr [eax + _uplc]
    mov si, word ptr [eax + _dmost]
    movsx edx, word ptr [eax + _umost]
    cmp bx, si
    jge engine_at_1904f
    mov eax, ebx
    jmp engine_at_19051
engine_at_1904f:
    mov eax, esi
engine_at_19051:
    movsx ebx, ax
    cmp edx, ebx
    jge engine_at_1905f
    mov eax, ecx
    call slopevlin1_
engine_at_1905f:
    mov eax, dword ptr [_globalx2]
    add eax, ebp
    mov edx, dword ptr [_globaly2]
    mov dword ptr [_globalx2], eax
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [_globalzx]
    add edx, eax
    mov eax, dword ptr [esp + 0x3c]
    inc ecx
    add ebx, eax
    mov dword ptr [_globaly2], edx
    mov dword ptr [_globalzx], ebx
engine_at_19090:
    cmp ecx, edi
    jle engine_at_1902e
    {disp32} jmp engine_at_19109
engine_at_19099:
    mov ecx, dword ptr [esp + 4]
    jmp engine_at_19104
engine_at_1909f:
    lea eax, [ecx + ecx]
    mov dx, word ptr [eax + _dplc]
    mov bx, word ptr [eax + _umost]
    cmp dx, bx
    jle engine_at_190b9
    mov eax, edx
    jmp engine_at_190bb
engine_at_190b9:
    mov eax, ebx
engine_at_190bb:
    movsx edx, ax
    movsx ebx, word ptr [ecx*2 + _dmost]
    cmp edx, ebx
    jge engine_at_190d1
    mov eax, ecx
    call slopevlin1_
engine_at_190d1:
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [_globalx2]
    mov ebx, dword ptr [_globaly2]
    mov esi, dword ptr [_globalzx]
    inc ecx
    add edx, ebp
    add ebx, eax
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [_globalx2], edx
    add esi, eax
    mov dword ptr [_globaly2], ebx
    mov dword ptr [_globalzx], esi
engine_at_19104:
    cmp ecx, dword ptr [esp]
    jle engine_at_1909f
engine_at_19109:
    add esp, 0x48
    pop ebp
    pop edi
    pop esi
    ret
slopevlin1_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov ecx, eax
    mov dword ptr [esp], edx
    mov ebp, ebx
    mov eax, ebx
    mov edx, dword ptr [_chainnumpages]
    shl eax, 2
    cmp edx, 2
    jl engine_at_19160
    mov edi, dword ptr [_viewoffset]
    add ecx, edi
    mov edx, ecx
    mov ebx, dword ptr [eax + _xyaspect]
    sar edx, 2
    mov eax, dword ptr [_chainplace]
    add edx, ebx
    add eax, edx
    and ecx, 3
    mov dword ptr [esp + 8], eax
    {noimm8s} mov eax, 1
    {noimm8s} mov edx, 0x3c5
    shl eax, cl
    out dx, al
    jmp engine_at_1917b
engine_at_19160:
    mov ebx, dword ptr [eax + _xyaspect]
    mov esi, dword ptr [_frameplace]
    add ecx, ebx
    mov eax, dword ptr [_viewoffset]
    add ecx, esi
    add eax, ecx
    mov dword ptr [esp + 8], eax
engine_at_1917b:
    mov eax, dword ptr [_globalzd]
    imul eax, ebp
    mov edx, dword ptr [_globalzx]
    add edx, eax
    mov eax, edx
    sar eax, 0xa
    mov dword ptr [esp + 0x14], edx
    mov edx, eax
    test eax, eax
    jns engine_at_1919c
    neg eax
engine_at_1919c:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_191c4
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_191cf
engine_at_191c4:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_191cf:
    test edx, edx
    jns engine_at_191d5
    neg eax
engine_at_191d5:
    mov ebx, eax
    mov eax, dword ptr [_globalx2]
    imul ebx
    shrd eax, edx, 0x10
    mov edi, dword ptr [_globalx1]
    add edi, eax
    mov eax, dword ptr [_globaly2]
    mov ecx, dword ptr [esp]
    imul ebx
    shrd eax, edx, 0x10
    mov esi, dword ptr [_globaly1]
    sub ebp, ecx
    sub esi, eax
    {disp32} jmp engine_at_192e2
engine_at_19207:
    mov eax, dword ptr [_globalzd]
    mov edx, dword ptr [esp + 0x14]
    shl eax, 3
    sub edx, eax
    mov eax, edx
    sar eax, 0xa
    mov dword ptr [esp + 0x14], edx
    mov edx, eax
    test eax, eax
    jns engine_at_19226
    neg eax
engine_at_19226:
    mov dword ptr [_fpuasm], eax
    fild dword ptr [_fpuasm]
    fstp dword ptr [_fpuasm]
    mov ecx, dword ptr [_fpuasm]
    shr ecx, 0x17
    sub cl, 0x88
    jns engine_at_1924e
    mov eax, dword ptr [eax*4 + _reciptable]
    jmp engine_at_19259
engine_at_1924e:
    shr eax, cl
    mov eax, dword ptr [eax*4 + _reciptable]
    shr eax, cl
engine_at_19259:
    test edx, edx
    jns engine_at_1925f
    neg eax
engine_at_1925f:
    mov ebx, eax
    mov eax, dword ptr [_globalx2]
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_globalx1]
    add edx, eax
    mov eax, dword ptr [_globaly2]
    mov dword ptr [esp + 0x10], edx
    imul ebx
    shrd eax, edx, 0x10
    mov edx, dword ptr [_globaly1]
    mov ecx, dword ptr [esp + 0x10]
    sub edx, eax
    sub ecx, edi
    mov dword ptr [esp + 0xc], edx
    mov eax, edx
    shl ecx, 5
    sub eax, esi
    xor edx, edx
    shl eax, 5
    shl esi, 8
    mov dword ptr [_asm1], eax
    mov dword ptr [esp + 4], esi
    mov eax, dword ptr [esp + 8]
    cmp ebp, 8
    jle engine_at_192bd
    {noimm8s} mov ebx, 8
    jmp engine_at_192bf
engine_at_192bd:
    mov ebx, ebp
engine_at_192bf:
    shl edi, 8
    mov esi, edx
    mov edx, dword ptr [esp + 4]
    add ebx, edi
    mov edi, eax
    xor eax, eax
    sub ebp, 8
    call slopevlin_
    mov edi, dword ptr [esp + 0x10]
    mov esi, dword ptr [esp + 0xc]
    mov dword ptr [esp + 8], eax
engine_at_192e2:
    test ebp, ebp
    {disp32} jg engine_at_19207
    call faketimerhandler_
    {disp32} jmp engine_at_18a25
wallmost_:
    push esi
    push edi
    push ebp
    sub esp, 0x48
    mov ebp, eax
    mov dword ptr [esp + 0x3c], edx
    mov dword ptr [esp + 0x24], ebx
    mov byte ptr [esp + 0x44], cl
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add eax, ebx
    test cl, cl
    jne engine_at_19337
    mov ecx, dword ptr [_globalposz]
    mov ebx, dword ptr [eax + _sector + 12]
    mov al, byte ptr [eax + _sector + 26]
    sub ebx, ecx
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_19364
    jmp engine_at_19358
engine_at_19337:
    mov edx, dword ptr [_globalposz]
    mov ebx, dword ptr [eax + _sector + 16]
    mov al, byte ptr [eax + _sector + 27]
    sub ebx, edx
    and al, 2
    {noimm8s} and eax, 0xff
    jne engine_at_19364
engine_at_19354:
    mov edx, dword ptr [esp + 0x3c]
engine_at_19358:
    mov eax, ebp
    call owallmost_
    {disp32} jmp engine_at_19109
engine_at_19364:
    mov edx, dword ptr [esp + 0x24]
    mov eax, edx
    shl eax, 3
    mov ecx, dword ptr [esp + 0x3c]
    add eax, edx
    movsx ecx, word ptr [ecx*2 + _thewall]
    mov ax, word ptr [edx + eax*4 + _sector]
    {noimm8s} and eax, 0xffff
    cmp ecx, eax
    je engine_at_19354
    mov eax, ecx
    shl eax, 5
    mov edx, dword ptr [eax + _wall]
    mov dword ptr [esp + 0x34], edx
    movsx edx, word ptr [eax + _wall + 8]
    mov eax, dword ptr [eax + _wall + 4]
    mov esi, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x1c], eax
    shl edx, 5
    mov edi, dword ptr [esp + 0x1c]
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, dword ptr [edx + _wall]
    sub eax, edi
    sub ebx, esi
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [esp + 0x2c], ebx
    mov ebx, dword ptr [_halfxdimen]
    mov eax, dword ptr [eax*4 + _xb1]
    sub eax, ebx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x18
    shl eax, 0x18
    idiv ebx
    mov ebx, eax
    mov eax, dword ptr [_singlobalang]
    imul ebx
    shrd eax, edx, 0x18
    mov esi, dword ptr [_cosglobalang]
    sub esi, eax
    mov eax, dword ptr [_cosglobalang]
    imul ebx
    shrd eax, edx, 0x18
    mov ebx, dword ptr [esp + 0x18]
    imul ebx, esi
    add eax, dword ptr [_singlobalang]
    mov edx, dword ptr [esp + 0x2c]
    imul edx, eax
    sub edx, ebx
    mov ebx, dword ptr [_globalposy]
    mov dword ptr [esp + 4], edx
    mov edx, edi
    sub edx, ebx
    imul esi, edx
    mov ecx, dword ptr [_globalposx]
    mov edx, dword ptr [esp + 0x34]
    sub edx, ecx
    imul eax, edx
    mov ecx, dword ptr [esp + 4]
    sub esi, eax
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp], esi
    mov ebx, esi
    mov esi, dword ptr [esp + 0x34]
    imul ebx
    idiv ecx
    add esi, eax
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    idiv ecx
    mov dh, byte ptr [esp + 0x44]
    add eax, edi
    test dh, dh
    jne engine_at_1948d
    movsx ecx, word ptr [esp + 0x24]
    mov ebx, eax
    mov edx, esi
    mov eax, ecx
    call getceilzofslope_
    mov ebx, dword ptr [_globalposz]
    mov edi, eax
    sub edi, ebx
    jmp engine_at_194a7
engine_at_1948d:
    movsx ecx, word ptr [esp + 0x24]
    mov ebx, eax
    mov edx, esi
    mov eax, ecx
    call getflorzofslope_
    mov edx, dword ptr [_globalposz]
    mov edi, eax
    sub edi, edx
engine_at_194a7:
    shl edi, 3
    mov eax, dword ptr [esp + 0x3c]
    mov ebx, dword ptr [_halfxdimen]
    mov eax, dword ptr [eax*4 + _xb2]
    sub eax, ebx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x18
    shl eax, 0x18
    idiv ebx
    mov ebx, eax
    mov eax, dword ptr [_singlobalang]
    imul ebx
    shrd eax, edx, 0x18
    mov esi, dword ptr [_cosglobalang]
    sub esi, eax
    mov eax, dword ptr [_cosglobalang]
    imul ebx
    shrd eax, edx, 0x18
    mov edx, dword ptr [esp + 0x18]
    imul edx, esi
    mov ecx, dword ptr [_singlobalang]
    mov ebx, dword ptr [esp + 0x2c]
    add eax, ecx
    imul ebx, eax
    sub ebx, edx
    mov edx, dword ptr [esp + 0x1c]
    mov dword ptr [esp + 4], ebx
    sub edx, dword ptr [_globalposy]
    imul esi, edx
    mov ecx, dword ptr [_globalposx]
    mov edx, dword ptr [esp + 0x34]
    sub edx, ecx
    imul eax, edx
    mov ecx, dword ptr [esp + 4]
    sub esi, eax
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [esp], esi
    mov ebx, esi
    mov esi, dword ptr [esp + 0x34]
    imul ebx
    idiv ecx
    add esi, eax
    mov eax, dword ptr [esp + 0x18]
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x1c]
    mov bl, byte ptr [esp + 0x44]
    add eax, edx
    test bl, bl
    jne engine_at_19564
    movsx ecx, word ptr [esp + 0x24]
    mov ebx, eax
    mov edx, esi
    mov eax, ecx
    call getceilzofslope_
    jmp engine_at_19574
engine_at_19564:
    movsx ecx, word ptr [esp + 0x24]
    mov ebx, eax
    mov edx, esi
    mov eax, ecx
    call getflorzofslope_
engine_at_19574:
    sub eax, dword ptr [_globalposz]
    shl eax, 3
    mov dword ptr [esp + 0x30], eax
    mov edx, dword ptr [esp + 0x3c]
    mov eax, dword ptr [_globaluclip]
    imul eax, dword ptr [edx*4 + _yb1]
    cmp edi, eax
    setl al
    {noimm8s} and eax, 0xff
    mov ebx, dword ptr [edx*4 + _yb2]
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [_globaluclip]
    imul eax, ebx
    cmp eax, dword ptr [esp + 0x30]
    setg al
    {noimm8s} and eax, 0xff
    mov esi, dword ptr [esp + 0x38]
    add eax, eax
    mov ebx, dword ptr [edx*4 + _yb1]
    add esi, eax
    mov eax, dword ptr [_globaldclip]
    imul eax, ebx
    mov dword ptr [esp + 0x38], esi
    cmp edi, eax
    setg al
    {noimm8s} and eax, 0xff
    shl eax, 2
    lea ecx, [esi + eax]
    mov eax, dword ptr [_globaldclip]
    imul eax, dword ptr [edx*4 + _yb2]
    mov edx, dword ptr [esp + 0x30]
    mov dword ptr [esp + 0x38], ecx
    cmp eax, edx
    setl al
    {noimm8s} and eax, 0xff
    mov esi, dword ptr [esp + 0x3c]
    shl eax, 3
    shl esi, 2
    lea ebx, [ecx + eax]
    mov eax, dword ptr [esi + _xb2]
    mov ecx, dword ptr [esi + _xb1]
    sub eax, ecx
    mov dword ptr [esp + 0x14], eax
    mov dword ptr [esp + 0x38], ebx
    mov ecx, dword ptr [esp + 0x14]
    mov eax, ebx
    add ecx, ecx
    and eax, 3
    add ecx, 2
    cmp eax, 3
    jne engine_at_1965d
    mov edi, dword ptr [esi + _xb1]
    add edi, edi
    xor eax, eax
engine_at_19645:
    add edi, ebp
    test cl, 1
    je engine_at_1964d
    stosb byte ptr es:[edi], al
engine_at_1964d:
    shr ecx, 2
    jae engine_at_19654
    stosw word ptr es:[edi], ax
engine_at_19654:
    rep stosd dword ptr es:[edi], eax
    mov eax, ebx
    {disp32} jmp engine_at_19109
engine_at_1965d:
    mov eax, ebx
    and eax, 0xc
    cmp eax, 0xc
    jne engine_at_19681
    mov eax, dword ptr [_ydimen]
    mov edx, dword ptr [_ydimen]
    mov edi, dword ptr [esi + _xb1]
    shl eax, 0x10
    add edi, edi
    add eax, edx
    jmp engine_at_19645
engine_at_19681:
    mov eax, edx
    sub eax, edi
    mov bh, byte ptr [esp + 0x38]
    mov dword ptr [esp + 0x10], eax
    test bh, 3
    {disp32} je engine_at_19924
    mov eax, dword ptr [esi + _yb2]
    mov ecx, dword ptr [esi + _yb1]
    mov edx, dword ptr [_globaluclip]
    sub eax, ecx
    imul eax, edx
    mov ebx, dword ptr [esp + 0x30]
    add eax, edi
    sub eax, ebx
    mov ebx, eax
    mov eax, ecx
    imul eax, edx
    mov edx, edi
    sub edx, eax
    mov eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov ecx, eax
    mov edx, dword ptr [esi + _yb1]
    mov eax, dword ptr [esi + _yb2]
    mov ebx, ecx
    sub eax, edx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esi + _yb1]
    add edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x28], edx
    imul ebx
    shrd eax, edx, 0x1e
    mov ebx, dword ptr [esi + _yb1]
    lea edx, [edi + eax]
    mov eax, dword ptr [esi + _xb1]
    imul eax, ebx
    mov dword ptr [esp + 0x20], edx
    mov edx, dword ptr [esi + _yb2]
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esi + _xb2]
    imul eax, edx
    mov ebx, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x2c], eax
    sub eax, ebx
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esp + 0x34]
    add edx, eax
    mov ecx, dword ptr [esp + 0x28]
    mov eax, edx
    sar edx, 0x1f
    idiv ecx
    mov esi, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x40], eax
    test esi, esi
    jle engine_at_1975b
    dec eax
    mov dword ptr [esp + 0x40], eax
engine_at_1975b:
    mov eax, dword ptr [esp + 0x38]
    mov esi, dword ptr [esp + 0x3c]
    and eax, 3
    shl esi, 2
    cmp eax, 2
    {disp32} jne engine_at_1983d
    mov edx, dword ptr [esp + 0x40]
    cmp edx, dword ptr [esi + _xb1]
    {disp32} jl engine_at_1981a
    mov ebx, dword ptr [_xdimenscale]
    mov eax, edi
    mov ecx, dword ptr [esi + _yb1]
    imul ebx
    idiv ecx
    mov edi, eax
    mov ebx, dword ptr [esi + _xb1]
    mov eax, dword ptr [esp + 0x40]
    mov ecx, dword ptr [esp + 0x28]
    sub eax, ebx
    mov ebx, dword ptr [_xdimenscale]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x20]
    imul ebx
    idiv ecx
    mov edx, eax
    mov ebx, dword ptr [esp + 8]
    sub edx, edi
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov edx, dword ptr [_globalhoriz]
    shl edx, 0x10
    mov ecx, dword ptr [esp + 0x40]
    add edx, edi
    mov edi, dword ptr [esi + _xb1]
    sub ecx, edi
    lea ebx, [edi + edi]
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_19814
engine_at_197f1:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_197f1
    {noimm8s} test ebx, 1
    je engine_at_1981a
engine_at_19814:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_1981a:
    mov eax, dword ptr [esp + 0x40]
    inc eax
    jmp engine_at_1982b
engine_at_19821:
    mov esi, eax
    inc eax
    {noimm8s} {disp8} mov word ptr [ebp + esi*2], 0
engine_at_1982b:
    mov esi, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [esi*4 + _xb2]
    jle engine_at_19821
    {disp32} jmp engine_at_19906
engine_at_1983d:
    mov eax, dword ptr [esp + 0x40]
    cmp eax, dword ptr [esi + _xb2]
    {disp32} jg engine_at_198e7
    mov ecx, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x20]
    mov ebx, dword ptr [_xdimenscale]
    imul ebx
    idiv ecx
    mov ebx, dword ptr [esp + 0x40]
    mov edi, eax
    mov eax, dword ptr [esi + _xb2]
    mov ecx, dword ptr [esi + _yb2]
    sub eax, ebx
    mov ebx, dword ptr [_xdimenscale]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x30]
    imul ebx
    idiv ecx
    mov edx, eax
    mov ebx, dword ptr [esp + 8]
    sub edx, edi
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esi + _xb2]
    mov esi, dword ptr [esp + 0x40]
    sub ecx, esi
    mov edx, dword ptr [_globalhoriz]
    lea ebx, [esi + esi]
    shl edx, 0x10
    add ebx, ebp
    mov esi, eax
    mov eax, ebx
    add edx, edi
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_198e1
engine_at_198be:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_198be
    {noimm8s} test ebx, 1
    je engine_at_198e7
engine_at_198e1:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_198e7:
    mov eax, dword ptr [esp + 0x3c]
    mov edi, dword ptr [esp + 0x40]
    mov eax, dword ptr [eax*4 + _xb1]
    jmp engine_at_19902
engine_at_198f8:
    mov esi, eax
    inc eax
    {noimm8s} {disp8} mov word ptr [ebp + esi*2], 0
engine_at_19902:
    cmp eax, edi
    jl engine_at_198f8
engine_at_19906:
    mov eax, dword ptr [esp + 0x40]
    add eax, eax
    add ebp, eax
    {disp8} cmp word ptr [ebp], 0
    {disp32} jge engine_at_19c54
    {noimm8s} {disp8} mov word ptr [ebp], 0
    {disp32} jmp engine_at_19c54
engine_at_19924:
    test bh, 0xc
    {disp32} je engine_at_19bcd
    mov eax, dword ptr [esi + _yb2]
    mov edx, dword ptr [esi + _yb1]
    mov ebx, dword ptr [_globaldclip]
    sub eax, edx
    imul ebx, eax
    mov eax, edx
    imul eax, dword ptr [_globaldclip]
    mov ecx, dword ptr [esp + 0x30]
    mov edx, edi
    add ebx, edi
    sub edx, eax
    sub ebx, ecx
    mov eax, edx
    mov edx, eax
    sar edx, 0x1f
    shld edx, eax, 0x1e
    shl eax, 0x1e
    idiv ebx
    mov ecx, eax
    mov ebx, dword ptr [esi + _yb1]
    mov eax, dword ptr [esi + _yb2]
    sub eax, ebx
    mov ebx, ecx
    imul ebx
    shrd eax, edx, 0x1e
    mov edx, dword ptr [esi + _yb1]
    add edx, eax
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x28], edx
    imul ebx
    shrd eax, edx, 0x1e
    lea edx, [edi + eax]
    mov dword ptr [esp + 0x20], edx
    mov eax, dword ptr [esi + _xb1]
    imul eax, dword ptr [esi + _yb1]
    mov ebx, dword ptr [esi + _yb2]
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [esi + _xb2]
    imul eax, ebx
    mov esi, dword ptr [esp + 0x34]
    mov dword ptr [esp + 0x2c], eax
    mov ebx, ecx
    sub eax, esi
    imul ebx
    shrd eax, edx, 0x1e
    lea edx, [esi + eax]
    mov ebx, dword ptr [esp + 0x28]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x40], eax
    test ecx, ecx
    jle engine_at_199f1
    lea esi, [eax - 1]
    mov dword ptr [esp + 0x40], esi
engine_at_199f1:
    mov eax, dword ptr [esp + 0x38]
    mov esi, dword ptr [esp + 0x3c]
    and eax, 0xc
    shl esi, 2
    cmp eax, 8
    {disp32} jne engine_at_19ad7
    mov ecx, dword ptr [esp + 0x40]
    cmp ecx, dword ptr [esi + _xb1]
    {disp32} jl engine_at_19aaf
    mov ebx, dword ptr [_xdimenscale]
    mov eax, edi
    mov ecx, dword ptr [esi + _yb1]
    imul ebx
    idiv ecx
    mov edi, eax
    mov edx, dword ptr [esi + _xb1]
    mov eax, dword ptr [esp + 0x40]
    mov ecx, dword ptr [esp + 0x28]
    sub eax, edx
    mov ebx, dword ptr [_xdimenscale]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x20]
    imul ebx
    idiv ecx
    mov edx, eax
    mov ebx, dword ptr [esp + 8]
    sub edx, edi
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esp + 0x40]
    mov edx, dword ptr [_globalhoriz]
    mov ebx, dword ptr [esi + _xb1]
    shl edx, 0x10
    sub ecx, ebx
    add ebx, ebx
    mov esi, eax
    add ebx, ebp
    add edx, edi
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_19aa9
engine_at_19a86:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_19a86
    {noimm8s} test ebx, 1
    je engine_at_19aaf
engine_at_19aa9:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_19aaf:
    mov eax, dword ptr [esp + 0x40]
    inc eax
    jmp engine_at_19ac5
engine_at_19ab6:
    mov esi, eax
    mov dx, word ptr [_ydimen]
    inc eax
    {disp8} mov word ptr [ebp + esi*2], dx
engine_at_19ac5:
    mov esi, dword ptr [esp + 0x3c]
    cmp eax, dword ptr [esi*4 + _xb2]
    jle engine_at_19ab6
    {disp32} jmp engine_at_19ba4
engine_at_19ad7:
    mov eax, dword ptr [esp + 0x40]
    cmp eax, dword ptr [esi + _xb2]
    {disp32} jg engine_at_19b80
    mov ecx, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x20]
    mov ebx, dword ptr [_xdimenscale]
    imul ebx
    idiv ecx
    mov edx, dword ptr [esp + 0x40]
    mov edi, eax
    mov eax, dword ptr [esi + _xb2]
    mov ebx, dword ptr [_xdimenscale]
    sub eax, edx
    mov ecx, dword ptr [esi + _yb2]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esp + 0x30]
    imul ebx
    idiv ecx
    mov edx, eax
    mov ebx, dword ptr [esp + 8]
    sub edx, edi
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esi + _xb2]
    mov ebx, dword ptr [esp + 0x40]
    mov edx, dword ptr [_globalhoriz]
    mov esi, eax
    sub ecx, ebx
    add ebx, ebx
    shl edx, 0x10
    add ebx, ebp
    add edx, edi
    mov eax, ebx
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_19b7a
engine_at_19b57:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_19b57
    {noimm8s} test ebx, 1
    je engine_at_19b80
engine_at_19b7a:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_19b80:
    mov eax, dword ptr [esp + 0x3c]
    mov ebx, dword ptr [esp + 0x40]
    mov eax, dword ptr [eax*4 + _xb1]
    jmp engine_at_19ba0
engine_at_19b91:
    mov esi, eax
    mov dx, word ptr [_ydimen]
    inc eax
    {disp8} mov word ptr [ebp + esi*2], dx
engine_at_19ba0:
    cmp eax, ebx
    jl engine_at_19b91
engine_at_19ba4:
    mov eax, dword ptr [esp + 0x40]
    add eax, eax
    add ebp, eax
    mov esi, dword ptr [_ydimen]
    {disp8} movsx eax, word ptr [ebp]
    cmp eax, esi
    {disp32} jle engine_at_19c54
    mov ax, word ptr [_ydimen]
    {disp8} mov word ptr [ebp], ax
    {disp32} jmp engine_at_19c54
engine_at_19bcd:
    mov ebx, dword ptr [_xdimenscale]
    mov eax, edi
    mov ecx, dword ptr [esi + _yb1]
    imul ebx
    idiv ecx
    mov ebx, dword ptr [_xdimenscale]
    mov edi, eax
    mov ecx, dword ptr [esi + _yb2]
    mov eax, dword ptr [esp + 0x30]
    imul ebx
    idiv ecx
    mov edx, eax
    mov ebx, dword ptr [esp + 0x14]
    sub edx, edi
    inc ebx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    mov ecx, dword ptr [esp + 0x14]
    mov edx, dword ptr [_globalhoriz]
    mov ebx, dword ptr [esi + _xb1]
    shl edx, 0x10
    add ebx, ebx
    mov esi, eax
    add ebp, ebx
    add edx, edi
    mov eax, ebp
    inc ecx
    mov ebx, ecx
    shr ecx, 1
    test ecx, ecx
    je engine_at_19c4e
engine_at_19c2b:
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax], di
    add edx, esi
    mov edi, edx
    sar edi, 0x10
    mov word ptr [eax + 2], di
    add edx, esi
    add eax, 4
    dec ecx
    jne engine_at_19c2b
    {noimm8s} test ebx, 1
    je engine_at_19c54
engine_at_19c4e:
    sar edx, 0x10
    mov word ptr [eax], dx
engine_at_19c54:
    mov eax, dword ptr [esp + 0x38]
    {disp32} jmp engine_at_19109
ps_module_end:
