# Reconstructed move.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
lsqrt_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    lea ebx, [edx - 0x40000000]
    xor eax, eax
    test ebx, ebx
    jl move_at_0018
    {noimm8s} mov eax, 0x8000
    mov edx, ebx
move_at_0018:
    mov ebx, eax
    shl ebx, 0xf
    mov ecx, edx
    {noimm8s} add ebx, 0x10000000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0034
    mov edx, ecx
    {noimm8s} add eax, 0x4000
move_at_0034:
    mov ebx, eax
    shl ebx, 0xe
    mov ecx, edx
    {noimm8s} add ebx, 0x4000000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0050
    mov edx, ecx
    {noimm8s} add eax, 0x2000
move_at_0050:
    mov ebx, eax
    shl ebx, 0xd
    mov ecx, edx
    {noimm8s} add ebx, 0x1000000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_006c
    mov edx, ecx
    {noimm8s} add eax, 0x1000
move_at_006c:
    mov ebx, eax
    shl ebx, 0xc
    mov ecx, edx
    {noimm8s} add ebx, 0x400000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0088
    mov edx, ecx
    {noimm8s} add eax, 0x800
move_at_0088:
    mov ebx, eax
    shl ebx, 0xb
    mov ecx, edx
    {noimm8s} add ebx, 0x100000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_00a4
    mov edx, ecx
    {noimm8s} add eax, 0x400
move_at_00a4:
    mov ebx, eax
    shl ebx, 0xa
    mov ecx, edx
    {noimm8s} add ebx, 0x40000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_00c0
    mov edx, ecx
    {noimm8s} add eax, 0x200
move_at_00c0:
    mov ebx, eax
    shl ebx, 9
    mov ecx, edx
    {noimm8s} add ebx, 0x10000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_00dc
    mov edx, ecx
    {noimm8s} add eax, 0x100
move_at_00dc:
    mov ebx, eax
    shl ebx, 8
    mov ecx, edx
    {noimm8s} add ebx, 0x4000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_00f8
    mov edx, ecx
    {noimm8s} add eax, 0x80
move_at_00f8:
    mov ebx, eax
    shl ebx, 7
    mov ecx, edx
    {noimm8s} add ebx, 0x1000
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0112
    mov edx, ecx
    add eax, 0x40
move_at_0112:
    mov ebx, eax
    shl ebx, 6
    mov ecx, edx
    {noimm8s} add ebx, 0x400
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_012c
    mov edx, ecx
    add eax, 0x20
move_at_012c:
    mov ebx, eax
    shl ebx, 5
    mov ecx, edx
    {noimm8s} add ebx, 0x100
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0146
    mov edx, ecx
    add eax, 0x10
move_at_0146:
    mov ebx, eax
    shl ebx, 4
    mov ecx, edx
    add ebx, 0x40
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_015d
    mov edx, ecx
    add eax, 8
move_at_015d:
    mov ebx, eax
    shl ebx, 3
    mov ecx, edx
    add ebx, 0x10
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_0174
    mov edx, ecx
    add eax, 4
move_at_0174:
    mov ebx, eax
    shl ebx, 2
    mov ecx, edx
    add ebx, 4
    sub ecx, ebx
    mov ebx, ecx
    test ecx, ecx
    jl move_at_018b
    mov edx, ecx
    add eax, 2
move_at_018b:
    lea ebx, [eax + eax + 1]
    sub edx, ebx
    test edx, edx
    jl move_at_0196
    inc eax
move_at_0196:
    pop edx
    pop ecx
    pop ebx
    ret
MoveThings_:
    push edx
    call UndoFlashes_
    call DoLights_
    mov dx, word ptr [_nFreeze]
    test dx, dx
    jne move_at_01bd
    call ExecObjects_
    call CleanRunRecs_
    jmp move_at_01cf
move_at_01bd:
    movsx eax, dx
    cmp eax, 1
    je move_at_01ca
    cmp eax, 2
    jne move_at_01cf
move_at_01ca:
    call DoSpiritHead_
move_at_01cf:
    call MoveStatus_
    call DoBubbleMachines_
    call DoDrips_
    call DoMovingSects_
    call DoRegenerates_
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jne move_at_0229
    call DoFinale_
    {noimm8s} cmp dword ptr [_lCountDown], 0x708
    jge move_at_0229
    movsx eax, word ptr [_nDronePitch]
    {noimm8s} cmp eax, 0x960
    jge move_at_0229
    cmp dword ptr [_lFinaleStart], 0
    jne move_at_0229
    add word ptr [_nDronePitch], 0x40
    call BendAmbientSound_
move_at_0229:
    xor eax, eax
    pop edx
    ret
ResetMoveFifo_:
    push edx
    mov eax, dword ptr [_totalclock]
    xor edx, edx
    mov dword ptr [_localclock], eax
    mov dword ptr [_movefifoend], edx
    mov dword ptr [_movefifopos], edx
    pop edx
    ret
clipwall_:
    push esi
    push edi
    push ebp
    push eax
    mov edi, edx
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edx, eax
    movsx eax, bx
    shl eax, 5
    mov ebx, dword ptr [eax + _wall]
    mov ecx, dword ptr [eax + _wall + 4]
    movsx eax, word ptr [eax + _wall + 8]
    shl eax, 5
    mov esi, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    cmp ebx, esi
    jle move_at_028d
    mov ebp, ebx
    mov ebx, esi
    mov esi, ebp
move_at_028d:
    cmp ecx, eax
    jle move_at_0297
    mov ebp, ecx
    mov ecx, eax
    mov eax, ebp
move_at_0297:
    mov ebp, dword ptr [esp]
    add ebp, edx
    cmp ebx, ebp
    jg move_at_02bd
    mov ebx, dword ptr [esp]
    sub ebx, edx
    cmp ebx, esi
    jg move_at_02bd
    lea ebx, [edi + edx]
    cmp ebx, ecx
    jl move_at_02bd
    sub edi, edx
    cmp edi, eax
    jg move_at_02bd
    {noimm8s} mov eax, 1
    jmp move_at_02bf
move_at_02bd:
    xor eax, eax
move_at_02bf:
    test eax, eax
    setne al
    xor ah, ah
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
BuildNear_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    mov ebp, edx
    mov dword ptr [esp + 4], ebx
    mov word ptr [_NearSector], cx
    xor edx, edx
    {noimm8s} mov ecx, 1
    mov word ptr [_NearCount], dx
    mov dword ptr [esp + 8], edx
    mov word ptr [_NearCount], cx
move_at_02fa:
    mov eax, dword ptr [esp + 8]
    cmp ax, word ptr [_NearCount]
    {disp32} jge move_at_03bc
    cwde
    movsx eax, word ptr [eax*2 + _NearSector]
    imul eax, eax, 0x25
    mov si, word ptr [eax + _sector]
    mov ax, word ptr [eax + _sector + 2]
    mov dword ptr [esp + 0xc], eax
move_at_0329:
    mov edi, dword ptr [esp + 0xc]
    dec edi
    mov dword ptr [esp + 0xc], edi
    test di, di
    {disp32} jl move_at_03b3
    movsx ebx, si
    shl ebx, 5
    mov bx, word ptr [ebx + _wall + 10]
    test bx, bx
    jl move_at_03ad
    mov cx, word ptr [_NearCount]
    xor eax, eax
    jmp move_at_0366
move_at_0358:
    movsx edx, ax
    cmp bx, word ptr [edx*2 + _NearSector]
    je move_at_036b
    inc eax
move_at_0366:
    cmp ax, cx
    jl move_at_0358
move_at_036b:
    cmp ax, word ptr [_NearCount]
    jl move_at_03ad
    mov ecx, dword ptr [esp + 4]
    mov eax, dword ptr [esp]
    movsx edi, si
    mov edx, ebp
    mov ebx, edi
    call clipinsidebox_
    test eax, eax
    je move_at_03ad
    mov ax, word ptr [_NearCount]
    shl edi, 5
    movsx edx, ax
    mov bx, word ptr [edi + _wall + 10]
    inc eax
    mov word ptr [edx*2 + _NearSector], bx
    mov word ptr [_NearCount], ax
move_at_03ad:
    inc esi
    {disp32} jmp move_at_0329
move_at_03b3:
    inc dword ptr [esp + 8]
    {disp32} jmp move_at_02fa
move_at_03bc:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    ret
BelowNear_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    movsx ebp, ax
    imul ebp, ebp, 0x2b
    {noimm8s} add ebp, OFFSET FLAT:_sprite
    mov ax, word ptr [ebp + 0x21]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [ebp + 8]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [_lohit]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0xc000
    jne move_at_0415
    mov edi, dword ptr [_lohit]
    {noimm8s} and edi, 0x3fff
    imul edi, edi, 0x2b
    mov dword ptr [esp], eax
    mov edi, dword ptr [edi + _sprite + 8]
    {disp32} jmp move_at_04a0
move_at_0415:
    movsx ecx, word ptr [esp + 8]
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov ebx, dword ptr [ecx*4 + _SectDepth]
    mov edi, dword ptr [ecx + eax*4 + _sector + 16]
    {noimm8s} mov ecx, 0x20000
    add edi, ebx
    mov bx, word ptr [_NearCount]
    mov dword ptr [esp], ecx
    test bx, bx
    jle move_at_04a0
    xor ebx, ebx
    jmp move_at_0497
move_at_0449:
    movsx eax, bx
    mov ax, word ptr [eax*2 + _NearSector]
move_at_0454:
    test ax, ax
    jl move_at_0466
    mov edx, eax
    cwde
    mov ax, word ptr [eax*4 + _SectBelow]
    jmp move_at_0454
move_at_0466:
    movsx eax, dx
    imul esi, eax, 0x25
    mov ecx, eax
    shl ecx, 2
    mov eax, dword ptr [esi + _sector + 16]
    add eax, dword ptr [ecx + _SectDepth]
    mov esi, dword ptr [esp + 4]
    mov ecx, eax
    sub eax, esi
    test eax, eax
    jge move_at_0496
    {noimm8s} cmp eax, 0xffffec00
    jl move_at_0496
    mov edi, ecx
    mov dword ptr [esp + 8], edx
move_at_0496:
    inc ebx
move_at_0497:
    cmp bx, word ptr [_NearCount]
    jl move_at_0449
move_at_04a0:
    cmp edi, dword ptr [ebp + 8]
    jge move_at_04c6
    mov eax, dword ptr [esp + 8]
    mov dword ptr [ebp + 8], edi
    mov word ptr [_overridesect], ax
    {noimm8s} mov esi, 1
    {noimm8s} mov word ptr [ebp + 0x1d], 0
    mov word ptr [_bTouchFloor], si
    jmp move_at_04cb
move_at_04c6:
    xor edx, edx
    mov dword ptr [esp], edx
move_at_04cb:
    mov eax, dword ptr [esp]
    add esp, 0xc
move_at_04d1:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
AboveNear_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    cwde
    imul eax, eax, 0x2b
    movsx ecx, word ptr [eax + _sprite + 33]
    mov esi, dword ptr [eax + _sprite + 8]
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov bx, word ptr [_NearCount]
    mov ecx, dword ptr [ecx + eax*4 + _sector + 12]
    test bx, bx
    jle move_at_0559
    xor ebx, ebx
    jmp move_at_0550
move_at_050c:
    movsx eax, bx
    mov ax, word ptr [eax*2 + _NearSector]
move_at_0517:
    test ax, ax
    jl move_at_0529
    mov edx, eax
    cwde
    mov ax, word ptr [eax*4 + _SectAbove]
    jmp move_at_0517
move_at_0529:
    movsx eax, bx
    {noimm8s} cmp dword ptr [eax*4 + _NearFar], 0x7f8
    jge move_at_054f
    movsx eax, dx
    imul eax, eax, 0x25
    mov ebp, dword ptr [eax + _sector + 12]
    cmp esi, ebp
    jl move_at_054f
    cmp ecx, ebp
    jge move_at_054f
    mov ecx, ebp
move_at_054f:
    inc ebx
move_at_0550:
    cmp bx, word ptr [_NearCount]
    jl move_at_050c
move_at_0559:
    mov eax, ecx
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
movespritez_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    push eax
    push edx
    push ebx
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov esi, OFFSET FLAT:_sprite
    add esi, eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x1c], eax
    mov word ptr [_overridesect], ax
    mov edi, eax
    mov ax, word ptr [esi + 0xc]
    mov dword ptr [esp + 0x18], eax
    and al, 0xfe
    movsx ebx, word ptr [esi + 0x21]
    mov word ptr [esi + 0xc], ax
    mov bx, word ptr [ebx*2 + _SectFlag]
    mov eax, ebx
    xor al, bl
    and ah, 0x20
    xor edx, edx
    cwde
    mov dword ptr [esp + 0x14], edx
    test eax, eax
    je move_at_05b5
    sar dword ptr [esp + 4], 1
move_at_05b5:
    mov eax, dword ptr [esi + 8]
    movsx edx, word ptr [esp + 0x1c]
    mov dword ptr [esp + 0xc], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [eax + _sector + 16]
    mov ebp, dword ptr [esp + 0xc]
    mov dword ptr [esp + 0x10], edx
    mov edx, dword ptr [esp + 4]
    xor bl, bl
    add ebp, edx
    mov edx, dword ptr [esp]
    mov eax, dword ptr [eax + _sector + 12]
    sar edx, 1
    and bh, 0x20
    add eax, edx
    movsx edx, bx
    test edx, edx
    je move_at_0600
    cmp ebp, eax
    jge move_at_0600
    mov ebp, eax
move_at_0600:
    movsx edx, word ptr [esi + 0x21]
    imul eax, edx, 0x25
    cmp ebp, dword ptr [eax + _sector + 16]
    jle move_at_0633
    mov eax, edx
    shl eax, 2
    cmp dword ptr [eax + _SectBelow], 0
    jl move_at_0633
    mov di, word ptr [eax + _SectBelow]
    movsx eax, word ptr [esp + 8]
    movsx edx, di
    call mychangespritesect_
    jmp move_at_0600
move_at_0633:
    cmp di, word ptr [esp + 0x1c]
    je move_at_069e
    movsx eax, di
    mov dword ptr [esi + 8], ebp
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    {disp32} je move_at_06cf
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    mov edx, dword ptr [esp + 8]
    cmp dx, word ptr [eax + _PlayerList + 6]
    jne move_at_067f
    xor eax, eax
    movsx edx, word ptr [esp + 8]
    mov ax, word ptr [_StaticSound + 4]
    call D3PlayFX_
move_at_067f:
    movsx eax, word ptr [esp + 8]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    cmp edx, 0x6b
    jg move_at_06cf
    xor ecx, ecx
    mov word ptr [eax + _sprite + 39], cx
    jmp move_at_06cf
move_at_069e:
    movsx eax, word ptr [esi + 0x21]
    imul edx, eax, 0x25
    cmp ebp, dword ptr [edx + _sector + 12]
    jge move_at_06cf
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], 0
    jl move_at_06cf
    mov di, word ptr [eax + _SectAbove]
    movsx eax, word ptr [esp + 8]
    movsx edx, di
    call mychangespritesect_
    jmp move_at_069e
move_at_06cf:
    push 0
    {noimm8s} push 0x80
    {noimm8s} push OFFSET FLAT:_lohit
    {noimm8s} push OFFSET FLAT:_sprfloor
    movsx ecx, word ptr [esi + 0x21]
    {noimm8s} push OFFSET FLAT:_hihit
    mov ebx, dword ptr [esi + 8]
    mov edx, dword ptr [esi + 4]
    {noimm8s} push OFFSET FLAT:_sprceiling
    mov eax, dword ptr [esi]
    {noimm8s} sub ebx, 0x100
    call getzrange_
    mov edx, dword ptr [_lohit]
    mov ecx, dword ptr [_sprfloor]
    {noimm8s} and edx, 0xc000
    mov eax, dword ptr [_sprceiling]
    {noimm8s} cmp edx, 0xc000
    je move_at_072b
    movsx edx, word ptr [esi + 0x21]
    add ecx, dword ptr [edx*4 + _SectDepth]
move_at_072b:
    cmp ebp, ecx
    {disp32} jle move_at_085b
    cmp dword ptr [esp + 4], 0
    {disp32} jle move_at_0854
    {noimm8s} mov word ptr [_bTouchFloor], 1
    mov eax, dword ptr [_lohit]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0xc000
    {disp32} jne move_at_07ee
    mov dx, word ptr [_lohit]
    movsx eax, word ptr [esi + 0x23]
    and dh, 0x3f
    cmp eax, 0x64
    jne move_at_07b7
    movsx ebp, dx
    imul eax, ebp, 0x2b
    mov bx, word ptr [eax + _sprite + 35]
    test bx, bx
    je move_at_07b7
    movsx eax, bx
    cmp eax, 0x64
    jge move_at_07b7
    mov eax, dword ptr [esp + 4]
    sar eax, 9
    test ax, ax
    je move_at_07a6
    add eax, eax
    movsx edx, word ptr [esp + 8]
    movsx ebx, ax
    mov eax, ebp
    call DamageEnemy_
move_at_07a6:
    mov eax, dword ptr [esp + 4]
    mov ebx, eax
    neg ebx
    mov word ptr [esi + 0x1d], bx
    {disp32} jmp move_at_0854
move_at_07b7:
    movsx eax, dx
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 35]
    test dx, dx
    je move_at_07d3
    movsx eax, dx
    {noimm8s} cmp eax, 0xc7
    jle move_at_07dd
move_at_07d3:
    or byte ptr [esp + 0x16], 2
    {disp32} jmp move_at_084e
move_at_07dd:
    mov ebp, dword ptr [esp + 0x14]
    mov eax, dword ptr [_lohit]
    or ebp, eax
    mov dword ptr [esp + 0x14], ebp
    jmp move_at_084e
move_at_07ee:
    movsx eax, word ptr [esi + 0x21]
    cmp dword ptr [eax*4 + _SectBelow], -1
    jne move_at_0854
    or byte ptr [esp + 0x16], 2
    mov dx, word ptr [eax*2 + _SectDamage]
    test dx, dx
    je move_at_084e
    movsx eax, word ptr [esi + 0x27]
    cmp eax, 0xf
    jge move_at_0827
    movsx eax, word ptr [esp + 8]
    call IgniteSprite_
    {noimm8s} mov word ptr [esi + 0x27], 0x14
move_at_0827:
    sar dx, 2
    movsx eax, dx
    mov edx, eax
    sar edx, 2
    sub eax, edx
    mov edx, eax
    test ax, ax
    je move_at_084e
    {noimm8s} mov edx, 0xffffffff
    movsx ebx, ax
    movsx eax, word ptr [esp + 8]
    call DamageEnemy_
move_at_084e:
    {noimm8s} mov word ptr [esi + 0x1d], 0
move_at_0854:
    mov ebp, ecx
    mov dword ptr [esi + 8], ecx
    jmp move_at_0898
move_at_085b:
    mov ecx, dword ptr [esp]
    mov edx, ebp
    sub edx, ecx
    cmp edx, eax
    jge move_at_0898
    mov edx, dword ptr [_hihit]
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0xc000
    je move_at_0888
    movsx edx, word ptr [esi + 0x21]
    cmp dword ptr [edx*4 + _SectAbove], -1
    jne move_at_0898
move_at_0888:
    mov dl, byte ptr [esp + 0x16]
    mov ebp, dword ptr [esp]
    or dl, 1
    add ebp, eax
    mov byte ptr [esp + 0x16], dl
move_at_0898:
    mov eax, dword ptr [esp + 0xc]
    mov edx, dword ptr [esp + 0x10]
    cmp eax, edx
    jg move_at_08e4
    cmp ebp, edx
    jle move_at_08e4
    movsx eax, word ptr [esp + 0x1c]
    cmp dword ptr [eax*4 + _SectDepth], 0
    jne move_at_08d5
    cmp di, word ptr [esp + 0x1c]
    je move_at_08e4
    movsx eax, di
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    je move_at_08e4
move_at_08d5:
    movsx edx, word ptr [esp + 0x1c]
    movsx eax, word ptr [esp + 8]
    call BuildSplash_
move_at_08e4:
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [esi + 0xc], ax
    movsx eax, word ptr [esi + 0x23]
    mov dword ptr [esi + 8], ebp
    cmp eax, 0x64
    jne move_at_092d
    mov eax, dword ptr [esp + 0x30]
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov ebx, dword ptr [esp + 0x30]
    movsx ecx, word ptr [esi + 0x21]
    mov edx, dword ptr [esi + 4]
    add ebx, eax
    mov eax, dword ptr [esi]
    call BuildNear_
    movsx eax, word ptr [esp + 8]
    mov esi, dword ptr [esp + 0x14]
    call BelowNear_
    or esi, eax
    mov dword ptr [esp + 0x14], esi
move_at_092d:
    mov eax, dword ptr [esp + 0x14]
    add esp, 0x20
move_at_0934:
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
GetSpriteHeight_:
    push edx
    imul eax, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    add edx, eax
    movsx eax, word ptr [edx + 0x15]
    movsx eax, word ptr [eax*2 + _tilesizy]
    mov dl, byte ptr [edx + 0x12]
    {noimm8s} and edx, 0xff
    imul eax, edx
    shl eax, 2
    pop edx
    ret
movesprite_:
    push esi
    push edi
    push ebp
    sub esp, 0x2c
    push eax
    push edx
    push ebx
    mov ebp, ecx
    cwde
    imul esi, eax, 0x2b
    xor edx, edx
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov word ptr [_bTouchFloor], dx
    mov edx, dword ptr [esi]
    mov dword ptr [esp + 0x1c], edx
    mov edx, dword ptr [esi + 4]
    mov dword ptr [esp + 0x14], edx
    mov edx, dword ptr [esi + 8]
    call GetSpriteHeight_
    mov dword ptr [esp + 0x20], eax
    movsx eax, byte ptr [esi + 0x10]
    shl eax, 2
    mov dword ptr [esp + 0x24], eax
    mov ax, word ptr [esi + 0x21]
    movsx ebx, ax
    mov dword ptr [esp + 0x2c], eax
    mov eax, ebx
    mov dword ptr [esp + 0x18], edx
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    mov edx, dword ptr [edx + eax*4 + _sector + 16]
    mov ax, word ptr [ebx*2 + _SectFlag]
    xor al, al
    xor edi, edi
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    jne move_at_09de
    cmp edx, dword ptr [esi + 8]
    jge move_at_09f0
move_at_09de:
    mov ecx, dword ptr [esp + 4]
    mov eax, dword ptr [esp]
    sar ecx, 1
    sar eax, 1
    mov dword ptr [esp + 4], ecx
    mov dword ptr [esp], eax
move_at_09f0:
    mov edx, dword ptr [esp + 0x24]
    movsx eax, word ptr [esp + 8]
    mov ecx, dword ptr [esp + 0x4c]
    mov ebx, dword ptr [esp + 0x20]
    push edx
    mov edx, ebp
    mov dword ptr [esp + 0x2c], eax
    call movespritez_
    or edi, eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x2c], eax
    movsx eax, word ptr [esi + 0x23]
    cmp eax, 0x64
    {disp32} jne move_at_0aa0
    mov eax, dword ptr [esp + 0x28]
    lea ecx, [esp + 0xc]
    call GetPlayerFromSprite_
    xor ebx, ebx
    mov dword ptr [esp + 0x34], eax
    mov dword ptr [esp + 0x30], eax
    mov dword ptr [esp + 0xc], ebx
    mov dword ptr [esp + 0x10], ebx
    lea ebx, [esp + 0x10]
    movsx eax, word ptr [_overridesect]
    mov edx, dword ptr [esi + 8]
    call CheckSectorFloor_
    mov eax, dword ptr [esp + 0x10]
    or eax, dword ptr [esp + 0xc]
    je move_at_0a7b
    movsx edx, word ptr [esp + 0x34]
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [edx*4 + _nXDamage], eax
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [edx*4 + _nYDamage], eax
move_at_0a7b:
    movsx edx, word ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [edx*4 + _nXDamage]
    mov ecx, dword ptr [esp]
    add ebx, eax
    add ecx, dword ptr [edx*4 + _nYDamage]
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp], ecx
    jmp move_at_0ab5
move_at_0aa0:
    mov ecx, esp
    lea ebx, [esp + 4]
    movsx eax, word ptr [_overridesect]
    mov edx, dword ptr [esi + 8]
    call CheckSectorFloor_
move_at_0ab5:
    movsx eax, byte ptr [esp + 0x50]
    push eax
    mov eax, dword ptr [esp + 0x50]
    push eax
    mov edx, dword ptr [esp + 0x28]
    push edx
    mov ebx, dword ptr [esp + 0x30]
    push ebx
    mov ecx, dword ptr [esp + 0x10]
    push ecx
    mov eax, dword ptr [esp + 0x18]
    lea ebx, [esi + 8]
    push eax
    lea edx, [esi + 4]
    lea ecx, [esp + 0x44]
    mov eax, esi
    call clipmove_
    {noimm8s} and eax, 0xffff
    mov bx, word ptr [esi + 0x21]
    or edi, eax
    mov eax, dword ptr [esp + 0x2c]
    cmp ax, bx
    {disp32} je move_at_0b75
    test ax, ax
    {disp32} jl move_at_0b75
    {noimm8s} test edi, 0x20000
    je move_at_0b10
    xor ebp, ebp
move_at_0b10:
    movsx ebx, word ptr [esp + 0x2c]
    mov eax, ebx
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    mov ecx, dword ptr [esp + 0x4c]
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov edx, dword ptr [esp + 0x18]
    add ebp, ecx
    sub eax, edx
    cmp eax, ebp
    jge move_at_0b44
    mov eax, dword ptr [esp + 0x1c]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 0x14]
    mov dword ptr [esi + 4], eax
    jmp move_at_0b75
move_at_0b44:
    movsx eax, word ptr [esp + 8]
    mov edx, ebx
    call mychangespritesect_
    movsx eax, byte ptr [esi + 0xf]
    cmp eax, 5
    jge move_at_0b75
    cmp word ptr [esi + 0x27], 0
    jne move_at_0b75
    movsx edx, word ptr [esi + 0x21]
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov al, byte ptr [edx + eax*4 + _sector + 28]
    mov byte ptr [esi + 0xf], al
move_at_0b75:
    mov eax, edi
    add esp, 0x38
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
Gravity_:
    push ebx
    push edx
    push esi
    cwde
    imul eax, eax, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    movsx edx, word ptr [eax + 0x21]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    {disp32} je move_at_0c04
    movsx edx, word ptr [eax + 0x23]
    cmp edx, 0x64
    jne move_at_0be3
    mov bx, word ptr [eax + 0x1d]
    test bx, bx
    jle move_at_0bd1
    mov edx, ebx
    sub edx, 0x40
    mov word ptr [eax + 0x1d], dx
    test dx, dx
    jge move_at_0c1a
move_at_0bc9:
    {noimm8s} mov word ptr [eax + 0x1d], 0
    jmp move_at_0c1a
move_at_0bd1:
    jge move_at_0c1a
    mov esi, ebx
    add esi, 0x40
    mov word ptr [eax + 0x1d], si
    test si, si
    jle move_at_0c1a
    jmp move_at_0bc9
move_at_0be3:
    movsx edx, word ptr [eax + 0x1d]
    {noimm8s} cmp edx, 0x400
    jle move_at_0bf6
    sub word ptr [eax + 0x1d], 0x40
    jmp move_at_0c1a
move_at_0bf6:
    {noimm8s} cmp edx, 0x800
    jge move_at_0c1a
    add byte ptr [eax + 0x1e], 2
    jmp move_at_0c1a
move_at_0c04:
    add byte ptr [eax + 0x1e], 2
    movsx edx, word ptr [eax + 0x1d]
    {noimm8s} cmp edx, 0x4000
    jle move_at_0c1a
    {noimm8s} mov word ptr [eax + 0x1d], 0x4000
move_at_0c1a:
    xor eax, eax
    pop esi
    pop edx
    pop ebx
    ret
MoveCreature_:
    push ebx
    push ecx
    push edx
    push esi
    movsx esi, ax
    imul eax, esi, 0x2b
    push 0
    {noimm8s} push 0xffffec00
    {noimm8s} push 0x3c00
    movsx ecx, word ptr [eax + _sprite + 29]
    movsx ebx, word ptr [eax + _sprite + 27]
    movsx edx, word ptr [eax + _sprite + 25]
    shl ebx, 8
    shl edx, 8
    mov eax, esi
    call movesprite_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
MoveCreatureWithCaution_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    cwde
    imul ebx, eax, 0x2b
    mov edx, dword ptr [ebx + _sprite]
    mov dword ptr [esp + 4], edx
    mov edx, dword ptr [ebx + _sprite + 4]
    mov dword ptr [esp + 8], edx
    mov edx, dword ptr [ebx + _sprite + 8]
    mov dword ptr [esp + 0xc], edx
    mov dx, word ptr [ebx + _sprite + 33]
    call MoveCreature_
    mov di, word ptr [ebx + _sprite + 33]
    mov ecx, eax
    cmp di, dx
    {disp32} je move_at_0da1
    movsx eax, dx
    movsx esi, di
    mov ebp, eax
    mov ebx, esi
    shl ebp, 3
    shl ebx, 3
    add ebp, eax
    add ebx, esi
    shl ebp, 2
    shl ebx, 2
    add ebp, eax
    add ebx, esi
    mov eax, dword ptr [ebp + _sector + 16]
    sub eax, dword ptr [ebx + _sector + 16]
    test eax, eax
    jns move_at_0cd7
    neg eax
move_at_0cd7:
    {noimm8s} cmp eax, 0x3c00
    jg move_at_0d1f
    mov ax, word ptr [esi*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    jne move_at_0d1f
    mov ebx, esi
    shl ebx, 2
    mov eax, dword ptr [ebx + _SectBelow]
    cmp eax, -1
    jle move_at_0d0d
    cmp word ptr [eax*2 + _SectFlag], 0
    jne move_at_0d1f
move_at_0d0d:
    movsx eax, di
    cmp word ptr [eax*2 + _SectDamage], 0
    {disp32} je move_at_0da1
move_at_0d1f:
    movsx eax, word ptr [esp]
    imul ebx, eax, 0x2b
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [ebx + _sprite], ecx
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [ebx + _sprite + 4], ecx
    mov ecx, dword ptr [esp + 0xc]
    movsx edx, dx
    mov dword ptr [ebx + _sprite + 8], ecx
    call mychangespritesect_
    mov ah, byte ptr [ebx + _sprite + 24]
    inc ah
    mov dl, ah
    and dl, 7
    mov byte ptr [ebx + _sprite + 24], dl
    movsx eax, word ptr [ebx + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    mov word ptr [ebx + _sprite + 25], ax
    mov ax, word ptr [ebx + _sprite + 23]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    xor ecx, ecx
    mov word ptr [ebx + _sprite + 27], ax
move_at_0da1:
    mov eax, ecx
    add esp, 0x10
    {disp32} jmp move_at_04d1
GetAngleToSprite_:
    push ebx
    push ecx
    push esi
    mov ebx, edx
    test ax, ax
    jl move_at_0dba
    test dx, dx
    jge move_at_0dc3
move_at_0dba:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop ecx
    pop ebx
    ret
move_at_0dc3:
    movsx edx, ax
    imul edx, edx, 0x2b
    movsx eax, bx
    imul eax, eax, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov ecx, dword ptr [edx]
    mov esi, dword ptr [edx + 4]
    mov ebx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    sub ebx, ecx
    mov edx, eax
    mov eax, ebx
    sub edx, esi
    call GetMyAngle_
    pop esi
    pop ecx
    pop ebx
    ret
PlotCourseToXY_:
    push ecx
    push esi
    push edi
    mov esi, ebx
    test ax, ax
    jge move_at_0e08
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    ret
move_at_0e08:
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, OFFSET FLAT:_sprite
    add ebx, eax
    mov ecx, dword ptr [ebx]
    mov edi, dword ptr [ebx + 4]
    sub edx, ecx
    sub esi, edi
    mov ecx, edx
    mov edx, esi
    imul esi, esi
    mov eax, ecx
    call GetMyAngle_
    mov word ptr [ebx + 0x17], ax
    mov eax, ecx
    imul eax, eax
    add eax, esi
    call ksqrt_
    pop edi
    pop esi
    pop ecx
    ret
PlotCourseToSprite_:
    push ebx
    push ecx
    push esi
    push edi
    test ax, ax
    jl move_at_0e4c
    test dx, dx
    jge move_at_0e56
move_at_0e4c:
    {noimm8s} mov eax, 0xffffffff
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
move_at_0e56:
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    movsx eax, dx
    imul eax, eax, 0x2b
    {noimm8s} add ebx, OFFSET FLAT:_sprite
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov edx, dword ptr [ebx]
    mov ecx, dword ptr [eax]
    sub ecx, edx
    mov esi, dword ptr [eax + 4]
    mov eax, ecx
    imul ecx, ecx
    mov edi, dword ptr [ebx + 4]
    sub esi, edi
    mov edx, esi
    call GetMyAngle_
    mov word ptr [ebx + 0x17], ax
    mov eax, esi
    imul eax, esi
    add eax, ecx
    call ksqrt_
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
FindPlayer_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    push edx
    mov edx, eax
    test ax, ax
    setge al
    xor ah, ah
    mov dword ptr [esp + 0x1c], eax
    movsx eax, dx
    test eax, eax
    jns move_at_0ebd
    neg eax
move_at_0ebd:
    mov edx, dword ptr [esp]
    mov dword ptr [esp + 4], eax
    test edx, edx
    jge move_at_0ecf
    {noimm8s} mov dword ptr [esp], 0x64
move_at_0ecf:
    movsx eax, word ptr [esp + 4]
    imul edx, eax, 0x2b
    mov ecx, dword ptr [esp]
    xor edi, edi
    xor esi, esi
    mov ebx, dword ptr [edx + _sprite]
    shl ecx, 8
    mov dword ptr [esp + 0x10], ebx
    mov ebx, dword ptr [edx + _sprite + 4]
    call GetSpriteHeight_
    mov dword ptr [esp + 0xc], ebx
    mov ebx, dword ptr [edx + _sprite + 8]
    mov dword ptr [esp], ecx
    sub ebx, eax
    mov ax, word ptr [edx + _sprite + 33]
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp + 0x18], eax
    {disp32} jmp move_at_0fce
move_at_0f19:
    movsx eax, word ptr [esi + _PlayerList + 6]
    mov dword ptr [esp + 0x14], eax
    imul edx, eax, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    mov ax, word ptr [edx + 0xc]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je move_at_0fca
    movsx eax, word ptr [edx + 0xc]
    {noimm8s} test eax, 0xffff8000
    {disp32} jne move_at_0fca
    mov ebx, dword ptr [esp + 0x10]
    mov ecx, dword ptr [esp + 0xc]
    mov eax, dword ptr [edx]
    mov ebp, dword ptr [esp]
    sub eax, ebx
    mov ebx, dword ptr [edx + 4]
    test eax, eax
    jns move_at_0f66
    neg eax
move_at_0f66:
    sub ebx, ecx
    cmp eax, ebp
    jge move_at_0fca
    mov eax, ebx
    test eax, eax
    jns move_at_0f74
    neg eax
move_at_0f74:
    cmp eax, ebp
    jge move_at_0fca
    movsx eax, word ptr [esp + 0x18]
    mov ecx, dword ptr [esp + 8]
    push eax
    mov ebp, dword ptr [esp + 0x10]
    mov ebx, dword ptr [edx + 8]
    push ecx
    {noimm8s} sub ebx, 0x1e00
    mov eax, dword ptr [esp + 0x18]
    push ebp
    movsx ecx, word ptr [edx + 0x21]
    push eax
    mov eax, dword ptr [edx + 4]
    mov ebp, dword ptr [edx]
    mov edx, eax
    mov eax, ebp
    call cansee_
    test ax, ax
    je move_at_0fca
    cmp word ptr [esp + 0x1c], 0
    je move_at_0fc4
    movsx edx, word ptr [esp + 0x14]
    movsx eax, word ptr [esp + 4]
    call PlotCourseToSprite_
move_at_0fc4:
    mov eax, dword ptr [esp + 0x14]
    jmp move_at_0fe2
move_at_0fca:
    add esi, 0x40
    inc edi
move_at_0fce:
    movsx eax, word ptr [_nTotalPlayers]
    cmp edi, eax
    {disp32} jl move_at_0f19
    {noimm8s} mov eax, 0xffffffff
move_at_0fe2:
    add esp, 0x20
move_at_0fe5:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
CheckSectorFloor_:
    push esi
    push edi
    push ebp
    sub esp, 8
    mov edi, edx
    movsx ebp, ax
    lea eax, [ebp + ebp]
    movsx edx, word ptr [eax + _SectSpeed]
    test edx, edx
    {disp32} je move_at_10a0
    mov ax, word ptr [eax + _SectFlag]
    mov dword ptr [esp + 4], eax
    mov eax, ebp
    shl eax, 3
    add eax, ebp
    mov esi, dword ptr [esp + 4]
    shl eax, 2
    {noimm8s} and esi, 0x7ff
    add eax, ebp
    mov dword ptr [esp], esi
    cmp edi, dword ptr [eax + _sector + 16]
    jge move_at_1070
    mov eax, dword ptr [esp + 4]
    xor al, al
    and ah, 8
    cwde
    test eax, eax
    je move_at_10a0
    movsx eax, word ptr [esp]
    lea esi, [eax + 0x200]
    {noimm8s} and esi, 0x7ff
    movsx esi, word ptr [esi*2 + _sintable]
    shl esi, 4
    imul esi, edx
    add dword ptr [ebx], esi
    movsx eax, word ptr [eax*2 + _sintable]
    shl eax, 4
    jmp move_at_109b
move_at_1070:
    movsx eax, word ptr [esp]
    lea esi, [eax + 0x200]
    {noimm8s} and esi, 0x7ff
    movsx esi, word ptr [esi*2 + _sintable]
    shl esi, 3
    imul esi, edx
    add dword ptr [ebx], esi
    movsx eax, word ptr [eax*2 + _sintable]
    shl eax, 3
move_at_109b:
    imul eax, edx
    add dword ptr [ecx], eax
move_at_10a0:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    ret
GetUpAngle_:
    push esi
    push edi
    push ebp
    mov edi, edx
    movsx edx, bx
    imul edx, edx, 0x2b
    cwde
    imul eax, eax, 0x2b
    mov ebx, dword ptr [edx + _sprite]
    mov esi, dword ptr [eax + _sprite]
    sub ebx, esi
    mov esi, ebx
    imul esi, esi
    mov ebp, dword ptr [eax + _sprite + 4]
    mov ebx, dword ptr [edx + _sprite + 4]
    sub ebx, ebp
    mov ebp, dword ptr [edx + _sprite + 8]
    mov edx, dword ptr [eax + _sprite + 8]
    mov eax, ebx
    imul eax, ebx
    add ecx, ebp
    add edx, edi
    sub ecx, edx
    mov ebx, ecx
    mov edx, ecx
    sar ebx, 4
    sar edx, 8
    neg ebx
    sub ebx, edx
    add eax, esi
    mov edx, ebx
    call lsqrt_
    call GetMyAngle_
    pop ebp
    pop edi
    pop esi
    ret
InitPushBlocks_:
    push edx
    xor edx, edx
    mov word ptr [_nPushBlocks], dx
    pop edx
    ret
GrabPushBlock_:
    push edx
    movsx eax, word ptr [_nPushBlocks]
    cmp eax, 0x64
    jl move_at_112e
    {noimm8s} mov eax, 0xffffffff
    pop edx
    ret
move_at_112e:
    mov dx, word ptr [_nPushBlocks]
    mov eax, edx
    inc edx
    mov word ptr [_nPushBlocks], dx
    pop edx
    ret
FindSectorCenter_:
    push ecx
    push esi
    push edi
    push ebp
    push edx
    mov ebp, ebx
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov edi, OFFSET FLAT:_sector
    add eax, edx
    add edi, eax
    xor ebx, ebx
    mov ax, word ptr [edi]
    xor ecx, ecx
    cwde
    xor edx, edx
    shl eax, 5
    mov di, word ptr [edi + 2]
    {noimm8s} add eax, OFFSET FLAT:_wall
    jmp move_at_1183
move_at_1176:
    mov esi, dword ptr [eax]
    inc edx
    add ecx, esi
    mov esi, dword ptr [eax + 4]
    add eax, 0x20
    add ebx, esi
move_at_1183:
    movsx esi, di
    cmp edx, esi
    jl move_at_1176
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv esi
    mov ecx, eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv esi
    mov ebx, eax
    mov eax, dword ptr [esp]
    mov dword ptr [eax], ecx
    mov dword ptr [ebp], ebx
move_at_11a8:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
CreatePushBlock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    call GrabPushBlock_
    mov dword ptr [esp + 8], eax
    cwde
    {noimm8s} mov ebp, OFFSET FLAT:_sBlockInfo
    shl eax, 4
    movsx edx, word ptr [esp]
    add ebp, eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add edx, eax
    xor ebx, ebx
    mov di, word ptr [edx]
    xor ecx, ecx
    movsx eax, di
    mov dx, word ptr [edx + 2]
    shl eax, 5
    mov dword ptr [esp + 0xc], edx
    {noimm8s} add eax, OFFSET FLAT:_wall
    xor edx, edx
    jmp move_at_1210
move_at_1203:
    mov esi, dword ptr [eax]
    inc edx
    add ecx, esi
    mov esi, dword ptr [eax + 4]
    add eax, 0x20
    add ebx, esi
move_at_1210:
    movsx esi, word ptr [esp + 0xc]
    cmp edx, esi
    jl move_at_1203
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv esi
    mov ecx, eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv esi
    movsx esi, word ptr [esp]
    mov ebx, eax
    xor edx, edx
    mov dword ptr [ebp + 4], eax
    mov eax, esi
    mov dword ptr [ebp], ecx
    call insertsprite_
    movsx edx, ax
    imul edx, edx, 0x2b
    mov dword ptr [esp + 0x10], eax
    mov word ptr [ebp + 0xc], ax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov eax, dword ptr [esi + eax*4 + _sector + 16]
    mov dword ptr [edx + _sprite], ecx
    {noimm8s} sub eax, 0x100
    mov dword ptr [edx + _sprite + 4], ebx
    {noimm8s} mov esi, 0xffff8000
    mov dword ptr [edx + _sprite + 8], eax
    mov word ptr [edx + _sprite + 12], si
    xor edx, edx
    mov dword ptr [esp + 4], edx
    movsx edx, di
    shl edx, 5
    xor esi, esi
    {noimm8s} add edx, OFFSET FLAT:_wall
    jmp move_at_12bd
move_at_1297:
    mov edi, ecx
    sub edi, dword ptr [edx]
    imul edi, edi
    mov eax, ebx
    sub eax, dword ptr [edx + 4]
    imul eax, eax
    add eax, edi
    mov edi, dword ptr [esp + 4]
    call ksqrt_
    cmp eax, edi
    jle move_at_12b9
    mov dword ptr [esp + 4], eax
move_at_12b9:
    inc esi
    add edx, 0x20
move_at_12bd:
    movsx eax, word ptr [esp + 0xc]
    cmp esi, eax
    jl move_at_1297
    mov eax, dword ptr [esp + 4]
    mov dword ptr [ebp + 8], eax
    movsx eax, word ptr [esp + 0x10]
    imul eax, eax, 0x2b
    mov dl, byte ptr [esp + 4]
    shl dl, 2
    mov byte ptr [eax + _sprite + 16], dl
    movsx edx, word ptr [esp]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add eax, edx
    mov edx, dword ptr [esp + 8]
    mov word ptr [eax + _sector + 35], dx
    add esp, 0x14
    {disp32} jmp move_at_04d1
MoveSector_:
    push esi
    push edi
    push ebp
    sub esp, 0x50
    push eax
    push edx
    push ebx
    push ecx
    cwde
    cmp eax, -1
    {disp32} je move_at_18b3
    test dx, dx
    jl move_at_1349
    movsx eax, dx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx esi, word ptr [eax*2 + _sintable]
    mov eax, edx
    and ah, 7
    cwde
    movsx edi, word ptr [eax*2 + _sintable]
    shl esi, 6
    shl edi, 6
    jmp move_at_135a
move_at_1349:
    mov edi, dword ptr [ecx]
    mov esi, dword ptr [ebx]
    mov edx, edi
    mov eax, esi
    call GetMyAngle_
    mov dword ptr [esp + 8], eax
move_at_135a:
    movsx ebx, word ptr [esp + 0xc]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add eax, ebx
    add edx, eax
    mov eax, dword ptr [edx + 0x10]
    mov dword ptr [esp + 0x38], eax
    mov ax, word ptr [ebx*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    mov dword ptr [esp + 0x24], edx
    mov dword ptr [esp + 0x5c], eax
    mov ax, word ptr [edx]
    {noimm8s} mov ebx, OFFSET FLAT:_sBlockInfo
    mov dword ptr [esp + 0x44], eax
    mov dx, word ptr [edx + 2]
    cwde
    mov dword ptr [esp + 0x54], edx
    mov edx, dword ptr [esp + 0x24]
    shl eax, 5
    mov dx, word ptr [edx + 0x23]
    {noimm8s} add eax, OFFSET FLAT:_wall
    movsx edx, dx
    mov dword ptr [esp + 0x28], eax
    shl edx, 4
    mov ax, word ptr [eax + 0xa]
    add ebx, edx
    mov dword ptr [esp + 0x48], eax
    mov eax, dword ptr [ebx]
    mov dword ptr [esp + 0x20], eax
    mov dword ptr [esp + 0x2c], eax
    mov eax, dword ptr [ebx + 4]
    mov dword ptr [esp + 0x10], ebx
    mov dword ptr [esp + 0x1c], eax
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp + 0xc]
    mov ebx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x58], eax
    test bx, bx
    je move_at_142b
    mov eax, dword ptr [esp + 0x24]
    mov eax, dword ptr [eax + 0xc]
    movsx edx, word ptr [esp + 0x48]
    mov dword ptr [esp + 0x3c], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    mov eax, dword ptr [edx + _sector + 12]
    {noimm8s} add eax, 0x100
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [edx + _sector + 12]
    mov edx, dword ptr [esp + 0x24]
    mov dword ptr [edx + 0xc], eax
    jmp move_at_1463
move_at_142b:
    mov eax, dword ptr [esp + 0x24]
    mov eax, dword ptr [eax + 0x10]
    movsx edx, word ptr [esp + 0x48]
    mov dword ptr [esp + 0x3c], eax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    mov eax, dword ptr [edx + _sector + 16]
    {noimm8s} sub eax, 0x100
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [edx + _sector + 16]
    mov edx, dword ptr [esp + 0x24]
    mov dword ptr [edx + 0x10], eax
move_at_1463:
    push 1
    push 0
    mov eax, dword ptr [esp + 0x18]
    push 0
    mov edx, dword ptr [eax + 8]
    push edx
    push edi
    lea ecx, [esp + 0x6c]
    lea ebx, [esp + 0x2c]
    push esi
    lea eax, [esp + 0x38]
    lea edx, [esp + 0x34]
    call clipmove_
    mov ebp, dword ptr [esp + 0x20]
    mov eax, dword ptr [esp + 0x1c]
    mov ecx, dword ptr [esp + 0x30]
    mov ebx, dword ptr [esp + 0x2c]
    sub eax, ecx
    mov ecx, dword ptr [esp + 0x48]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [esp + 0x58]
    sub ebp, ebx
    cmp ax, cx
    je move_at_14c1
    cmp ax, word ptr [esp + 0xc]
    je move_at_14c1
    xor edi, edi
    xor ebp, ebp
    mov dword ptr [esp + 0x40], edi
    {disp32} jmp move_at_1552
move_at_14c1:
    cmp word ptr [esp + 0x5c], 0
    {disp32} jne move_at_1552
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x2c]
    push 1
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x34]
    push 0
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x18]
    push 0
    mov edx, dword ptr [eax + 8]
    push edx
    push edi
    lea ecx, [esp + 0x6c]
    lea ebx, [esp + 0x2c]
    push esi
    lea eax, [esp + 0x38]
    lea edx, [esp + 0x34]
    call clipmove_
    mov ebx, dword ptr [esp + 0x20]
    mov ecx, dword ptr [esp + 0x2c]
    mov edx, dword ptr [esp + 0x1c]
    mov eax, ebp
    mov esi, dword ptr [esp + 0x30]
    test eax, eax
    jns move_at_1522
    neg eax
move_at_1522:
    sub ebx, ecx
    mov ecx, eax
    mov eax, ebx
    sub edx, esi
    test eax, eax
    jns move_at_1530
    neg eax
move_at_1530:
    cmp ecx, eax
    jle move_at_1536
    mov ebp, ebx
move_at_1536:
    mov eax, dword ptr [esp + 0x40]
    test eax, eax
    jns move_at_1540
    neg eax
move_at_1540:
    mov ebx, eax
    mov eax, edx
    test eax, eax
    jns move_at_154a
    neg eax
move_at_154a:
    cmp ebx, eax
    jle move_at_1552
    mov dword ptr [esp + 0x40], edx
move_at_1552:
    mov eax, dword ptr [esp + 0x40]
    or eax, ebp
    {disp32} je move_at_17f6
    movsx esi, word ptr [esp + 0xc]
    movsx esi, word ptr [esi*2 + _headspritesect]
    {disp32} jmp move_at_162c
move_at_1570:
    imul edx, esi, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    movsx eax, word ptr [edx + 0x23]
    mov di, word ptr [esi*2 + _nextspritesect]
    cmp eax, 0x63
    jge move_at_15a1
    mov eax, dword ptr [esp + 0x40]
    mov ecx, dword ptr [edx]
    mov esi, dword ptr [edx + 4]
    add ecx, ebp
    add esi, eax
    mov dword ptr [edx], ecx
    mov dword ptr [edx + 4], esi
    {disp32} jmp move_at_1629
move_at_15a1:
    mov eax, dword ptr [edx + 8]
    mov ecx, dword ptr [esp + 0x5c]
    mov dword ptr [esp + 0x18], eax
    test cx, cx
    jne move_at_15c2
    cmp eax, dword ptr [esp + 0x3c]
    jne move_at_15c2
    movsx eax, word ptr [edx + 0xc]
    {noimm8s} test eax, 0xffff8000
    je move_at_1629
move_at_15c2:
    mov eax, dword ptr [edx]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [edx + 4]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0xc]
    push 0
    mov dword ptr [esp + 0x5c], eax
    push 0
    movsx eax, byte ptr [edx + 0x10]
    push 0
    shl eax, 2
    push eax
    mov eax, dword ptr [esp + 0x50]
    neg eax
    push eax
    mov eax, ebp
    lea ecx, [esp + 0x6c]
    neg eax
    lea ebx, [esp + 0x2c]
    push eax
    lea edx, [esp + 0x34]
    lea eax, [esp + 0x38]
    call clipmove_
    mov eax, dword ptr [esp + 0x58]
    test ax, ax
    jl move_at_1629
    movsx edx, ax
    {noimm8s} cmp edx, 0x400
    jge move_at_1629
    cmp ax, word ptr [esp + 0xc]
    je move_at_1629
    movsx eax, si
    call mychangespritesect_
move_at_1629:
    movsx esi, di
move_at_162c:
    cmp esi, -1
    {disp32} jne move_at_1570
    mov eax, dword ptr [esp + 8]
    and ah, 7
    mov dword ptr [esp + 0x50], eax
    mov eax, dword ptr [esp + 0x40]
    shl eax, 0xe
    mov dword ptr [esp + 0x34], eax
    mov eax, ebp
    movsx esi, word ptr [esp + 0x48]
    shl eax, 0xe
    movsx esi, word ptr [esi*2 + _headspritesect]
    mov dword ptr [esp + 0x14], eax
    {disp32} jmp move_at_17a7
move_at_1666:
    imul edi, esi, 0x2b
    mov ax, word ptr [esi*2 + _nextspritesect]
    {noimm8s} add edi, OFFSET FLAT:_sprite
    mov dword ptr [esp + 0x4c], eax
    movsx eax, word ptr [edi + 0x23]
    cmp eax, 0x63
    {disp32} jl move_at_17a2
    mov eax, dword ptr [edi]
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [edi + 4]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [edi + 8]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x48]
    mov dword ptr [esp + 0x58], eax
    movsx ebx, word ptr [esp + 0x50]
    movsx eax, byte ptr [edi + 0x10]
    movsx ebx, word ptr [ebx*2 + _sintable]
    shl eax, 2
    imul ebx, eax
    push 0
    push 0
    mov edx, dword ptr [esp + 0x48]
    push 0
    neg edx
    push eax
    sub edx, ebx
    push edx
    movsx edx, word ptr [esp + 0x1c]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    imul eax, edx
    mov edx, ebp
    neg edx
    lea ecx, [esp + 0x6c]
    sub edx, eax
    lea ebx, [esp + 0x2c]
    push edx
    lea eax, [esp + 0x38]
    lea edx, [esp + 0x34]
    call clipmove_
    mov eax, dword ptr [esp + 0x58]
    mov ecx, dword ptr [esp + 0x48]
    cmp ax, cx
    {disp32} je move_at_17a2
    mov edx, dword ptr [esp + 0xc]
    cmp ax, dx
    je move_at_1726
    cmp cx, dx
    {disp32} jne move_at_17a2
move_at_1726:
    mov eax, dword ptr [esp + 0x58]
    cmp ax, word ptr [esp + 0xc]
    jne move_at_1786
    mov edx, dword ptr [esp + 0x38]
    cmp edx, dword ptr [edi + 8]
    jge move_at_1786
    movsx eax, word ptr [esp + 0x50]
    movsx edx, byte ptr [edi + 0x10]
    movsx ebx, word ptr [eax*2 + _sintable]
    imul ebx, edx
    movsx eax, word ptr [esp + 8]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    imul edx, eax
    push 0
    push 0
    mov ecx, dword ptr [esp + 0x3c]
    mov edi, dword ptr [esp + 0x1c]
    push 0
    add ebx, ecx
    xor ecx, ecx
    movsx eax, si
    add edx, edi
    call movesprite_
    jmp move_at_17a2
move_at_1786:
    mov edi, dword ptr [esp + 0x58]
    test di, di
    jl move_at_17a2
    movsx edx, di
    {noimm8s} cmp edx, 0x400
    jge move_at_17a2
    movsx eax, si
    call mychangespritesect_
move_at_17a2:
    movsx esi, word ptr [esp + 0x4c]
move_at_17a7:
    cmp esi, -1
    {disp32} jne move_at_1666
    mov ecx, dword ptr [esp + 0x28]
    mov edi, dword ptr [esp + 0x40]
    xor esi, esi
    jmp move_at_17dc
move_at_17bc:
    movsx eax, word ptr [esp + 0x44]
    mov ebx, dword ptr [ecx + 4]
    mov edx, dword ptr [ecx]
    add ebx, edi
    add edx, ebp
    call dragpoint_
    mov eax, dword ptr [esp + 0x44]
    inc esi
    inc eax
    add ecx, 0x20
    mov dword ptr [esp + 0x44], eax
move_at_17dc:
    movsx eax, word ptr [esp + 0x54]
    cmp esi, eax
    jl move_at_17bc
    mov eax, dword ptr [esp + 0x10]
    add dword ptr [eax], ebp
    mov edx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp + 0x40]
    add dword ptr [edx + 4], eax
move_at_17f6:
    mov eax, dword ptr [esp + 0x40]
    mov edx, dword ptr [esp + 0x5c]
    shl eax, 0xe
    shl ebp, 0xe
    mov dword ptr [esp + 0x40], eax
    test dx, dx
    {disp32} jne move_at_1884
    movsx esi, word ptr [esp + 0xc]
    movsx esi, word ptr [esi*2 + _headspritesect]
    jmp move_at_187f
move_at_1820:
    imul eax, esi, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    movsx edx, word ptr [eax + 0x23]
    cmp edx, 0x63
    jl move_at_1877
    mov ebx, dword ptr [esp + 0x3c]
    cmp ebx, dword ptr [eax + 8]
    jne move_at_1877
    movsx edx, word ptr [eax + 0xc]
    {noimm8s} test edx, 0xffff8000
    jne move_at_1877
    mov edx, dword ptr [esp + 0xc]
    push 0
    mov dword ptr [esp + 0x5c], edx
    {noimm8s} push 0xffffec00
    movsx edx, byte ptr [eax + 0x10]
    {noimm8s} push 0x1400
    shl edx, 2
    push edx
    mov ecx, dword ptr [esp + 0x50]
    push ecx
    lea ebx, [eax + 8]
    push ebp
    lea edx, [eax + 4]
    lea ecx, [esp + 0x70]
    call clipmove_
move_at_1877:
    movsx esi, word ptr [esi*2 + _nextspritesect]
move_at_187f:
    cmp esi, -1
    jne move_at_1820
move_at_1884:
    cmp word ptr [esp + 0x5c], 0
    je move_at_1899
    mov edx, dword ptr [esp + 0x24]
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [edx + 0xc], eax
    jmp move_at_18a4
move_at_1899:
    mov edx, dword ptr [esp + 0x24]
    mov eax, dword ptr [esp + 0x3c]
    mov dword ptr [edx + 0x10], eax
move_at_18a4:
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp]
    mov dword ptr [eax], ebp
    mov eax, dword ptr [esp + 0x40]
    mov dword ptr [edx], eax
move_at_18b3:
    add esp, 0x60
    pop ebp
    pop edi
    pop esi
    ret
SetQuake_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    cwde
    imul eax, eax, 0x2b
    mov ecx, edx
    xor ebp, ebp
    xor esi, esi
    shl ecx, 8
    mov ebx, dword ptr [eax + _sprite]
    mov eax, dword ptr [eax + _sprite + 4]
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp], eax
    xor ebx, ebx
    {disp32} jmp move_at_1957
move_at_18e9:
    mov ax, word ptr [esi + _PlayerList + 6]
    cwde
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 4]
    mov edi, dword ptr [eax + _sprite]
    sub edi, edx
    sar edi, 8
    imul edi, edi
    mov eax, dword ptr [eax + _sprite + 4]
    sub eax, dword ptr [esp]
    sar eax, 8
    imul eax, eax
    add eax, edi
    call ksqrt_
    mov edi, eax
    mov eax, ecx
    test edi, edi
    je move_at_1942
    mov edx, ecx
    sar edx, 0x1f
    idiv edi
    {noimm8s} cmp eax, 0x100
    jge move_at_1936
    xor eax, eax
    jmp move_at_1942
move_at_1936:
    {noimm8s} cmp eax, 0xf00
    jle move_at_1942
    {noimm8s} mov eax, 0xf00
move_at_1942:
    cmp eax, dword ptr [ebx + _nQuake]
    jle move_at_1950
    mov dword ptr [ebx + _nQuake], eax
move_at_1950:
    add esi, 0x40
    add ebx, 4
    inc ebp
move_at_1957:
    movsx eax, word ptr [_nTotalPlayers]
    cmp ebp, eax
    jl move_at_18e9
    add esp, 8
    {disp32} jmp move_at_0fe5
AngleChase_:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    push eax
    mov esi, ebx
    mov dword ptr [esp + 0xc], ecx
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    cmp eax, 0x6b
    setne al
    xor ah, ah
    mov word ptr [esp + 0x14], ax
    test dx, dx
    jge move_at_19b4
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    xor ebx, ebx
    mov ax, word ptr [edx + _sprite + 23]
    mov word ptr [edx + _sprite + 29], bx
    mov dword ptr [esp + 8], eax
    {disp32} jmp move_at_1af1
move_at_19b4:
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    movsx ecx, word ptr [esp]
    imul ecx, ecx, 0x2b
    xor edx, edx
    movsx edi, word ptr [ebx + _sprite + 21]
    mov dl, byte ptr [ebx + _sprite + 18]
    movsx edi, word ptr [edi*2 + _tilesizy]
    imul edi, edx
    mov eax, dword ptr [ebx + _sprite + 4]
    sub eax, dword ptr [ecx + _sprite + 4]
    mov ebp, dword ptr [ecx + _sprite]
    mov edx, eax
    mov eax, dword ptr [ebx + _sprite]
    sub eax, ebp
    add edi, edi
    call GetMyAngle_
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [ebx + _sprite + 8]
    sub eax, edi
    mov ebp, dword ptr [ecx + _sprite + 4]
    mov edi, eax
    mov eax, dword ptr [ebx + _sprite + 4]
    sub eax, ebp
    imul eax, eax
    sub edi, dword ptr [ecx + _sprite + 8]
    mov edx, dword ptr [ebx + _sprite]
    sub edx, dword ptr [ecx + _sprite]
    imul edx, edx
    sar edi, 8
    {noimm8s} mov ebx, 0x400
    add eax, edx
    mov edx, edi
    call ksqrt_
    call GetMyAngle_
    movsx edx, word ptr [esp + 0x18]
    mov dword ptr [esp + 0x10], eax
    movsx eax, word ptr [ecx + _sprite + 23]
    call AngleDelta_
    movsx ecx, ax
    mov eax, ecx
    test eax, eax
    jns move_at_1a68
    neg eax
move_at_1a68:
    cmp eax, 0x3f
    jle move_at_1a8f
    mov eax, ecx
    sar eax, 6
    mov edx, esi
    test eax, eax
    jns move_at_1a7a
    neg eax
move_at_1a7a:
    sar edx, 0x1f
    mov ebx, eax
    mov eax, esi
    idiv ebx
    mov esi, eax
    cmp eax, 5
    jge move_at_1a8f
    {noimm8s} mov esi, 5
move_at_1a8f:
    mov eax, ecx
    test eax, eax
    jns move_at_1a97
    neg eax
move_at_1a97:
    mov edx, eax
    movsx eax, word ptr [esp + 0x2c]
    cmp edx, eax
    jle move_at_1aae
    test ecx, ecx
    jge move_at_1aac
    mov ecx, eax
    neg ecx
    jmp move_at_1aae
move_at_1aac:
    mov ecx, eax
move_at_1aae:
    movsx edi, word ptr [esp]
    imul edi, edi, 0x2b
    {noimm8s} mov ebx, 0x18
    mov dx, word ptr [edi + _sprite + 23]
    movsx eax, word ptr [edi + _sprite + 29]
    add ecx, edx
    movsx edx, word ptr [esp + 0x10]
    and ch, 7
    call AngleDelta_
    mov dword ptr [esp + 8], ecx
    movsx ecx, ax
    mov ax, word ptr [edi + _sprite + 29]
    add eax, ecx
    and ah, 7
    mov word ptr [edi + _sprite + 29], ax
move_at_1af1:
    movsx edi, word ptr [esp]
    imul ecx, edi, 0x2b
    mov eax, dword ptr [esp + 8]
    mov word ptr [ecx + _sprite + 23], ax
    mov cx, word ptr [ecx + _sprite + 29]
    movsx eax, cx
    {noimm8s} add eax, 0x200
    movsx edx, word ptr [esp + 8]
    {noimm8s} and eax, 0x7ff
    {noimm8s} add edx, 0x200
    movsx eax, word ptr [eax*2 + _sintable]
    {noimm8s} and edx, 0x7ff
    test eax, eax
    jns move_at_1b36
    neg eax
move_at_1b36:
    movsx edx, word ptr [edx*2 + _sintable]
    imul edx, esi
    sar edx, 0xe
    imul edx, eax
    mov ebx, edx
    sar ebx, 8
    mov dword ptr [esp + 4], ebx
    mov ebx, dword ptr [esp + 8]
    and bh, 7
    movsx ebx, bx
    movsx ebx, word ptr [ebx*2 + _sintable]
    imul ebx, esi
    sar ebx, 0xe
    imul ebx, eax
    mov esi, dword ptr [esp + 4]
    imul esi, esi
    mov eax, ebx
    sar eax, 8
    imul eax, eax
    and ch, 7
    add eax, esi
    movsx ecx, cx
    call ksqrt_
    movsx ecx, word ptr [ecx*2 + _sintable]
    imul ecx, eax
    mov eax, dword ptr [esp + 0xc]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar ecx, 0xd
    sar eax, 5
    add ecx, eax
    movsx eax, byte ptr [esp + 0x14]
    push eax
    push 0
    sar edx, 2
    push 0
    sar ebx, 2
    mov eax, edi
    call movesprite_
    add esp, 0x1c
    {disp32} jmp move_at_0934
GetWallNormal_:
    push ebx
    push ecx
    push edx
    push esi
    and ah, 0x1f
    cwde
    shl eax, 5
    mov dx, word ptr [eax + _wall + 8]
    movsx edx, dx
    mov ecx, dword ptr [eax + _wall + 4]
    shl edx, 5
    mov esi, dword ptr [eax + _wall]
    mov ebx, dword ptr [edx + _wall + 4]
    mov edx, dword ptr [edx + _wall]
    sub ebx, ecx
    mov eax, edx
    mov edx, ebx
    sub eax, esi
    call GetMyAngle_
    add ah, 2
    and ah, 7
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
WheresMyMouth_:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, edx
    mov edi, ebx
    mov ebx, ecx
    cwde
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 6]
    cwde
    imul ecx, eax, 0x2b
    {noimm8s} mov edx, OFFSET FLAT:_sprite
    mov ebp, dword ptr [ecx + edx]
    mov dword ptr [esi], ebp
    mov ebp, dword ptr [ecx + edx + 4]
    mov dword ptr [edi], ebp
    call GetSpriteHeight_
    sar eax, 1
    mov dword ptr [esp], eax
    mov ebp, dword ptr [esp]
    mov eax, dword ptr [ecx + edx + 8]
    sub eax, ebp
    mov dword ptr [ebx], eax
    mov ax, word ptr [ecx + edx + 0x21]
    mov edx, dword ptr [esp + 0x14]
    mov word ptr [edx], ax
    mov ax, word ptr [ecx + _sprite + 23]
    push 1
    and ah, 7
    {noimm8s} push 0x500
    cwde
    {noimm8s} push 0x500
    movsx eax, word ptr [eax*2 + _sintable]
    {noimm8s} push 0x1400
    shl eax, 7
    push eax
    movsx eax, word ptr [ecx + _sprite + 23]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    shl eax, 7
    mov ecx, edx
    push eax
    mov edx, edi
    mov eax, esi
    call clipmove_
    add esp, 4
    {disp32} jmp move_at_0934
InitChunks_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x96
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_nChunkSprite
    mov word ptr [_nCurChunkNum], dx
    {noimm8s} mov edx, 0xff
    call memset_
    {noimm8s} mov ebx, 0x64
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_nBodyGunSprite
    call memset_
    {noimm8s} mov ebx, 0x64
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_nBodySprite
    call memset_
    xor ebx, ebx
    mov word ptr [_nCurBodyNum], bx
    mov word ptr [_nCurBodyGunNum], bx
    mov word ptr [_nBodyTotal], bx
    mov word ptr [_nChunkTotal], bx
    pop edx
    pop ebx
    ret
GrabBodyGunSprite_:
    push ebx
    push ecx
    push edx
    push esi
    movsx edx, word ptr [_nCurBodyGunNum]
    mov dx, word ptr [edx*2 + _nBodyGunSprite]
    movsx eax, dx
    cmp eax, -1
    jne move_at_1d70
    {noimm8s} mov edx, 0x383
    xor eax, eax
    call insertsprite_
    mov edx, eax
    movsx eax, word ptr [_nCurBodyGunNum]
    mov word ptr [eax*2 + _nBodyGunSprite], dx
    mov eax, edx
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _sprite + 37], si
    mov word ptr [eax + _sprite + 31], si
    jmp move_at_1d9d
move_at_1d70:
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    cmp eax, -1
    je move_at_1d84
    call DestroyAnim_
move_at_1d84:
    movsx eax, dx
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax + _sprite + 31], bx
    mov word ptr [eax + _sprite + 37], bx
move_at_1d9d:
    mov ax, word ptr [_nCurBodyGunNum]
    inc eax
    mov word ptr [_nCurBodyGunNum], ax
    cwde
    cmp eax, 0x32
    jl move_at_1db9
    xor ebx, ebx
    mov word ptr [_nCurBodyGunNum], bx
move_at_1db9:
    movsx eax, dx
    imul eax, eax, 0x2b
    xor ecx, ecx
    mov word ptr [eax + _sprite + 12], cx
    mov eax, edx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GrabBody_:
    push ebx
    push ecx
    push edx
    push esi
    {noimm8s} mov ebx, 0xffff8000
move_at_1dd8:
    movsx eax, word ptr [_nCurBodyNum]
    mov ax, word ptr [eax*2 + _nBodySprite]
    movsx edx, ax
    cmp edx, -1
    jne move_at_1e1b
    {noimm8s} mov edx, 0x383
    xor eax, eax
    call insertsprite_
    mov edx, eax
    movsx eax, word ptr [_nCurBodyNum]
    mov word ptr [eax*2 + _nBodySprite], dx
    mov eax, edx
    movsx edx, dx
    imul edx, edx, 0x2b
    mov word ptr [edx + _sprite + 12], bx
move_at_1e1b:
    mov cx, word ptr [_nCurBodyNum]
    inc ecx
    movsx edx, cx
    mov word ptr [_nCurBodyNum], cx
    cmp edx, 0x32
    jl move_at_1e3b
    xor esi, esi
    mov word ptr [_nCurBodyNum], si
move_at_1e3b:
    movsx edx, ax
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    jne move_at_1dd8
    movsx edx, word ptr [_nBodyTotal]
    cmp edx, 0x32
    jge move_at_1e68
    inc word ptr [_nBodyTotal]
move_at_1e68:
    movsx edx, ax
    imul edx, edx, 0x2b
    xor ebx, ebx
    mov word ptr [edx + _sprite + 12], bx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GrabChunkSprite_:
    push ebx
    push ecx
    push edx
    push esi
    movsx ebx, word ptr [_nCurChunkNum]
    mov bx, word ptr [ebx*2 + _nChunkSprite]
    movsx eax, bx
    cmp eax, -1
    jne move_at_1eb6
    {noimm8s} mov edx, 0x383
    xor eax, eax
    call insertsprite_
    mov ebx, eax
    movsx eax, word ptr [_nCurChunkNum]
    mov word ptr [eax*2 + _nChunkSprite], bx
    jmp move_at_1eda
move_at_1eb6:
    imul eax, eax, 0x2b
    cmp word ptr [eax + _sprite + 35], 0
    je move_at_1eda
    {noimm8s} push OFFSET FLAT:__nullarea + 720
    call MonoOut_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
move_at_1eda:
    {noimm8s} mov edx, 0x383
    movsx eax, bx
    call changespritestat_
    mov cx, word ptr [_nCurChunkNum]
    inc ecx
    movsx eax, cx
    mov word ptr [_nCurChunkNum], cx
    cmp eax, 0x4b
    jl move_at_1f07
    xor esi, esi
    mov word ptr [_nCurChunkNum], si
move_at_1f07:
    movsx eax, word ptr [_nChunkTotal]
    cmp eax, 0x4b
    jge move_at_1f1a
    inc word ptr [_nChunkTotal]
move_at_1f1a:
    movsx eax, bx
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x80
    mov eax, ebx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BuildCreatureChunk_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 4
    mov ecx, eax
    mov edi, edx
    call GrabChunkSprite_
    mov esi, eax
    cwde
    cmp eax, -1
    {disp32} je move_at_206f
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, OFFSET FLAT:_sprite
    add ebx, eax
    mov eax, ecx
    xor al, al
    and ah, 0x40
    cwde
    test eax, eax
    je move_at_1f6f
    {noimm8s} mov eax, 1
    and ch, 0x3f
    mov dword ptr [esp], eax
    jmp move_at_1f74
move_at_1f6f:
    xor edx, edx
    mov dword ptr [esp], edx
move_at_1f74:
    movsx eax, cx
    imul eax, eax, 0x2b
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov edx, dword ptr [eax]
    mov dword ptr [ebx], edx
    mov edx, dword ptr [eax + 4]
    mov dword ptr [ebx + 4], edx
    mov edx, dword ptr [eax + 8]
    mov dword ptr [ebx + 8], edx
    movsx edx, word ptr [eax + 0x21]
    movsx eax, si
    call mychangespritesect_
    {noimm8s} mov word ptr [ebx + 0xc], 0x80
    mov byte ptr [ebx + 0xe], 0xf4
    {noimm8s} mov eax, 5
    mov byte ptr [ebx + 0xf], 0
    call RandomSize_
    sub eax, 0x10
    shl eax, 7
    mov word ptr [ebx + 0x19], ax
    {noimm8s} mov eax, 5
    call RandomSize_
    sub eax, 0x10
    shl eax, 7
    mov word ptr [ebx + 0x1b], ax
    {noimm8s} mov eax, 8
    call RandomSize_
    add ah, 2
    neg eax
    shl eax, 3
    mov edx, dword ptr [esp]
    mov word ptr [ebx + 0x1d], ax
    test dx, dx
    je move_at_200f
    mov cx, word ptr [ebx + 0x19]
    mov ax, word ptr [ebx + 0x1b]
    mov dx, word ptr [ebx + 0x1d]
    shl ecx, 2
    shl eax, 2
    mov word ptr [ebx + 0x19], cx
    add edx, edx
    mov word ptr [ebx + 0x1b], ax
    mov word ptr [ebx + 0x1d], dx
move_at_200f:
    mov byte ptr [ebx + 0x11], 0x40
    mov byte ptr [ebx + 0x12], 0x40
    mov byte ptr [ebx + 0x13], 0
    mov byte ptr [ebx + 0x14], 0
    mov word ptr [ebx + 0x15], di
    call HeadRun_
    inc eax
    movsx ecx, si
    mov word ptr [ebx + 0x25], ax
    {noimm8s} mov eax, 3
    mov byte ptr [ebx + 0x10], 0x28
    call GrabTimeSlot_
    mov ax, word ptr [ebx + 0x25]
    {noimm8s} or ecx, 0xd0000
    dec eax
    mov edx, ecx
    cwde
    {noimm8s} mov word ptr [ebx + 0x29], 0xffff
    call AddRunRec_
    mov word ptr [ebx + 0x1f], ax
    mov edx, ecx
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + 0x27], ax
    mov eax, ecx
move_at_206f:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
FuncCreatureChunk_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl move_at_209a
    movsx eax, di
    {noimm8s} cmp eax, 0x1000
    jl move_at_20b0
move_at_209a:
    {noimm8s} mov ecx, 0x665
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 757
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 764
    xor eax, eax
    call __assert_
move_at_20b0:
    mov eax, esi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x20000
    {disp32} jb move_at_11a8
    {disp32} ja move_at_11a8
    movsx ebp, di
    mov eax, ebp
    imul esi, ebp, 0x2b
    call Gravity_
    mov ax, word ptr [esi + _sprite + 33]
    movsx edx, ax
    push 1
    mov eax, edx
    {noimm8s} push 0xfffff600
    shl eax, 3
    {noimm8s} push 0xa00
    add eax, edx
    movsx ecx, word ptr [esi + _sprite + 29]
    shl eax, 2
    movsx ebx, word ptr [esi + _sprite + 27]
    add eax, edx
    shl ebx, 0xa
    mov dword ptr [esp + 0xc], eax
    movsx edx, word ptr [esi + _sprite + 25]
    mov al, byte ptr [eax + _sector + 28]
    shl edx, 0xa
    mov byte ptr [esi + _sprite + 15], al
    mov eax, ebp
    call movesprite_
    mov ecx, dword ptr [esp]
    mov edx, dword ptr [esi + _sprite + 8]
    mov ebp, dword ptr [ecx + _sector + 16]
    mov ebx, eax
    cmp edx, ebp
    jl move_at_2175
    mov dx, word ptr [esi + _sprite + 33]
    movsx edx, dx
    xor ebx, eax
    mov eax, edx
    mov word ptr [esi + _sprite + 29], bx
    shl eax, 3
    mov word ptr [esi + _sprite + 27], bx
    add eax, edx
    mov word ptr [esi + _sprite + 25], bx
    mov eax, dword ptr [edx + eax*4 + _sector + 16]
    mov dword ptr [esi + _sprite + 8], eax
    jmp move_at_218d
move_at_2175:
    test eax, eax
    {disp32} je move_at_11a8
    {noimm8s} test eax, 0x20000
    je move_at_21d7
    {noimm8s} mov word ptr [esi + _sprite + 12], 0x8000
move_at_218d:
    movsx ebp, di
    imul esi, ebp, 0x2b
    movsx eax, word ptr [esi + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [esi + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [esi + _sprite + 39]
    xor edx, edx
    call SubRunRec_
    mov eax, ebp
    xor ecx, ecx
    call changespritestat_
    mov word ptr [esi + _sprite + 39], cx
    mov word ptr [esi + _sprite + 37], cx
    {disp32} jmp move_at_11a8
move_at_21d7:
    mov ebp, eax
    {noimm8s} and ebp, 0x3c000
    {noimm8s} cmp ebp, 0xc000
    jb move_at_21fa
    jbe move_at_2207
    {noimm8s} cmp ebp, 0x10000
    {disp32} je move_at_228f
    {disp32} jmp move_at_11a8
move_at_21fa:
    {noimm8s} cmp ebp, 0x8000
    je move_at_2218
    {disp32} jmp move_at_11a8
move_at_2207:
    {noimm8s} and eax, 0x3fff
    imul ebx, eax, 0x2b
    mov bx, word ptr [ebx + _sprite + 23]
    jmp move_at_2225
move_at_2218:
    and bh, 0x3f
    movsx eax, bx
    call GetWallNormal_
    mov ebx, eax
move_at_2225:
    movsx esi, di
    imul esi, esi, 0x2b
    movsx eax, word ptr [esi + _sprite + 25]
    sar eax, 0xa
    imul eax, eax
    movsx edx, word ptr [esi + _sprite + 27]
    sar edx, 0xa
    imul edx, edx
    add eax, edx
    sar eax, 8
    call lsqrt_
    mov edx, eax
    movsx eax, bx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    sar edx, 1
    mov ax, word ptr [eax*2 + _sintable]
    imul eax, edx
    and bh, 7
    mov word ptr [esi + _sprite + 25], ax
    movsx eax, bx
    mov cx, word ptr [eax*2 + _sintable]
    imul edx, ecx
    mov word ptr [esi + _sprite + 27], dx
    {disp32} jmp move_at_11a8
move_at_228f:
    mov dx, word ptr [esi + _sprite + 25]
    mov bx, word ptr [esi + _sprite + 27]
    mov ax, word ptr [esi + _sprite + 29]
    sar dx, 1
    sar bx, 1
    mov word ptr [esi + _sprite + 25], dx
    neg eax
    mov word ptr [esi + _sprite + 27], bx
    mov word ptr [esi + _sprite + 29], ax
    {disp32} jmp move_at_11a8
UpdateEnemy_:
    push edx
    mov dx, word ptr [eax]
    test dx, dx
    jge move_at_22d3
    mov eax, edx
    pop edx
    ret
move_at_22d3:
    movsx edx, dx
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 12]
    {noimm8s} and edx, 0x101
    movsx edx, dx
    test edx, edx
    jne move_at_22f2
    {noimm8s} mov word ptr [eax], 0xffff
move_at_22f2:
    mov ax, word ptr [eax]
    pop edx
    ret
ps_module_end:
