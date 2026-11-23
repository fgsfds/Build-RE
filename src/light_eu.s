# Reconstructed light.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
MyLoadPalette_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 919
    call kopen4load_
    mov ecx, eax
    test eax, eax
    jne light_at_0029
    {noimm8s} push OFFSET FLAT:__nullarea + 931
    call printf_
    add esp, 4
    pop edx
    pop ecx
    pop ebx
    ret
light_at_0029:
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_kenpal
    call kread_
    mov eax, ecx
    call kclose_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    call SetOverscan_
    pop edx
    pop ecx
    pop ebx
    ret
LoadPaletteLookups_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov eax, dword ptr [_palookup]
    call _nfree_
    xor edx, edx
    xor ebx, ebx
    mov dword ptr [_palookup], edx
    {noimm8s} mov edx, 0x40
    mov dword ptr [esp], ebx
    mov word ptr [_numpalookups], dx
    jmp light_at_00ef
light_at_007b:
    movsx ebp, word ptr [esp]
    mov esi, ebp
    shl esi, 2
    {noimm8s} mov edx, 1
    mov eax, dword ptr [esi + _GradList]
    call kopen4load_
    mov edi, eax
    test eax, eax
    jne light_at_00b2
    mov ebx, dword ptr [esi + _GradList]
    push ebx
    {noimm8s} push OFFSET FLAT:__nullarea + 968
    call printf_
    add esp, 8
    xor eax, eax
    jmp light_at_00fd
light_at_00b2:
    push 0
    mov eax, ebp
    xor ecx, ecx
    push 0
    xor ebx, ebx
    xor edx, edx
    call makepalookup_
    {noimm8s} mov ebx, 0x4000
    mov eax, edi
    mov edx, dword ptr [esi + _palookup]
    call kread_
    mov eax, edi
    mov ecx, dword ptr [esp]
    call kclose_
    inc ecx
    mov eax, dword ptr [esi + _palookup]
    mov dword ptr [esp], ecx
    mov dword ptr [esi + _origpalookup], eax
light_at_00ef:
    movsx eax, word ptr [esp]
    cmp eax, 0xc
    jb light_at_007b
    {noimm8s} mov eax, 1
light_at_00fd:
    add esp, 4
light_at_0100:
    pop ebp
light_at_0101:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetGreenPal_:
    push edx
    xor eax, eax
light_at_010a:
    add eax, 4
    mov edx, dword ptr [_palookup + 24]
    mov dword ptr [eax + _waloff + 16380], edx
    cmp eax, 0x30
    jne light_at_010a
    mov eax, dword ptr [_origpalookup + 20]
    mov dword ptr [_palookup + 20], eax
    pop edx
    ret
RestoreGreenPal_:
    push edx
    xor eax, eax
light_at_012d:
    add eax, 4
    mov edx, dword ptr [eax + _screenpage]
    mov dword ptr [eax + _waloff + 16380], edx
    cmp eax, 0x30
    jne light_at_012d
    pop edx
    ret
WaitVBL_:
    {noimm8s} mov eax, 0x3da
    call inp_
    test al, 8
    je WaitVBL_
    ret
MySetPalette_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    call WaitVBL_
    {noimm8s} mov eax, 0x3c8
    xor edx, edx
    call outp_
    xor ecx, ecx
light_at_016a:
    xor edx, edx
    {noimm8s} mov eax, 0x3c9
    mov dl, byte ptr [ebx]
    inc ecx
    call outp_
    inc ebx
    {noimm8s} cmp ecx, 0x300
    jl light_at_016a
    pop edx
    pop ecx
    pop ebx
    ret
GetCurPal_:
    push ebx
    push edx
    mov ebx, eax
    test eax, eax
    jne light_at_0193
    {noimm8s} mov ebx, OFFSET FLAT:_curpal
light_at_0193:
    {noimm8s} mov eax, 0x3c7
    xor edx, edx
    call outp_
    xor edx, edx
    jmp light_at_01cb
light_at_01a3:
    {noimm8s} mov eax, 0x3c9
    call inp_
    mov byte ptr [ebx], al
    {noimm8s} mov eax, 0x3c9
    inc ebx
    call inp_
    mov byte ptr [ebx], al
    {noimm8s} mov eax, 0x3c9
    inc ebx
    inc edx
    call inp_
    mov byte ptr [ebx], al
    inc ebx
light_at_01cb:
    movsx eax, dx
    {noimm8s} cmp eax, 0x100
    jl light_at_01a3
    pop edx
    pop ebx
    ret
