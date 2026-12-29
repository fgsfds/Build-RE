# Reconstructed grenade.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitGrenades_:
    push edx
    xor edx, edx
    xor eax, eax
    mov dword ptr [_nGrenadeCount], edx
    jmp grenade_at_0016
grenade_at_000d:
    mov word ptr [edx*2 + _GrenadeFree], ax
    inc eax
grenade_at_0016:
    movsx edx, ax
    cmp edx, 0x32
    jl grenade_at_000d
grenade_at_001e:
    mov dword ptr [_nGrenadesFree], edx
    pop edx
    ret
GrabGrenade_:
    push edx
    mov edx, dword ptr [_nGrenadesFree]
    dec edx
    mov ax, word ptr [edx*2 + _GrenadeFree]
    jmp grenade_at_001e
DestroyGrenade_:
    push ebx
    push edx
    mov ebx, eax
    movsx edx, ax
    shl edx, 5
    movsx eax, word ptr [edx + _GrenadeList + 6]
    call DoSubRunRec_
    movsx eax, word ptr [edx + _GrenadeList + 8]
    call SubRunRec_
    movsx eax, word ptr [edx + _GrenadeList + 4]
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 37]
    dec eax
    cwde
    call DoSubRunRec_
    movsx eax, word ptr [edx + _GrenadeList + 4]
    call mydeletesprite_
    mov edx, dword ptr [_nGrenadesFree]
    inc edx
    mov word ptr [edx*2 + _nPlayerGrenade + 14], bx
    mov dword ptr [_nGrenadesFree], edx
    pop edx
    pop ebx
    ret
BounceGrenade_:
    push ebx
    push ecx
    push esi
    cwde
    shl eax, 5
    sar dword ptr [eax + _GrenadeList + 16], 1
    movsx ebx, dx
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    movsx ebx, word ptr [ebx*2 + _sintable]
    mov ecx, dword ptr [eax + _GrenadeList + 16]
    sar ebx, 5
    imul ebx, ecx
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    mov esi, dword ptr [eax + _GrenadeList + 16]
    sar edx, 5
    imul edx, esi
    mov dword ptr [eax + _GrenadeList + 20], ebx
    mov dword ptr [eax + _GrenadeList + 24], edx
    movsx edx, word ptr [eax + _GrenadeList + 4]
    xor eax, eax
    mov ax, word ptr [_StaticSound + 6]
    call D3PlayFX_
    pop esi
    pop ecx
    pop ebx
    ret
ThrowGrenade_:
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    push ecx
    movsx edx, ax
    lea eax, [edx + edx]
    mov di, word ptr [eax + _nPlayerGrenade]
    test di, di
    jge grenade_at_0128
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp grenade_at_0326
grenade_at_0128:
    movsx ebx, di
    shl ebx, 5
    shl edx, 6
    mov bx, word ptr [ebx + _GrenadeList + 4]
    mov dx, word ptr [edx + _PlayerList + 6]
    mov dword ptr [esp + 0x10], ebx
    movsx ebx, dx
    imul ebx, ebx, 0x2b
    mov ax, word ptr [eax + _nPlayerViewSect]
    mov dword ptr [esp + 0x14], edx
    movsx ebp, word ptr [esp + 0x10]
    movsx edx, ax
    mov eax, ebp
    mov si, word ptr [ebx + _sprite + 23]
    call mychangespritesect_
    imul eax, ebp, 0x2b
    mov edx, dword ptr [ebx + _sprite]
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [ebx + _sprite + 4]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [ebx + _sprite + 8]
    mov dword ptr [eax + _sprite + 8], edx
    test si, si
    jge grenade_at_019d
    mov si, word ptr [ebx + _sprite + 23]
grenade_at_019d:
    movsx ebp, word ptr [esp + 0x10]
    imul eax, ebp, 0x2b
    and byte ptr [eax + _sprite + 13], 0x7f
    mov edx, dword ptr [esp + 0x28]
    mov word ptr [eax + _sprite + 23], si
    {noimm8s} cmp edx, 0xfffff448
    jge grenade_at_01e8
    movsx edx, di
    shl edx, 5
    xor ebp, ebp
    mov dword ptr [edx + _GrenadeList + 16], ebp
    movsx edx, word ptr [esp + 0x14]
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 29]
    mov word ptr [eax + _sprite + 29], dx
    {disp32} jmp grenade_at_02a8
grenade_at_01e8:
    movsx edx, di
    mov ebx, edx
    {noimm8s} mov ecx, 0x5a
    shl ebx, 5
    mov dword ptr [esp + 0xc], edx
    movsx edx, word ptr [ebx + _GrenadeList + 14]
    sub ecx, edx
    movsx edx, word ptr [esp + 4]
    mov edx, dword ptr [edx*4 + _totalvel]
    shl edx, 5
    mov dword ptr [esp + 8], edx
    mov edx, ecx
    imul edx, ecx
    mov ecx, dword ptr [esp + 8]
    add edx, ecx
    mov dword ptr [ebx + _GrenadeList + 16], edx
    mov edx, dword ptr [esp + 0x28]
    shl edx, 6
    neg edx
    {noimm8s} sub edx, 0x1100
    mov word ptr [eax + _sprite + 29], dx
    movsx eax, word ptr [esp + 0x14]
    imul eax, eax, 0x2b
    movsx ebx, byte ptr [eax + _sprite + 16]
    movsx eax, si
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    shl ebx, 3
    movsx edx, word ptr [eax*2 + _sintable]
    imul edx, ebx
    mov eax, esi
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    imul ebx, eax
    push 1
    push 0
    push 0
    mov ecx, dword ptr [esp + 0xc]
    mov eax, ebp
    call movesprite_
    mov edx, eax
    test ah, 0x80
    je grenade_at_02a8
    and dh, 0x3f
    movsx eax, dx
    call GetWallNormal_
    mov esi, eax
    movsx edx, ax
    mov eax, dword ptr [esp + 0xc]
    call BounceGrenade_
grenade_at_02a8:
    movsx edx, si
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx eax, di
    movsx edx, word ptr [edx*2 + _sintable]
    shl eax, 5
    sar edx, 4
    mov dword ptr [eax + _GrenadeList + 20], edx
    mov edx, dword ptr [eax + _GrenadeList + 16]
    mov ebx, dword ptr [eax + _GrenadeList + 20]
    imul ebx, edx
    {noimm8s} and esi, 0x7ff
    movsx edx, si
    movsx edx, word ptr [edx*2 + _sintable]
    mov dword ptr [eax + _GrenadeList + 20], ebx
    sar edx, 4
    mov dword ptr [eax + _GrenadeList + 24], edx
    mov edx, dword ptr [eax + _GrenadeList + 16]
    mov ebx, dword ptr [eax + _GrenadeList + 24]
    imul ebx, edx
    mov dword ptr [eax + _GrenadeList + 24], ebx
    movsx eax, word ptr [esp + 4]
    {noimm8s} mov word ptr [eax*2 + _nPlayerGrenade], 0xffff
    movsx eax, word ptr [esp + 0x10]
grenade_at_0326:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
BuildGrenade_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    cmp dword ptr [_nGrenadesFree], 0
    jne grenade_at_034d
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp grenade_at_052c
grenade_at_034d:
    call GrabGrenade_
    mov dword ptr [esp + 8], eax
    movsx eax, si
    mov edi, eax
    {noimm8s} mov edx, 0xc9
    shl edi, 6
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov di, word ptr [edi + _PlayerList + 6]
    call insertsprite_
    mov dword ptr [esp + 4], eax
    test ax, ax
    jl grenade_at_0388
    cwde
    {noimm8s} cmp eax, 0x1000
    jl grenade_at_039e
grenade_at_0388:
    {noimm8s} mov ecx, 0xb1
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6012
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6022
    xor eax, eax
    call __assert_
grenade_at_039e:
    movsx ebx, di
    imul ebx, ebx, 0x2b
    movsx eax, word ptr [esp + 4]
    mov dword ptr [esp], eax
    imul edx, eax, 0x2b
    mov eax, dword ptr [ebx + _sprite]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ebx + _sprite + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, dword ptr [ebx + _sprite + 8]
    {noimm8s} sub eax, 0xf00
    mov dword ptr [edx + _sprite + 8], eax
    mov ah, 0xc0
    movsx ebp, si
    mov byte ptr [edx + _sprite + 14], ah
    mov eax, ebp
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    mov cl, 0x14
    mov byte ptr [edx + _sprite + 17], cl
    {noimm8s} mov ebx, 0xffff8000
    mov byte ptr [edx + _sprite + 18], cl
    {noimm8s} mov ecx, 1
    mov word ptr [edx + _sprite + 12], bx
    xor bl, bl
    mov word ptr [edx + _sprite + 21], cx
    mov byte ptr [edx + _sprite + 15], bl
    mov byte ptr [edx + _sprite + 16], 0x1e
    mov byte ptr [edx + _sprite + 19], bl
    mov byte ptr [edx + _sprite + 20], bl
    mov ax, word ptr [eax + _sprite + 23]
    xor bh, bh
    mov word ptr [edx + _sprite + 23], ax
    mov word ptr [edx + _sprite + 27], bx
    mov word ptr [edx + _sprite + 31], di
    xor eax, eax
    mov word ptr [edx + _sprite + 25], ax
    xor edi, edi
    mov word ptr [edx + _sprite + 29], ax
    call HeadRun_
    add eax, ecx
    mov word ptr [edx + _sprite + 39], di
    movsx edi, word ptr [esp + 8]
    {noimm8s} mov ecx, 0x5a
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    mov ebx, edi
    mov word ptr [edx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    shl ebx, 5
    call GrabTimeSlot_
    xor eax, eax
    mov word ptr [ebx + _GrenadeList + 14], cx
    {noimm8s} mov ecx, 0x10
    mov word ptr [ebx + _GrenadeList + 2], ax
    {noimm8s} mov eax, 0xffffffff
    mov word ptr [ebx + _GrenadeList], cx
    mov dx, word ptr [edx + _sprite + 37]
    mov dword ptr [ebx + _GrenadeList + 16], eax
    mov eax, dword ptr [esp + 4]
    dec edx
    mov word ptr [ebx + _GrenadeList + 4], ax
    xor eax, eax
    mov ecx, edi
    mov word ptr [ebx + _GrenadeList + 10], ax
    {noimm8s} or ecx, 0xf0000
    mov word ptr [ebx + _GrenadeList + 12], ax
    movsx eax, dx
    mov edx, ecx
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _GrenadeList + 6], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov edx, dword ptr [esp + 8]
    mov word ptr [ebx + _GrenadeList + 8], ax
    mov word ptr [edi*2 + _nGrenadePlayer], si
    mov eax, dword ptr [esp]
    mov word ptr [ebp*2 + _nPlayerGrenade], dx
grenade_at_052c:
    add esp, 0xc
grenade_at_052f:
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ExplodeGrenade_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov edi, eax
    movsx edx, ax
    mov eax, edx
    mov dx, word ptr [edx*2 + _nGrenadePlayer]
    shl eax, 5
    mov dword ptr [esp + 0x10], edx
    {noimm8s} mov edx, 1
    mov bx, word ptr [eax + _GrenadeList + 4]
    mov word ptr [eax + _GrenadeList + 12], dx
    movsx eax, bx
    imul eax, eax, 0x2b
    mov dword ptr [esp + 8], ebx
    movsx ebx, word ptr [eax + _sprite + 33]
    mov dx, word ptr [ebx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je grenade_at_05a2
    {noimm8s} mov edx, 0x4b
    {noimm8s} mov ebx, 0x3c
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0xc], ebx
    jmp grenade_at_05f2
grenade_at_05a2:
    mov esi, ebx
    shl esi, 3
    add esi, ebx
    mov eax, dword ptr [eax + _sprite + 8]
    cmp eax, dword ptr [ebx + esi*4 + _sector + 16]
    jge grenade_at_05d6
    {noimm8s} mov eax, 0xc8
    {noimm8s} mov esi, 0x24
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 6047
    mov dword ptr [esp + 4], esi
    call MonoOut_
    jmp grenade_at_05f2
grenade_at_05d6:
    {noimm8s} mov ebx, 0x22
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 6056
    {noimm8s} mov ecx, 0x96
    call MonoOut_
    mov dword ptr [esp + 4], ebx
    mov dword ptr [esp + 0xc], ecx
grenade_at_05f2:
    movsx eax, di
    shl eax, 5
    cmp dword ptr [eax + _GrenadeList + 16], 0
    {disp32} jge grenade_at_06a4
    movsx ebx, word ptr [esp + 0x10]
    shl ebx, 6
    mov ax, word ptr [ebx + _PlayerList + 6]
    movsx esi, ax
    imul esi, esi, 0x2b
    mov ax, word ptr [esi + _sprite + 23]
    movsx ecx, word ptr [esp + 8]
    mov dword ptr [esp], eax
    imul eax, ecx, 0x2b
    mov edx, dword ptr [esi + _sprite + 8]
    mov dword ptr [eax + _sprite + 8], edx
    movsx edx, word ptr [esp]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebp, dword ptr [esi + _sprite]
    sar edx, 5
    add edx, ebp
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [esp]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebp, dword ptr [esi + _sprite + 4]
    sar edx, 5
    add edx, ebp
    mov dword ptr [eax + _sprite + 4], edx
    mov eax, ecx
    movsx edx, word ptr [esi + _sprite + 33]
    call changespritesect_
    cmp word ptr [ebx + _PlayerList + 12], 0
    jne grenade_at_06a4
    {noimm8s} mov word ptr [ebx + _PlayerList], 1
grenade_at_06a4:
    movsx edx, word ptr [esp + 0x10]
    mov bx, word ptr [edx*2 + _nPlayerDouble]
    mov ax, word ptr [_BulletInfo + 128]
    test bx, bx
    jle grenade_at_06be
    add eax, eax
grenade_at_06be:
    movsx esi, word ptr [esp + 8]
    movsx edx, ax
    mov eax, esi
    imul esi, esi, 0x2b
    movsx ebx, word ptr [_BulletInfo + 144]
    call RadialDamageEnemy_
    push 4
    movsx eax, word ptr [esp + 0x10]
    push eax
    movsx eax, word ptr [esi + _sprite + 33]
    xor ebx, ebx
    push eax
    mov eax, dword ptr [esi + _sprite + 8]
    mov edx, dword ptr [esi + _sprite + 4]
    push eax
    mov ecx, dword ptr [esi + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push edx
    movsx edx, word ptr [esp + 0x18]
    call BuildAnim_
    {noimm8s} push 0x80
    mov ax, word ptr [esi + _sprite + 33]
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    cwde
    call AddFlash_
    movsx eax, di
    {noimm8s} mov word ptr [eax*2 + _nGrenadePlayer], 0xffff
    call DestroyGrenade_
    add esp, 0x14
    {disp32} jmp grenade_at_052f
FuncGrenade_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    movsx eax, bx
    mov eax, dword ptr [eax*8 + _RunData]
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 8], eax
    test eax, eax
    jl grenade_at_076f
    cmp eax, 0x32
    jl grenade_at_0785
grenade_at_076f:
    {noimm8s} mov ecx, 0x14a
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6012
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6066
    xor eax, eax
    call __assert_
grenade_at_0785:
    mov ecx, dword ptr [esp + 8]
    shl ecx, 5
    mov dx, word ptr [ecx + _GrenadeList + 12]
    mov di, word ptr [ecx + _GrenadeList + 4]
    test dx, dx
    je grenade_at_07a8
    mov dx, word ptr [_SeqOffsets + 68]
    jmp grenade_at_07b6
grenade_at_07a8:
    mov dx, word ptr [_SeqOffsets + 66]
    add dx, word ptr [ecx + _GrenadeList + 10]
grenade_at_07b6:
    mov eax, esi
    mov ecx, dword ptr [esp + 8]
    {noimm8s} and eax, 0x7f0000
    shl ecx, 5
    {noimm8s} cmp eax, 0x90000
    jb grenade_at_07e1
    {disp32} jbe grenade_at_0aa7
    {noimm8s} cmp eax, 0xa0000
    {disp32} je grenade_at_0ac6
    {disp32} jmp grenade_at_0afc
grenade_at_07e1:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne grenade_at_0afc
    movsx eax, word ptr [ecx + _GrenadeList + 2]
    movsx esi, dx
    sar eax, 8
    mov edx, esi
    movsx ebp, ax
    movsx eax, di
    mov ebx, ebp
    mov dword ptr [esp], eax
    call MoveSequence_
    mov edx, ebp
    mov eax, esi
    mov ebp, dword ptr [esp]
    call GetSeqPicnum2_
    imul edx, ebp, 0x2b
    mov word ptr [edx + _sprite + 21], ax
    mov dx, word ptr [ecx + _GrenadeList + 14]
    dec dx
    mov word ptr [ecx + _GrenadeList + 14], dx
    jne grenade_at_08a0
    mov eax, dword ptr [esp + 8]
    mov ebp, dword ptr [ecx + _GrenadeList + 16]
    mov ax, word ptr [eax*2 + _nGrenadePlayer]
    test ebp, ebp
    jge grenade_at_0891
    cwde
    mov ecx, eax
    shl ecx, 6
    mov word ptr [ecx + _PlayerList + 58], dx
    mov word ptr [ecx + _PlayerList + 52], dx
    cmp word ptr [ecx + _PlayerList + 40], 0
    je grenade_at_0872
    xor esi, esi
    mov word ptr [ecx + _PlayerList + 54], si
    jmp grenade_at_0891
grenade_at_0872:
    call SelectNewWeapon_
    mov ax, word ptr [ecx + _PlayerList + 56]
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [ecx + _PlayerList + 50], ax
    mov word ptr [ecx + _PlayerList + 56], bx
grenade_at_0891:
    movsx eax, word ptr [esp + 8]
    call ExplodeGrenade_
    {disp32} jmp grenade_at_0b10
grenade_at_08a0:
    cmp dword ptr [ecx + _GrenadeList + 16], 0
    {disp32} jl grenade_at_0b10
    mov ax, word ptr [ecx + _GrenadeList]
    mov dx, word ptr [ecx + _GrenadeList + 2]
    add edx, eax
    movsx ebp, dx
    lea eax, [esi + esi]
    sar ebp, 8
    mov word ptr [ecx + _GrenadeList + 2], dx
    test ebp, ebp
    jge grenade_at_08e6
    mov ax, word ptr [eax + _SeqSize]
    shl eax, 8
    add edx, eax
    mov word ptr [ecx + _GrenadeList + 2], dx
    jmp grenade_at_0913
grenade_at_08e6:
    movsx eax, word ptr [eax + _SeqSize]
    cmp ebp, eax
    jl grenade_at_0913
    mov bx, word ptr [ecx + _GrenadeList + 12]
    test bx, bx
    je grenade_at_090c
    movsx eax, word ptr [esp + 8]
    call DestroyGrenade_
    {disp32} jmp grenade_at_0b10
grenade_at_090c:
    mov word ptr [ecx + _GrenadeList + 2], bx
grenade_at_0913:
    mov esi, dword ptr [esp + 8]
    shl esi, 5
    cmp word ptr [esi + _GrenadeList + 12], 0
    {disp32} jne grenade_at_0b10
    movsx ebp, di
    imul edi, ebp, 0x2b
    movsx eax, word ptr [edi + _sprite + 29]
    mov dword ptr [esp + 4], eax
    mov eax, ebp
    call Gravity_
    movsx eax, byte ptr [edi + _sprite + 16]
    push 1
    sar eax, 1
    push eax
    movsx ecx, word ptr [edi + _sprite + 29]
    mov ebx, dword ptr [esi + _GrenadeList + 24]
    push eax
    mov edx, dword ptr [esi + _GrenadeList + 20]
    mov eax, ebp
    call movesprite_
    mov ebx, eax
    test eax, eax
    {disp32} je grenade_at_0b10
    {noimm8s} test eax, 0x20000
    {disp32} je grenade_at_0a50
    cmp dword ptr [esp + 4], 0
    {disp32} je grenade_at_0a06
    movsx eax, word ptr [edi + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectDamage]
    test ax, ax
    {disp32} jg grenade_at_0891
    mov ax, word ptr [_totalmoves]
    xor ah, ah
    mov word ptr [esi + _GrenadeList], ax
    xor eax, eax
    mov edx, ebp
    mov ax, word ptr [_StaticSound + 6]
    call D3PlayFX_
    mov eax, dword ptr [esp + 4]
    sar eax, 1
    neg eax
    mov word ptr [edi + _sprite + 29], ax
    cwde
    {noimm8s} cmp eax, 0xfffffb00
    jle grenade_at_0a06
    xor eax, eax
    mov edx, ebp
    mov ax, word ptr [_StaticSound + 10]
    xor ecx, ecx
    call D3PlayFX_
    mov word ptr [esi + _GrenadeList], cx
    {noimm8s} mov eax, 1
    mov word ptr [esi + _GrenadeList + 2], cx
    mov word ptr [edi + _sprite + 29], cx
    mov word ptr [esi + _GrenadeList + 10], ax
grenade_at_0a06:
    call RandomByte_
    {noimm8s} mov edx, 0xff
    mov ecx, dword ptr [esp + 8]
    add eax, eax
    shl ecx, 5
    sub edx, eax
    mov eax, dword ptr [ecx + _GrenadeList + 20]
    mov esi, dword ptr [ecx + _GrenadeList + 20]
    sar eax, 4
    mov edi, dword ptr [ecx + _GrenadeList + 24]
    sub esi, eax
    mov eax, dword ptr [ecx + _GrenadeList + 24]
    mov word ptr [ecx + _GrenadeList], dx
    sar eax, 4
    mov dword ptr [ecx + _GrenadeList + 20], esi
    sub edi, eax
    mov dword ptr [ecx + _GrenadeList + 24], edi
grenade_at_0a50:
    mov eax, ebx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jb grenade_at_0a95
    and bh, 0x3f
    mov edx, ebx
    {noimm8s} cmp eax, 0x8000
    jbe grenade_at_0a80
    {noimm8s} cmp eax, 0xc000
    jne grenade_at_0a95
    movsx eax, bx
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 23]
    jmp grenade_at_0a88
grenade_at_0a80:
    movsx eax, bx
    call GetWallNormal_
grenade_at_0a88:
    movsx edx, ax
    movsx eax, word ptr [esp + 8]
    call BounceGrenade_
grenade_at_0a95:
    mov eax, dword ptr [esp + 8]
    shl eax, 5
    xor ebx, ebx
    mov word ptr [eax + _GrenadeList + 2], bx
    jmp grenade_at_0b10
grenade_at_0aa7:
    movsx eax, word ptr [ecx + _GrenadeList + 2]
    movsx edx, dx
    sar eax, 8
    {noimm8s} mov ecx, 1
    movsx ebx, ax
    movsx eax, si
    call PlotSequence_
    jmp grenade_at_0b10
grenade_at_0ac6:
    cmp di, word ptr [_nRadialSpr]
    je grenade_at_0b10
    cmp word ptr [ecx + _GrenadeList + 12], 0
    jne grenade_at_0b10
    movsx eax, di
    call CheckRadialDamage_
    {noimm8s} cmp eax, 0x118
    jle grenade_at_0b10
    {noimm8s} mov eax, 4
    call RandomSize_
    inc eax
    mov word ptr [ecx + _GrenadeList + 14], ax
    jmp grenade_at_0b10
grenade_at_0afc:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 6103
    call DebugOut_
    add esp, 8
grenade_at_0b10:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
