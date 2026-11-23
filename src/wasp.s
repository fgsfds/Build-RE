# Reconstructed wasp.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitWasps_:
    push edx
    xor edx, edx
    mov word ptr [_nWaspCount], dx
    pop edx
    ret
SetWaspVel_:
    push ebx
    push ecx
    push edx
    push esi
    cwde
    imul eax, eax, 0x2b
    mov cx, word ptr [eax + _sprite + 23]
    mov ebx, ecx
    mov dx, word ptr [_nVelShift]
    and bh, 7
    test dx, dx
    jl wasp_at_006e
    movsx edx, cx
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx esi, word ptr [edx*2 + _sintable]
    movsx edx, word ptr [_nVelShift]
    movsx ebx, bx
    mov cl, dl
    movsx ebx, word ptr [ebx*2 + _sintable]
    sar esi, cl
    sar ebx, cl
    mov word ptr [eax + _sprite + 25], si
    mov word ptr [eax + _sprite + 27], bx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
wasp_at_006e:
    movsx esi, cx
    neg edx
    movsx ebx, bx
    {noimm8s} add esi, 0x200
    mov cl, dl
    {noimm8s} and esi, 0x7ff
    mov dx, word ptr [ebx*2 + _sintable]
    add esi, esi
    shl edx, cl
    mov si, word ptr [esi + _sintable]
    mov word ptr [eax + _sprite + 27], dx
    shl esi, cl
    mov word ptr [eax + _sprite + 25], si
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BuildWasp_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    mov edi, edx
    mov ebp, ebx
    mov dword ptr [esp], ecx
    movsx eax, word ptr [_nWaspCount]
    cmp eax, 0x64
    jl wasp_at_00d1
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp wasp_at_032b
wasp_at_00d1:
    mov ax, word ptr [_nWaspCount]
    mov dword ptr [esp + 8], eax
    inc eax
    movsx edx, si
    mov word ptr [_nWaspCount], ax
    cmp edx, -2
    sete al
    xor ah, ah
    mov dword ptr [esp + 4], eax
    test si, si
    jl wasp_at_0113
    movsx eax, si
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 23]
    mov dword ptr [esp + 0x20], edx
    {noimm8s} mov edx, 0x6b
    call changespritestat_
    jmp wasp_at_0162
wasp_at_0113:
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov edx, 0x6b
    call insertsprite_
    mov esi, eax
    test ax, ax
    jl wasp_at_0131
    cwde
    {noimm8s} cmp eax, 0x1000
    jl wasp_at_0147
wasp_at_0131:
    {noimm8s} mov ecx, 0x98
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 12920
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 12927
    xor eax, eax
    call __assert_
wasp_at_0147:
    movsx edx, si
    imul edx, edx, 0x2b
    mov dword ptr [edx + _sprite], edi
    mov eax, dword ptr [esp]
    mov dword ptr [edx + _sprite + 4], ebp
    mov dword ptr [edx + _sprite + 8], eax
wasp_at_0162:
    movsx edx, si
    imul edx, edx, 0x2b
    mov byte ptr [edx + _sprite + 14], 0xf4
    {noimm8s} mov ebx, 0x101
    movsx eax, word ptr [edx + _sprite + 33]
    mov word ptr [edx + _sprite + 12], bx
    mov ebx, eax
    shl ebx, 3
    add ebx, eax
    mov al, byte ptr [eax + ebx*4 + _sector + 28]
    mov bl, 0x46
    mov byte ptr [edx + _sprite + 15], al
    mov ecx, dword ptr [esp + 4]
    mov byte ptr [edx + _sprite + 16], bl
    test cx, cx
    je wasp_at_01b7
    mov ch, 0x14
    mov byte ptr [edx + _sprite + 18], ch
    mov byte ptr [edx + _sprite + 17], ch
    jmp wasp_at_01c5
wasp_at_01b7:
    mov bh, 0x32
    mov byte ptr [edx + _sprite + 17], bh
    mov byte ptr [edx + _sprite + 18], bh
wasp_at_01c5:
    movsx edx, si
    imul edx, edx, 0x2b
    xor al, al
    mov byte ptr [edx + _sprite + 19], al
    {noimm8s} mov edi, 1
    mov byte ptr [edx + _sprite + 20], al
    mov word ptr [edx + _sprite + 21], di
    mov eax, dword ptr [esp + 0x20]
    mov word ptr [edx + _sprite + 23], ax
    xor eax, eax
    movsx ebx, word ptr [esp + 8]
    mov word ptr [edx + _sprite + 27], ax
    xor ecx, ecx
    mov word ptr [edx + _sprite + 25], ax
    shl ebx, 5
    mov word ptr [edx + _sprite + 29], ax
    call HeadRun_
    add eax, edi
    mov word ptr [edx + _sprite + 39], cx
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [edx + _sprite + 41], di
    call GrabTimeSlot_
    mov word ptr [ebx + _WaspList + 4], cx
    mov word ptr [ebx + _WaspList + 2], cx
    mov word ptr [ebx + _WaspList + 6], si
    {noimm8s} mov edx, 0x320
    mov word ptr [ebx + _WaspList + 10], di
    {noimm8s} mov eax, 0xa
    mov word ptr [ebx + _WaspList], dx
    mov edx, dword ptr [esp + 4]
    mov word ptr [ebx + _WaspList + 22], ax
    test dx, dx
    je wasp_at_029a
    mov ax, word ptr [ebx + _WaspList + 22]
    cwd
    {load} sub ax, dx
    sar ax, 1
    {noimm8s} mov word ptr [ebx + _WaspList + 12], 0x3c
    mov word ptr [ebx + _WaspList + 22], ax
    jmp wasp_at_02ab
wasp_at_029a:
    {noimm8s} mov eax, 5
    call RandomSize_
    mov word ptr [ebx + _WaspList + 12], ax
wasp_at_02ab:
    movsx ecx, word ptr [esp + 8]
    mov ebx, ecx
    {noimm8s} mov eax, 7
    shl ebx, 5
    xor edi, edi
    call RandomSize_
    mov word ptr [ebx + _WaspList + 14], di
    mov word ptr [ebx + _WaspList + 20], di
    mov word ptr [ebx + _WaspList + 18], di
    movsx edi, si
    imul esi, edi, 0x2b
    {noimm8s} add eax, 0x7f
    mov word ptr [ebx + _WaspList + 16], ax
    mov ax, word ptr [esi + _sprite + 37]
    {noimm8s} or ecx, 0x1e0000
    dec eax
    mov edx, ecx
    cwde
    call AddRunRec_
    mov edx, ecx
    mov word ptr [esi + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov dx, word ptr [_nCreaturesLeft]
    mov word ptr [ebx + _WaspList + 8], ax
    inc edx
    mov eax, edi
    mov word ptr [_nCreaturesLeft], dx
wasp_at_032b:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 8
wasp_dispatch_0334:
    .long wasp_at_04bd
wasp_dispatch_0338:
    .long wasp_at_0624
wasp_dispatch_033c:
    .long wasp_at_05b6
wasp_dispatch_0340:
    .long wasp_at_05aa
wasp_dispatch_0344:
    .long wasp_at_06ee
wasp_dispatch_0348:
    .long wasp_at_0747
wasp_dispatch_034c:
    .long wasp_at_0915
FuncWasp_:
    push ecx
    push esi
    push edi
    sub esp, 0x10
    mov esi, eax
    {noimm8s} mov dword ptr [esp + 4], 0xffffffff
    movsx edi, bx
    xor ecx, ecx
    mov di, word ptr [edi*8 + _RunData]
    mov dword ptr [esp], ecx
    movsx ecx, di
    shl ecx, 5
    mov ax, word ptr [ecx + _WaspList + 6]
    mov dword ptr [esp + 8], eax
    mov ax, word ptr [ecx + _WaspList + 4]
    mov dword ptr [esp + 0xc], eax
    mov eax, esi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x80000
    jb wasp_at_03c1
    {disp32} jbe wasp_at_080f
    {noimm8s} cmp eax, 0x90000
    {disp32} jb wasp_at_0901
    {disp32} jbe wasp_at_08ca
    {noimm8s} cmp eax, 0xa0000
    {disp32} je wasp_at_07e8
    {disp32} jmp wasp_at_0901
wasp_at_03c1:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne wasp_at_0901
    movsx edx, word ptr [esp + 0xc]
    mov ax, word ptr [_SeqOffsets + 44]
    add ax, word ptr [edx*4 + _ActionSeq]
    movsx esi, ax
    movsx edx, word ptr [ecx + _WaspList + 2]
    mov eax, esi
    call GetSeqPicnum2_
    mov ebx, eax
    movsx eax, word ptr [esp + 8]
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 21], bx
    mov edx, esi
    movsx ebx, word ptr [ecx + _WaspList + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + _WaspList + 2]
    inc eax
    mov dx, word ptr [esi*2 + _SeqSize]
    mov word ptr [ecx + _WaspList + 2], ax
    cmp ax, dx
    jl wasp_at_043b
    xor ebx, ebx
    mov word ptr [ecx + _WaspList + 2], bx
    {noimm8s} mov dword ptr [esp], 1
wasp_at_043b:
    movsx eax, di
    shl eax, 5
    cmp word ptr [eax + _WaspList], 0
    jle wasp_at_04a2
    mov ax, word ptr [eax + _WaspList + 10]
    mov dword ptr [esp + 4], eax
    cwde
    cmp eax, -1
    jle wasp_at_04a2
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    je wasp_at_048e
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je wasp_at_04a2
wasp_at_048e:
    movsx eax, di
    shl eax, 5
    {noimm8s} mov word ptr [eax + _WaspList + 10], 0xffff
    {disp32} jmp wasp_at_063e
wasp_at_04a2:
    cmp word ptr [esp + 0xc], 6
    {disp32} ja wasp_at_0915
    xor eax, eax
    mov ax, word ptr [esp + 0xc]
    jmp dword ptr cs:[eax*4 + wasp_dispatch_0334]
wasp_at_04bd:
    movsx ecx, word ptr [esp + 8]
    imul edx, ecx, 0x2b
    movsx ebx, di
    shl ebx, 5
    mov ax, word ptr [ebx + _WaspList + 14]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 4
    mov si, word ptr [ebx + _WaspList + 14]
    mov word ptr [edx + _sprite + 29], ax
    mov ax, word ptr [ebx + _WaspList + 16]
    add esi, eax
    mov word ptr [ebx + _WaspList + 14], si
    and byte ptr [ebx + _WaspList + 15], 7
    mov eax, ecx
    call MoveCreature_
    mov eax, dword ptr [esp + 4]
    test ax, ax
    jl wasp_at_057c
    mov si, word ptr [ebx + _WaspList + 12]
    dec esi
    mov word ptr [ebx + _WaspList + 12], si
    test si, si
    jg wasp_at_056d
    {noimm8s} mov eax, 1
    {noimm8s} mov edi, 0x5dc
    xor ecx, ecx
    mov word ptr [ebx + _WaspList + 4], ax
    mov word ptr [edx + _sprite + 29], cx
    mov word ptr [ebx + _WaspList + 2], cx
    {noimm8s} mov eax, 5
    mov word ptr [ebx + _WaspList + 18], di
    call RandomSize_
    {noimm8s} add eax, 0x3c
    mov word ptr [ebx + _WaspList + 12], ax
    {disp32} jmp wasp_at_0915
wasp_at_056d:
    movsx edx, ax
    mov eax, ecx
    call PlotCourseToSprite_
    {disp32} jmp wasp_at_0915
wasp_at_057c:
    and edi, 0x1f
    mov eax, dword ptr [_totalmoves]
    movsx edx, di
    and eax, 0x1f
    cmp edx, eax
    {disp32} jne wasp_at_0915
    {noimm8s} mov edx, 0x3c
    mov eax, ecx
    call FindPlayer_
    mov word ptr [ebx + _WaspList + 10], ax
    {disp32} jmp wasp_at_0915
wasp_at_05aa:
    cmp word ptr [esp], 0
    jne wasp_at_05c1
    {disp32} jmp wasp_at_0915
wasp_at_05b6:
    cmp word ptr [esp], 0
    {disp32} je wasp_at_0915
wasp_at_05c1:
    movsx ecx, di
    shl ecx, 5
    {noimm8s} mov word ptr [ecx + _WaspList + 4], 1
    movsx ebx, word ptr [esp + 8]
    imul ebx, ebx, 0x2b
    {noimm8s} mov eax, 9
    call RandomSize_
    add ah, 3
    add word ptr [ebx + _sprite + 23], ax
    mov dl, byte ptr [ebx + _sprite + 24]
    {noimm8s} mov edi, 0xbb8
    and dl, 7
    {noimm8s} mov eax, 6
    mov byte ptr [ebx + _sprite + 24], dl
    {noimm8s} mov edx, 0xffffffec
    call RandomSize_
    sub edx, eax
    mov word ptr [ecx + _WaspList + 18], di
    mov word ptr [ebx + _sprite + 29], dx
    {disp32} jmp wasp_at_0915
wasp_at_0624:
    movsx esi, di
    shl esi, 5
    mov ax, word ptr [esi + _WaspList + 12]
    dec eax
    mov word ptr [esi + _WaspList + 12], ax
    test ax, ax
    jg wasp_at_0663
wasp_at_063e:
    movsx edx, di
    xor ebx, ebx
    shl edx, 5
    {noimm8s} mov eax, 6
    mov word ptr [edx + _WaspList + 4], bx
    call RandomSize_
    mov word ptr [edx + _WaspList + 12], ax
    {disp32} jmp wasp_at_0915
wasp_at_0663:
    push 0x10
    movsx edx, word ptr [esp + 8]
    movsx edi, word ptr [esp + 0xc]
    movsx ebx, word ptr [esi + _WaspList + 18]
    xor ecx, ecx
    mov eax, edi
    call AngleChase_
    mov edx, eax
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb wasp_at_0915
    {disp32} jbe wasp_at_0915
    {noimm8s} cmp eax, 0xc000
    {disp32} jne wasp_at_0915
    and dh, 0x3f
    mov ebx, dword ptr [esp + 4]
    mov eax, edx
    cmp dx, bx
    {disp32} jne wasp_at_0915
    imul ebx, edi, 0x2b
    xor ecx, ecx
    cwde
    mov word ptr [ebx + _sprite + 27], cx
    mov edx, edi
    mov word ptr [ebx + _sprite + 25], cx
    movsx ebx, word ptr [esi + _WaspList + 22]
    {noimm8s} mov edi, 2
    call DamageEnemy_
    mov word ptr [esi + _WaspList + 4], di
    mov word ptr [esi + _WaspList + 2], cx
    {disp32} jmp wasp_at_0915
wasp_at_06ee:
    movsx ebx, word ptr [esp + 8]
    mov eax, ebx
    call MoveCreature_
    {noimm8s} and eax, 0x8000
    or ah, 0xc0
    test eax, eax
    {disp32} je wasp_at_0915
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 5
    {noimm8s} mov esi, 0x400
    movsx eax, di
    xor ecx, ecx
    shl eax, 5
    mov word ptr [ebx + _sprite + 27], cx
    mov word ptr [eax + _WaspList + 4], dx
    mov word ptr [ebx + _sprite + 25], cx
    mov word ptr [eax + _WaspList + 2], cx
    mov word ptr [ebx + _sprite + 29], si
    {disp32} jmp wasp_at_0915
wasp_at_0747:
    movsx eax, word ptr [esp + 8]
    imul ebx, eax, 0x2b
    movsx edx, word ptr [ebx + _sprite + 29]
    mov ecx, dword ptr [ebx + _sprite + 8]
    add ecx, edx
    movsx edx, word ptr [ebx + _sprite + 33]
    mov dword ptr [ebx + _sprite + 8], ecx
    mov ecx, edx
    shl ecx, 3
    add ecx, edx
    shl ecx, 2
    add ecx, edx
    mov esi, dword ptr [ebx + _sprite + 8]
    cmp esi, dword ptr [ecx + _sector + 16]
    {disp32} jl wasp_at_0915
    cmp dword ptr [edx*4 + _SectBelow], -1
    jle wasp_at_079f
    call BuildSplash_
    or byte ptr [ebx + _sprite + 13], 0x80
wasp_at_079f:
    movsx ebx, word ptr [esp + 8]
    imul ebx, ebx, 0x2b
    movsx ecx, di
    {noimm8s} mov edx, 6
    shl ecx, 5
    xor esi, esi
    movsx eax, word ptr [ecx + _WaspList + 8]
    mov word ptr [ebx + _sprite + 29], si
    mov word ptr [ecx + _WaspList + 4], dx
    mov word ptr [ebx + _sprite + 27], si
    mov word ptr [ecx + _WaspList + 2], si
    mov word ptr [ebx + _sprite + 25], si
    call SubRunRec_
    {disp32} jmp wasp_at_0915
wasp_at_07e8:
    movsx eax, word ptr [esp + 8]
    imul edx, eax, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    {disp32} je wasp_at_0915
    call CheckRadialDamage_
    mov edx, eax
wasp_at_080f:
    test edx, edx
    {disp32} je wasp_at_0915
    movsx ebx, di
    shl ebx, 5
    mov cx, word ptr [ebx + _WaspList]
    test cx, cx
    {disp32} jle wasp_at_0915
    mov esi, ecx
    sub esi, edx
    mov word ptr [ebx + _WaspList], si
    test si, si
    jle wasp_at_0869
    {noimm8s} mov eax, 4
    call RandomSize_
    test eax, eax
    {disp32} jne wasp_at_05c1
    {noimm8s} mov edx, 3
    xor ecx, ecx
    mov word ptr [ebx + _WaspList + 4], dx
    mov word ptr [ebx + _WaspList + 2], cx
    {disp32} jmp wasp_at_05c1
wasp_at_0869:
    movsx eax, word ptr [esp + 8]
    imul ecx, eax, 0x2b
    {noimm8s} mov edi, 4
    xor esi, esi
    mov word ptr [ebx + _WaspList + 4], di
    mov word ptr [_nVelShift], si
    mov word ptr [ebx + _WaspList + 2], si
    {noimm8s} mov edi, 0x200
    mov bx, word ptr [_nCreaturesLeft]
    mov dx, word ptr [ecx + _sprite + 23]
    dec ebx
    add dh, 4
    mov word ptr [ecx + _sprite + 12], si
    and dh, 7
    mov word ptr [_nCreaturesLeft], bx
    mov word ptr [ecx + _sprite + 23], dx
    call SetWaspVel_
    mov word ptr [ecx + _sprite + 29], di
    jmp wasp_at_0915
wasp_at_08ca:
    movsx eax, word ptr [esp + 0xc]
    mov dx, word ptr [_SeqOffsets + 44]
    movsx esi, si
    mov bx, word ptr [eax*4 + _ActionSeq]
    mov ax, word ptr [eax*4 + _ActionSeq + 2]
    add edx, ebx
    cwde
    movsx edx, dx
    movsx ebx, word ptr [ecx + _WaspList + 2]
    mov ecx, eax
    mov eax, esi
    call PlotSequence_
    jmp wasp_at_0915
wasp_at_0901:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 12952
    call DebugOut_
    add esp, 8
wasp_at_0915:
    add esp, 0x10
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