GrabPalette_:
    push ebx
    push edx
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_kenpal
    call SetOverscan_
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call memcpy_
    {noimm8s} mov eax, OFFSET FLAT:_kenpal
    xor edx, edx
    call MySetPalette_
    mov word ptr [_nPalDiff], dx
    mov word ptr [_nPalDelay], dx
    xor edx, edx
    mov dword ptr [_btint], edx
    mov dword ptr [_gtint], edx
    mov dword ptr [_rtint], edx
    pop edx
    pop ebx
    ret
BlackOut_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    xor edx, edx
    call memset_
light_at_023c:
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    pop edx
    pop ebx
    ret
RestorePalette_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x300
    {noimm8s} mov edx, OFFSET FLAT:_kenpal
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call memcpy_
    jmp light_at_023c
WaitTicks_:
    push edx
    mov edx, eax
    cmp dword ptr [_htimer], 0
    jne light_at_027c
light_at_026d:
    mov eax, edx
    dec edx
    test ax, ax
    jle light_at_028b
    call WaitVBL_
    jmp light_at_026d
light_at_027c:
    cwde
    add eax, dword ptr [_totalclock]
light_at_0283:
    cmp eax, dword ptr [_totalclock]
    jg light_at_0283
light_at_028b:
    pop edx
    ret
DoFadeToRed_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    xor edx, edx
light_at_0297:
    inc eax
    mov bl, byte ptr [eax]
    test bl, bl
    jbe light_at_02a4
    mov bh, bl
    dec bh
    mov byte ptr [eax], bh
light_at_02a4:
    inc eax
    mov cl, byte ptr [eax]
    test cl, cl
    jbe light_at_02b1
    mov ch, cl
    dec ch
    mov byte ptr [eax], ch
light_at_02b1:
    inc edx
    inc eax
    {noimm8s} cmp edx, 0x100
    jl light_at_0297
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    pop edx
    pop ecx
    pop ebx
    ret
FadeToWhite_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edi, 0x40
light_at_02d3:
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    xor ebx, ebx
    xor esi, esi
light_at_02dc:
    xor edx, edx
    jmp light_at_02f0
light_at_02e0:
    xor ecx, ecx
    mov cl, byte ptr [eax]
    cmp ecx, 0x3f
    jge light_at_02ee
    inc cl
    inc ebx
    mov byte ptr [eax], cl
light_at_02ee:
    inc eax
    inc edx
light_at_02f0:
    movsx ecx, dx
    cmp ecx, 3
    jl light_at_02e0
    inc esi
    {noimm8s} cmp esi, 0x100
    jl light_at_02dc
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    {noimm8s} mov eax, 2
    call WaitTicks_
    test bx, bx
    {disp32} je light_at_0101
    dec edi
    test di, di
    jg light_at_02d3
    {disp32} jmp light_at_0101
FadeOut_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    {noimm8s} mov esi, 0x40
    test ax, ax
    je light_at_033f
    call StartfadeCDaudio_
light_at_033f:
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    xor ebx, ebx
    xor edx, edx
light_at_0348:
    mov cl, byte ptr [eax]
    test cl, cl
    jbe light_at_0355
    mov ch, cl
    dec ch
    inc ebx
    mov byte ptr [eax], ch
light_at_0355:
    inc edx
    inc eax
    {noimm8s} cmp edx, 0x300
    jl light_at_0348
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    {noimm8s} mov eax, 2
    call WaitTicks_
    test bx, bx
    je light_at_0388
    dec esi
    test di, di
    je light_at_0383
    call StepFadeCDaudio_
light_at_0383:
    test si, si
    jg light_at_033f
light_at_0388:
    test di, di
    je light_at_0396
light_at_038d:
    call StepFadeCDaudio_
    test eax, eax
    jne light_at_038d
light_at_0396:
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    {disp32} jmp light_at_0101
StartFadeIn_:
    push ebx
    push edx
    {noimm8s} mov edx, OFFSET FLAT:_kenpal
    {noimm8s} mov ebx, OFFSET FLAT:_curpal
    mov dword ptr [_fadedestpal], edx
    mov dword ptr [_fadecurpal], ebx
    pop edx
    pop ebx
    ret
DoFadeIn_:
    push ebx
    push ecx
    push edx
    push esi
    mov edx, dword ptr [_fadedestpal]
    mov eax, dword ptr [_fadecurpal]
    xor ebx, ebx
    xor esi, esi
light_at_03d5:
    mov cl, byte ptr [eax]
    mov ch, byte ptr [edx]
    inc ebx
    cmp cl, ch
    jae light_at_03e6
    mov ch, cl
    inc ch
    mov byte ptr [eax], ch
    jmp light_at_03ef
light_at_03e6:
    jbe light_at_03ee
    dec cl
    mov byte ptr [eax], cl
    jmp light_at_03ef
light_at_03ee:
    dec ebx
light_at_03ef:
    inc eax
    inc esi
    inc edx
    {noimm8s} cmp esi, 0x300
    jl light_at_03d5
    mov eax, dword ptr [_fadecurpal]
    call MySetPalette_
    mov eax, ebx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FadeIn_:
    push edx
    call StartFadeIn_
light_at_0411:
    call DoFadeIn_
    mov edx, eax
    {noimm8s} mov eax, 2
    call WaitTicks_
    test dx, dx
    jne light_at_0411
    pop edx
    ret
FixPalette_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    cmp word ptr [_nPalDiff], 0
    {disp32} je light_at_0100
    mov bx, word ptr [_nPalDelay]
    test bx, bx
    jle light_at_0458
    mov esi, ebx
    dec esi
    mov word ptr [_nPalDelay], si
    {disp32} jmp light_at_0100
light_at_0458:
    {noimm8s} mov ecx, 5
    {noimm8s} mov edx, OFFSET FLAT:_kenpal
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    xor ebx, ebx
    mov word ptr [_nPalDelay], cx
light_at_0470:
    xor ecx, ecx
    movzx si, byte ptr [eax]
    mov cl, byte ptr [edx]
    sub esi, ecx
    mov ecx, esi
    test si, si
    jle light_at_0492
    movsx ecx, si
    cmp ecx, 5
    jle light_at_048e
    sub byte ptr [eax], 5
    jmp light_at_0492
light_at_048e:
    mov cl, byte ptr [edx]
    mov byte ptr [eax], cl
light_at_0492:
    inc edx
    inc ebx
    inc eax
    {noimm8s} cmp ebx, 0x300
    jl light_at_0470
    mov di, word ptr [_nPalDiff]
    mov edx, dword ptr [_gtint]
    mov ebx, dword ptr [_rtint]
    sub edi, 5
    sub edx, 5
    sub ebx, 5
    mov word ptr [_nPalDiff], di
    mov dword ptr [_gtint], edx
    mov dword ptr [_rtint], ebx
    test edx, edx
    jge light_at_04d8
    xor esi, esi
    mov dword ptr [_gtint], esi
light_at_04d8:
    cmp dword ptr [_rtint], 0
    jge light_at_04e9
    xor ebp, ebp
    mov dword ptr [_rtint], ebp
light_at_04e9:
    cmp word ptr [_nPalDiff], 0
    jge light_at_04fc
    xor edx, edx
    mov word ptr [_nPalDiff], dx
light_at_04fc:
    {noimm8s} mov eax, OFFSET FLAT:_curpal
    call MySetPalette_
    {disp32} jmp light_at_0100
TintPalette_:
    push ecx
    sub esp, 4
    push eax
    mov ecx, edx
    mov dword ptr [esp + 4], ebx
    cmp word ptr [_bCamera], 0
    {disp32} jne light_at_064f
    cmp eax, 0x3f
    jle light_at_0532
    {noimm8s} mov dword ptr [esp], 0x3f
    jmp light_at_0542
light_at_0532:
    test eax, eax
    je light_at_0542
    cmp eax, 5
    jge light_at_0542
    {noimm8s} mov dword ptr [esp], 5
light_at_0542:
    cmp ecx, 0x3f
    jle light_at_054e
    {noimm8s} mov ecx, 0x3f
    jmp light_at_055c
light_at_054e:
    test ecx, ecx
    je light_at_055c
    cmp ecx, 5
    jge light_at_055c
    {noimm8s} mov ecx, 5
light_at_055c:
    mov eax, dword ptr [esp + 4]
    cmp eax, 0x3f
    jle light_at_056f
    {noimm8s} mov dword ptr [esp + 4], 0x3f
    jmp light_at_0580
light_at_056f:
    test eax, eax
    je light_at_0580
    cmp eax, 5
    jge light_at_0580
    {noimm8s} mov dword ptr [esp + 4], 5
light_at_0580:
    test ecx, ecx
    je light_at_0591
    cmp dword ptr [_gtint], 8
    {disp32} jg light_at_064f
light_at_0591:
    mov eax, dword ptr [_gtint]
    add eax, ecx
    mov edx, dword ptr [esp]
    mov dword ptr [_gtint], eax
    test edx, edx
    je light_at_05b1
    cmp dword ptr [_rtint], 0x40
    {disp32} jg light_at_064f
light_at_05b1:
    mov eax, dword ptr [esp]
    add dword ptr [_rtint], eax
    test eax, eax
    jns light_at_05c0
    neg eax
light_at_05c0:
    mov ebx, eax
    mov eax, ecx
    {noimm8s} mov edx, OFFSET FLAT:_curpal
    test eax, eax
    jns light_at_05cf
    neg eax
light_at_05cf:
    cmp ebx, eax
    jle light_at_05d8
    mov eax, dword ptr [esp]
    jmp light_at_05da
light_at_05d8:
    mov eax, ecx
light_at_05da:
    test eax, eax
    jns light_at_05e0
    neg eax
light_at_05e0:
    mov ebx, eax
    mov eax, dword ptr [esp + 4]
    movsx ebx, bx
    test eax, eax
    jns light_at_05ef
    neg eax
light_at_05ef:
    cmp ebx, eax
    jle light_at_05f7
    mov eax, ebx
    jmp light_at_0601
light_at_05f7:
    mov eax, dword ptr [esp + 4]
    test eax, eax
    jns light_at_0601
    neg eax
light_at_0601:
    add word ptr [_nPalDiff], ax
    xor eax, eax
light_at_060a:
    mov bl, byte ptr [esp]
    add byte ptr [edx], bl
    xor ebx, ebx
    mov bl, byte ptr [edx]
    cmp ebx, 0x3f
    jle light_at_061b
    mov byte ptr [edx], 0x3f
light_at_061b:
    inc edx
    add byte ptr [edx], cl
    xor ebx, ebx
    mov bl, byte ptr [edx]
    cmp ebx, 0x3f
    jle light_at_062a
    mov byte ptr [edx], 0x3f
light_at_062a:
    inc edx
    mov bl, byte ptr [esp + 4]
    add byte ptr [edx], bl
    xor ebx, ebx
    mov bl, byte ptr [edx]
    cmp ebx, 0x3f
    jle light_at_063d
    mov byte ptr [edx], 0x3f
light_at_063d:
    inc eax
    inc edx
    {noimm8s} cmp eax, 0x100
    jl light_at_060a
    xor ecx, ecx
    mov word ptr [_nPalDelay], cx
light_at_064f:
    add esp, 8
    pop ecx
    ret
DoOverscanSet_:
    push ebx
    push edx
    sub esp, 0x1c
    mov ah, 1
    mov dl, 0x10
    mov ebx, esp
    mov byte ptr [esp], ah
    mov byte ptr [esp + 1], dl
    mov byte ptr [esp + 5], al
    mov edx, esp
    {noimm8s} mov eax, 0x10
    call int386_
    add esp, 0x1c
    pop edx
    pop ebx
    ret
SetWhiteOverscan_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    xor edi, edi
    xor edx, edx
    xor esi, esi
    mov dword ptr [esp], edx
light_at_068d:
    xor edx, edx
    xor ebx, ebx
    jmp light_at_069b
light_at_0693:
    xor ecx, ecx
    inc edx
    mov cl, byte ptr [eax]
    inc eax
    add ebx, ecx
light_at_069b:
    movsx ecx, dx
    cmp ecx, 3
    jl light_at_0693
    cmp ebx, edi
    jbe light_at_06ac
    mov edi, ebx
    mov dword ptr [esp], esi
light_at_06ac:
    inc esi
    {noimm8s} cmp esi, 0x100
    jb light_at_068d
    movsx eax, word ptr [esp]
    call DoOverscanSet_
    add esp, 4
    {disp32} jmp light_at_0101
SetOverscan_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov edi, 0x3e8
    xor edx, edx
    xor esi, esi
    mov word ptr [_overscanindex], dx
light_at_06db:
    xor edx, edx
    xor ebx, ebx
    jmp light_at_06e9
light_at_06e1:
    xor ecx, ecx
    inc edx
    mov cl, byte ptr [eax]
    inc eax
    add ebx, ecx
light_at_06e9:
    movsx ecx, dx
    cmp ecx, 3
    jl light_at_06e1
    cmp ebx, edi
    jae light_at_06fe
    mov edi, ebx
    mov word ptr [_overscanindex], si
light_at_06fe:
    inc esi
    {noimm8s} cmp esi, 0x100
    jb light_at_06db
    movsx eax, word ptr [_overscanindex]
    call DoOverscanSet_
    {disp32} jmp light_at_0101
ps_module_end:
