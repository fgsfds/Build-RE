# Reconstructed gun.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
RestoreMinAmmo_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push eax
    xor edx, edx
    xor eax, eax
gun_at_000a:
    cmp edx, 4
    je gun_at_0046
    movsx esi, word ptr [esp]
    {noimm8s} mov ebx, 1
    mov cl, dl
    movsx edi, word ptr [esi*2 + _nPlayerWeapons]
    shl ebx, cl
    test edi, ebx
    je gun_at_0046
    mov ebx, esi
    shl ebx, 6
    add ebx, eax
    mov cx, word ptr [eax + _nMinAmmo]
    cmp cx, word ptr [ebx + _PlayerList + 32]
    jle gun_at_0046
    mov word ptr [ebx + _PlayerList + 32], cx
gun_at_0046:
    inc edx
    add eax, 2
    cmp edx, 7
    jl gun_at_000a
    movsx eax, word ptr [esp]
    call CheckClip_
    add esp, 4
    {disp32} jmp gun_at_11e5
FillWeapons_:
    push ebx
    push ecx
    push edx
    push edi
    mov ecx, eax
    {noimm8s} push OFFSET FLAT:__nullarea + 3380
    {noimm8s} mov edx, 0xffffffff
    cwde
    {noimm8s} push 0x96
    {noimm8s} mov edi, 0x63
    mov word ptr [eax*2 + _nPlayerWeapons], dx
    call StatusMessage_
    add esp, 8
    xor edx, edx
    jmp gun_at_00ad
gun_at_008f:
    mov ebx, eax
    shl ebx, 6
    cmp word ptr [ebx + _WeaponInfo + 30], 0
    je gun_at_00ac
    movsx ebx, cx
    shl ebx, 6
    mov word ptr [ebx + eax*2 + _PlayerList + 32], di
gun_at_00ac:
    inc edx
gun_at_00ad:
    movsx eax, dx
    cmp eax, 7
    jl gun_at_008f
    movsx ebx, cx
    mov eax, ebx
    call CheckClip_
    cmp ebx, dword ptr [_nLocalPlayer]
    jne gun_at_00de
    shl ebx, 6
    movsx eax, word ptr [ebx + _PlayerList + 50]
    movsx eax, word ptr [ebx + eax*2 + _PlayerList + 32]
    call SetCounter_
gun_at_00de:
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
ResetPlayerWeapons_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    xor eax, eax
    jmp gun_at_00ff
gun_at_00ee:
    movsx ebx, cx
    xor esi, esi
    shl ebx, 6
    inc eax
    mov word ptr [ebx + edx*2 + _PlayerList + 32], si
gun_at_00ff:
    movsx edx, ax
    cmp edx, 7
    jl gun_at_00ee
    movsx ebx, cx
    mov edx, ebx
    shl edx, 6
    xor edi, edi
    mov word ptr [edx + _PlayerList + 50], di
    mov word ptr [edx + _PlayerList + 58], di
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [edx + _PlayerList + 52], di
    {noimm8s} mov edi, 1
    mov word ptr [ebx*2 + _nPlayerGrenade], si
    mov word ptr [ebx*2 + _nPlayerWeapons], di
    {disp32} jmp gun_at_11e5
InitWeapons_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x10
    {noimm8s} mov eax, OFFSET FLAT:_nPlayerGrenade
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x64
    {noimm8s} mov eax, OFFSET FLAT:_nGrenadePlayer
    xor edx, edx
gun_at_0164:
    call memset_
    pop edx
    pop ebx
    ret
SetNewWeapon_:
    push ebx
    push ecx
    push esi
    push edi
    mov esi, eax
    mov ebx, edx
    cmp edx, 7
    jne gun_at_01b7
    cwde
    mov ecx, eax
    shl ecx, 6
    mov dx, word ptr [ecx + _PlayerList + 50]
    mov word ptr [ecx + _PlayerList + 60], dx
    xor edx, edx
    {noimm8s} mov edi, 5
    mov word ptr [ecx + _PlayerList + 54], dx
    {noimm8s} mov edx, 1
    mov word ptr [ecx + _PlayerList + 58], di
    call SetPlayerMummified_
    xor eax, eax
gun_at_01ae:
    mov word ptr [ecx + _PlayerList + 52], ax
    jmp gun_at_0212
gun_at_01b7:
    test edx, edx
    jge gun_at_01d4
    movsx ecx, ax
    mov eax, ecx
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 50]
    mov word ptr [ecx*2 + _nPlayerOldWeapon], ax
    jmp gun_at_01e7
gun_at_01d4:
    cmp edx, 4
    jne gun_at_01e7
    cwde
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 40], 0
    jle gun_at_0245
gun_at_01e7:
    movsx ecx, si
    shl ecx, 6
    movsx eax, word ptr [ecx + _PlayerList + 50]
    cmp eax, 7
    jne gun_at_0204
    xor eax, eax
    mov word ptr [ecx + _PlayerList + 50], bx
    jmp gun_at_01ae
gun_at_0204:
    cmp word ptr [ecx + _PlayerList + 54], 0
    jne gun_at_0245
    cmp ebx, eax
    je gun_at_0245
gun_at_0212:
    movsx ecx, si
    mov eax, ecx
    shl eax, 6
    mov edx, dword ptr [_nLocalPlayer]
    mov word ptr [eax + _PlayerList + 56], bx
    cmp ecx, edx
    jne gun_at_0245
    test ebx, ebx
    jl gun_at_0234
    cmp ebx, 6
    jle gun_at_0238
gun_at_0234:
    xor eax, eax
    jmp gun_at_0240
gun_at_0238:
    movsx eax, word ptr [eax + ebx*2 + _PlayerList + 32]
gun_at_0240:
    call SetCounterImmediate_
gun_at_0245:
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
SetNewWeaponImmediate_:
    push ebx
    push ecx
    mov ebx, edx
    movsx ecx, ax
    mov eax, ecx
    call SetNewWeapon_
    mov eax, ecx
    shl eax, 6
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [eax + _PlayerList + 50], bx
    mov word ptr [eax + _PlayerList + 56], dx
    xor ebx, ebx
    mov word ptr [eax + _PlayerList + 52], bx
    mov word ptr [eax + _PlayerList + 58], bx
    pop ecx
    pop ebx
    ret
SetNewWeaponIfBetter_:
    push ebx
    cwde
    mov ebx, eax
    shl ebx, 6
    movsx ebx, word ptr [ebx + _PlayerList + 50]
    cmp edx, ebx
    jle gun_at_029a
    call SetNewWeapon_
gun_at_029a:
    pop ebx
    ret
SelectNewWeapon_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov esi, eax
    {noimm8s} mov ebx, 6
    movsx edi, ax
    {noimm8s} mov edx, 0x40
    mov di, word ptr [edi*2 + _nPlayerWeapons]
gun_at_02b8:
    test dx, dx
    je gun_at_02f9
    xor ecx, ecx
    xor eax, eax
    mov cx, di
    mov ax, dx
    test ecx, eax
    je gun_at_02f3
    movsx eax, bx
    shl eax, 6
    cmp word ptr [eax + _WeaponInfo + 30], 0
    je gun_at_02f9
    movsx ecx, word ptr [eax + _WeaponInfo + 26]
    movsx eax, si
    shl eax, 6
    cmp word ptr [eax + ecx*2 + _PlayerList + 32], 0
    jne gun_at_02f9
gun_at_02f3:
    shr dx, 1
    dec ebx
    jmp gun_at_02b8
gun_at_02f9:
    test bx, bx
    jge gun_at_0300
    xor ebx, ebx
gun_at_0300:
    movsx eax, si
    mov edx, eax
    shl edx, 6
    xor esi, esi
    mov word ptr [edx + _PlayerList + 54], si
    movsx edx, bx
    call SetNewWeapon_
    {disp32} jmp gun_at_11e5
StopFiringWeapon_:
    push edx
    cwde
    shl eax, 6
    xor edx, edx
    mov word ptr [eax + _PlayerList + 54], dx
    pop edx
    ret
FireWeapon_:
    cwde
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 54], 0
    jne gun_at_0345
    {noimm8s} mov word ptr [eax + _PlayerList + 54], 1
gun_at_0345:
    ret
SetWeaponStatus_:
    push ebx
    push edx
    mov edx, dword ptr [_nLocalPlayer]
    cwde
    cmp eax, edx
    jne gun_at_0397
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 50]
    test dx, dx
    jl gun_at_0383
    movsx edx, dx
    shl edx, 6
    mov dx, word ptr [edx + _WeaponInfo + 26]
    mov word ptr [_nCounterBullet], dx
    movsx edx, dx
    mov ax, word ptr [eax + edx*2 + _PlayerList + 32]
    jmp gun_at_0391
gun_at_0383:
    {noimm8s} mov ebx, 0xffffffff
    xor eax, eax
    mov word ptr [_nCounterBullet], bx
gun_at_0391:
    cwde
    call SetCounterImmediate_
gun_at_0397:
    pop edx
    pop ebx
    ret
WeaponCanFire_:
    push ebx
    push ecx
    push edx
    movsx ebx, ax
    movsx edx, word ptr [ebx*2 + _nPlayerViewSect]
    mov dx, word ptr [edx*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je gun_at_03da
    shl ebx, 6
    movsx edx, word ptr [ebx + _PlayerList + 50]
    shl edx, 6
    cmp word ptr [edx + _WeaponInfo + 32], 0
    jne gun_at_03da
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
gun_at_03da:
    movsx edx, ax
    shl edx, 6
    movsx eax, word ptr [edx + _PlayerList + 50]
    shl eax, 6
    movsx ebx, word ptr [eax + _WeaponInfo + 26]
    mov cx, word ptr [eax + _WeaponInfo + 30]
    cmp cx, word ptr [edx + ebx*2 + _PlayerList + 32]
    setle al
    {noimm8s} and eax, 0xff
    pop edx
    pop ecx
    pop ebx
    ret
ResetSwordSeqs_:
    push ebx
    push edx
    {noimm8s} mov edx, 3
    {noimm8s} mov ebx, 7
    mov word ptr [_WeaponInfo + 6], dx
    mov word ptr [_WeaponInfo + 8], bx
    pop edx
    pop ebx
    ret
CheckCloseRange_:
    push esi
    push edi
    push ebp
    sub esp, 0x18
    mov esi, edx
    mov edi, ebx
    mov ebp, ecx
    cwde
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 6]
    movsx edx, ax
    imul edx, edx, 0x2b
    mov dx, word ptr [edx + _sprite + 23]
    movsx eax, dx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    and dh, 7
    mov bx, word ptr [eax*2 + _sintable]
    movsx eax, dx
    mov dx, word ptr [eax*2 + _sintable]
    mov eax, esp
    push eax
    lea eax, [esp + 8]
    push eax
    lea eax, [esp + 0x10]
    push eax
    lea eax, [esp + 0x1c]
    push eax
    lea eax, [esp + 0x1c]
    push eax
    lea eax, [esp + 0x28]
    push eax
    mov ecx, dword ptr [esp + 0x40]
    push 0
    movsx eax, dx
    movsx ecx, word ptr [ecx]
    push eax
    movsx eax, bx
    mov edx, dword ptr [edi]
    push eax
    {disp8} mov ebx, dword ptr [ebp]
    mov eax, dword ptr [esi]
    call hitscan_
    movsx eax, word ptr [_sintable + 300]
    sar eax, 3
    mov edx, dword ptr [esi]
    mov ecx, eax
    mov eax, dword ptr [esp + 8]
    mov ebx, dword ptr [edi]
    sub eax, edx
    mov edx, dword ptr [esp + 4]
    sub edx, ebx
    mov ebx, eax
    imul ebx, eax
    mov eax, edx
    imul eax, edx
    add eax, ebx
    movsx edx, cx
    call ksqrt_
    cmp eax, edx
    jge gun_at_0518
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [edi], eax
    mov eax, dword ptr [esp]
    {disp8} mov dword ptr [ebp], eax
    mov edx, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x14]
    mov word ptr [edx], ax
    movsx eax, word ptr [esp + 0x10]
    cmp eax, -1
    jle gun_at_0509
    or ah, 0xc0
    jmp gun_at_051a
gun_at_0509:
    movsx eax, word ptr [esp + 0xc]
    cmp eax, -1
    jle gun_at_0518
    or ah, 0x80
    jmp gun_at_051a
gun_at_0518:
    xor eax, eax
gun_at_051a:
    add esp, 0x18
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 4
CheckClip_:
    push edx
    movsx edx, ax
    lea eax, [edx + edx]
    cmp word ptr [eax + _nPlayerClip], 0
    jg gun_at_0556
    shl edx, 6
    mov dx, word ptr [edx + _PlayerList + 36]
    mov word ptr [eax + _nPlayerClip], dx
    movsx edx, dx
    cmp edx, 0x63
    jle gun_at_0556
    {noimm8s} mov word ptr [eax + _nPlayerClip], 0x63
gun_at_0556:
    pop edx
    ret
gun_dispatch_0558:
    .long gun_at_07ae
gun_dispatch_055c:
    .long gun_at_07c1
gun_dispatch_0560:
    .long gun_at_088b
gun_dispatch_0564:
    .long gun_at_09c9
gun_dispatch_0568:
    .long gun_at_0b4b
gun_dispatch_056c:
    .long gun_at_0b56
gun_dispatch_0570:
    .long gun_at_088b
gun_dispatch_0574:
    .long gun_at_088b
gun_dispatch_0578:
    .long gun_at_088b
gun_dispatch_057c:
    .long gun_at_09c9
gun_dispatch_0580:
    .long gun_at_09c9
gun_dispatch_0584:
    .long gun_at_09c9
gun_dispatch_0588:
    .long gun_at_0e23
gun_dispatch_058c:
    .long gun_at_1075
gun_dispatch_0590:
    .long gun_at_1067
gun_dispatch_0594:
    .long gun_at_1015
gun_dispatch_0598:
    .long gun_at_0f75
gun_dispatch_059c:
    .long gun_at_0fa3
gun_dispatch_05a0:
    .long gun_at_10fb
gun_dispatch_05a4:
    .long gun_at_10cf
MoveWeapons_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x4c
    mov esi, eax
    cwde
    movsx eax, word ptr [eax*2 + _nPlayerViewSect]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    mov dword ptr [esp + 0x38], eax
    test ax, ax
    je gun_at_05df
    test byte ptr [_totalmoves], 1
    {disp32} jne gun_at_11e1
gun_at_05df:
    mov bx, word ptr [_nPilotLightFrame]
    inc ebx
    mov cx, word ptr [_nPilotLightCount]
    mov word ptr [_nPilotLightFrame], bx
    cmp bx, cx
    jl gun_at_0603
    xor edi, edi
    mov word ptr [_nPilotLightFrame], di
gun_at_0603:
    movsx eax, si
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 54], 0
    je gun_at_061b
    cmp word ptr [esp + 0x38], 0
    je gun_at_0628
gun_at_061b:
    movsx eax, si
    xor ecx, ecx
    mov word ptr [eax*2 + _nTemperature], cx
gun_at_0628:
    movsx ebx, si
    mov eax, ebx
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 6]
    mov di, word ptr [eax + _PlayerList + 50]
    mov dword ptr [esp + 0x30], edx
    movsx edx, di
    cmp edx, -1
    jge gun_at_0689
    movsx edx, word ptr [eax + _PlayerList + 56]
    cmp edx, -1
    {disp32} je gun_at_11e1
    mov dx, word ptr [eax + _PlayerList + 56]
    xor ebx, ebx
    mov word ptr [eax + _PlayerList + 50], dx
    mov word ptr [eax + _PlayerList + 58], bx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [eax + _PlayerList + 52], bx
    mov word ptr [eax + _PlayerList + 56], si
    {disp32} jmp gun_at_11e1
gun_at_0689:
    movsx eax, word ptr [eax + _PlayerList + 58]
    shl edx, 6
    add eax, eax
    mov cx, word ptr [edx + _WeaponInfo]
    add edx, eax
    movsx eax, cx
    mov dword ptr [esp + 0x24], ecx
    mov ax, word ptr [eax*2 + _SeqOffsets]
    add ax, word ptr [edx + _WeaponInfo + 2]
    mov dx, word ptr [ebx*2 + _nPlayerDouble]
    mov dword ptr [esp + 0x28], eax
    test dx, dx
    setg al
    xor ah, ah
    inc eax
    mov dword ptr [esp + 0x48], eax
    dec eax
    mov word ptr [_frames], ax
gun_at_06d4:
    movsx ecx, si
    movsx edx, word ptr [esp + 0x28]
    shl ecx, 6
    movsx eax, word ptr [esp + 0x30]
    movsx ebx, word ptr [ecx + _PlayerList + 52]
    call MoveSequence_
    mov edx, dword ptr [_WeaponInfo + 704]
    mov ax, word ptr [ecx + _PlayerList + 52]
    inc edx
    inc eax
    mov dword ptr [_WeaponInfo + 704], edx
    mov word ptr [ecx + _PlayerList + 52], ax
    cmp edx, 0xf
    jl gun_at_0719
    xor ecx, ecx
    mov dword ptr [_WeaponInfo + 704], ecx
gun_at_0719:
    movsx ebx, si
    mov edx, ebx
    shl edx, 6
    mov cx, word ptr [edx + _PlayerList + 52]
    movsx eax, word ptr [esp + 0x28]
    cmp cx, word ptr [eax*2 + _SeqSize]
    {disp32} jl gun_at_0bbe
    movsx eax, word ptr [edx + _PlayerList + 56]
    cmp eax, -1
    je gun_at_0790
    movsx eax, word ptr [edx + _PlayerList + 58]
    cmp eax, 5
    je gun_at_075e
    {noimm8s} mov word ptr [edx + _PlayerList + 58], 5
    jmp gun_at_0783
gun_at_075e:
    mov ax, word ptr [edx + _PlayerList + 56]
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [edx + _PlayerList + 50], ax
    xor ecx, ecx
    mov word ptr [edx + _PlayerList + 56], bx
    mov edi, eax
    mov word ptr [edx + _PlayerList + 58], cx
gun_at_0783:
    movsx eax, si
    shl eax, 6
    xor edx, edx
    {disp32} jmp gun_at_11bf
gun_at_0790:
    mov ax, word ptr [edx + _PlayerList + 58]
    {noimm8s} cmp ax, 0xb
    {disp32} ja gun_at_0b82
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + gun_dispatch_0558]
gun_at_07ae:
    {noimm8s} mov ecx, 1
    mov eax, ebx
    mov word ptr [edx + _PlayerList + 58], cx
    {disp32} jmp gun_at_0b7d
gun_at_07c1:
    cmp word ptr [edx + _PlayerList + 54], 0
    {disp32} je gun_at_0b82
    mov eax, ebx
    call WeaponCanFire_
    test eax, eax
    jne gun_at_07fe
    cmp dword ptr [_WeaponInfo + 704], 0
    {disp32} jne gun_at_0b82
    mov ax, word ptr [_StaticSound + 8]
    movsx edx, word ptr [edx + _PlayerList + 6]
    call D3PlayFX_
    {disp32} jmp gun_at_0b82
gun_at_07fe:
    movsx eax, di
    cmp eax, 6
    jne gun_at_0837
    mov eax, ebx
    shl eax, 4
    movsx edx, word ptr [eax + _Ra + 8]
    cmp edx, -1
    {disp32} je gun_at_0b82
    xor edx, edx
    mov word ptr [eax + _Ra], dx
    {noimm8s} mov ecx, 1
    mov word ptr [eax + _Ra + 2], dx
    mov word ptr [eax + _Ra + 12], cx
gun_at_0837:
    movsx ecx, si
    mov eax, ecx
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 2
    test di, di
    {disp32} je gun_at_0b82
    movsx eax, di
    cmp eax, 4
    jne gun_at_0876
    {noimm8s} mov ebx, 0xffffffff
    mov eax, ecx
    {noimm8s} mov edx, 4
    call BuildGrenade_
    mov eax, ecx
    call AddAmmo_
    {disp32} jmp gun_at_0b82
gun_at_0876:
    cmp eax, 7
    {disp32} jne gun_at_0b82
    mov eax, ecx
    call ShootStaff_
    {disp32} jmp gun_at_0b82
gun_at_088b:
    movsx eax, di
    cmp eax, 1
    jne gun_at_08d8
    movsx eax, si
    lea ebx, [eax + eax]
    cmp word ptr [ebx + _nPistolClip], 0
    jg gun_at_08d8
    {noimm8s} mov ecx, 3
    shl eax, 6
    xor edx, edx
    mov word ptr [eax + _PlayerList + 58], cx
    mov word ptr [eax + _PlayerList + 52], dx
    movsx edx, word ptr [eax + _PlayerList + 34]
    {noimm8s} mov eax, 6
    call min_
    mov word ptr [ebx + _nPistolClip], ax
    {disp32} jmp gun_at_0b82
gun_at_08d8:
    movsx ebx, di
    cmp ebx, 4
    jne gun_at_0911
    movsx eax, si
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 54], 0
    je gun_at_0903
    movsx edx, word ptr [esp + 0x28]
    mov dx, word ptr [edx*2 + _SeqSize]
    dec edx
    {disp32} jmp gun_at_11bf
gun_at_0903:
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 3
    {disp32} jmp gun_at_0b82
gun_at_0911:
    cmp ebx, 7
    jne gun_at_0945
    movsx ebx, si
    mov eax, ebx
    shl eax, 6
    xor ecx, ecx
    mov dx, word ptr [eax + _PlayerList + 60]
    mov word ptr [eax + _PlayerList + 58], cx
    mov edi, edx
    mov word ptr [eax + _PlayerList + 50], dx
    mov eax, ebx
    xor edx, edx
    call SetPlayerMummified_
    {disp32} jmp gun_at_0b82
gun_at_0945:
    movsx eax, si
    mov edx, eax
    shl edx, 6
    cmp word ptr [edx + _PlayerList + 54], 0
    je gun_at_0960
    call WeaponCanFire_
    test eax, eax
    jne gun_at_09a9
gun_at_0960:
    movsx edx, di
    mov eax, edx
    shl eax, 6
    movsx eax, word ptr [eax + _WeaponInfo + 10]
    cmp eax, -1
    je gun_at_0981
    cmp edx, 3
    jne gun_at_0995
    cmp word ptr [esp + 0x38], 0
    je gun_at_0995
gun_at_0981:
    movsx eax, si
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 1
    {disp32} jmp gun_at_0b82
gun_at_0995:
    movsx eax, si
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 4
    {disp32} jmp gun_at_0b82
gun_at_09a9:
    cmp ebx, 2
    {disp32} je gun_at_0b82
    cmp ebx, 1
    {disp32} je gun_at_0b82
    {noimm8s} mov word ptr [edx + _PlayerList + 58], 3
    {disp32} jmp gun_at_0b82
gun_at_09c9:
    movsx edx, di
    cmp edx, 7
    jne gun_at_09f5
    movsx eax, si
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 60]
    mov edi, edx
    mov word ptr [eax + _PlayerList + 50], dx
gun_at_09e7:
    xor edx, edx
    mov word ptr [eax + _PlayerList + 58], dx
    {disp32} jmp gun_at_0b82
gun_at_09f5:
    mov eax, edx
    shl eax, 6
    cmp edx, 6
    jne gun_at_0a5d
    cmp word ptr [eax + _WeaponInfo + 30], 0
    je gun_at_0a2c
    movsx edx, word ptr [eax + _WeaponInfo + 26]
    movsx eax, si
    mov ebx, eax
    add edx, edx
    shl ebx, 6
    cmp word ptr [edx + ebx + _PlayerList + 32], 0
    jne gun_at_0a2c
    call SelectNewWeapon_
    jmp gun_at_0a49
gun_at_0a2c:
    movsx eax, si
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 54], 0
    {disp32} jne gun_at_0b82
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 1
gun_at_0a49:
    movsx eax, si
    shl eax, 4
    xor ecx, ecx
    mov word ptr [eax + _Ra + 12], cx
    {disp32} jmp gun_at_0b82
gun_at_0a5d:
    cmp edx, 2
    jne gun_at_0a80
    movsx edx, si
    mov eax, edx
    shl edx, 6
    {noimm8s} mov ebx, 1
    call CheckClip_
    mov word ptr [edx + _PlayerList + 58], bx
    {disp32} jmp gun_at_0b82
gun_at_0a80:
    cmp edx, 4
    je gun_at_0ae0
    movsx eax, si
    mov edx, eax
    shl edx, 6
    cmp word ptr [edx + _PlayerList + 54], 0
    je gun_at_0aa0
    call WeaponCanFire_
    test eax, eax
    jne gun_at_0ad2
gun_at_0aa0:
    movsx eax, di
    mov edx, eax
    shl edx, 6
    movsx edx, word ptr [edx + _WeaponInfo + 10]
    cmp edx, -1
    {disp32} je gun_at_0981
    cmp eax, 3
    {disp32} jne gun_at_0995
    cmp word ptr [esp + 0x38], 0
    {disp32} jne gun_at_0981
    {disp32} jmp gun_at_0995
gun_at_0ad2:
    {noimm8s} mov word ptr [edx + _PlayerList + 58], 2
    {disp32} jmp gun_at_0b82
gun_at_0ae0:
    cmp word ptr [eax + _WeaponInfo + 30], 0
    je gun_at_0b40
    movsx ebx, word ptr [eax + _WeaponInfo + 26]
    movsx eax, si
    mov edx, eax
    shl edx, 6
    cmp word ptr [edx + ebx*2 + _PlayerList + 32], 0
    jne gun_at_0b40
    call SelectNewWeapon_
    {noimm8s} mov ebx, 5
    movsx eax, word ptr [esp + 0x24]
    mov word ptr [edx + _PlayerList + 58], bx
    movsx ebx, word ptr [eax*2 + _SeqOffsets]
    movsx eax, word ptr [_WeaponInfo + 268]
    add eax, ebx
    mov ax, word ptr [eax*2 + _SeqSize]
    dec eax
    mov word ptr [edx + _PlayerList + 52], ax
    {disp32} jmp gun_at_0bbe
gun_at_0b40:
    movsx eax, si
    shl eax, 6
    {disp32} jmp gun_at_09e7
gun_at_0b4b:
    {noimm8s} mov word ptr [edx + _PlayerList + 58], 1
    jmp gun_at_0b82
gun_at_0b56:
    mov ax, word ptr [edx + _PlayerList + 56]
    mov edi, eax
    mov word ptr [edx + _PlayerList + 50], ax
    xor eax, eax
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [edx + _PlayerList + 58], ax
    mov eax, ebx
    mov word ptr [edx + _PlayerList + 56], cx
gun_at_0b7d:
    call SetWeaponStatus_
gun_at_0b82:
    movsx eax, si
    shl eax, 6
    movsx edx, di
    movsx ebx, word ptr [eax + _PlayerList + 58]
    shl edx, 6
    add ebx, ebx
    add ebx, edx
    movsx edx, word ptr [edx + _WeaponInfo]
    mov cx, word ptr [ebx + _WeaponInfo + 2]
    mov dx, word ptr [edx*2 + _SeqOffsets]
    add edx, ecx
    mov dword ptr [esp + 0x28], edx
    xor edx, edx
    mov word ptr [eax + _PlayerList + 52], dx
gun_at_0bbe:
    movsx eax, si
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 52]
    movsx eax, word ptr [esp + 0x28]
    mov ebx, dword ptr [esp + 0x38]
    call GetFrameFlag_
    mov dword ptr [esp + 0x34], eax
    test bx, bx
    je gun_at_0bea
    movsx eax, di
    cmp eax, 6
    jne gun_at_0c35
gun_at_0bea:
    mov eax, dword ptr [esp + 0x34]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    je gun_at_0c35
    movsx ecx, word ptr [esp + 0x30]
    imul ecx, ecx, 0x2b
    {noimm8s} mov ebx, 0x200
    movsx eax, si
    movsx edx, word ptr [ecx + _sprite + 33]
    call BuildFlash_
    push 0
    mov ebp, dword ptr [ecx + _sprite + 8]
    mov ebx, dword ptr [ecx + _sprite + 4]
    mov edx, dword ptr [ecx + _sprite]
    movsx eax, word ptr [ecx + _sprite + 33]
    mov ecx, ebp
    call AddFlash_
gun_at_0c35:
    mov eax, dword ptr [esp + 0x34]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    {disp32} je gun_at_11c6
    movsx eax, si
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 4]
    mov dword ptr [esp + 0x1c], eax
    cwde
    cmp eax, 0xa
    jl gun_at_0c69
    cmp eax, 0xc
    jg gun_at_0c69
    {noimm8s} mov eax, 1
    jmp gun_at_0c6b
gun_at_0c69:
    xor eax, eax
gun_at_0c6b:
    mov edx, dword ptr [_nLocalPlayer]
    mov dword ptr [esp + 0x2c], eax
    movsx eax, si
    cmp eax, edx
    jne gun_at_0c85
    {noimm8s} mov word ptr [_bobangle], 0x200
gun_at_0c85:
    movsx eax, di
    cmp eax, 3
    jne gun_at_0cd0
    cmp word ptr [esp + 0x38], 0
    jne gun_at_0cd0
    movsx edx, si
    lea eax, [edx + edx]
    mov bx, word ptr [eax + _nTemperature]
    inc ebx
    mov word ptr [eax + _nTemperature], bx
    movsx ebx, bx
    cmp ebx, 0x32
    jle gun_at_0cd0
    xor ecx, ecx
    mov word ptr [eax + _nTemperature], cx
    mov eax, edx
    shl eax, 6
    {noimm8s} mov word ptr [eax + _PlayerList + 58], 4
    mov word ptr [eax + _PlayerList + 52], cx
gun_at_0cd0:
    movsx edx, word ptr [esp + 0x30]
    imul edx, edx, 0x2b
    movsx ecx, di
    shl ecx, 6
    mov ax, word ptr [ecx + _WeaponInfo + 26]
    mov dword ptr [esp + 0x44], eax
    mov ax, word ptr [edx + _sprite + 23]
    mov dword ptr [esp + 0x40], eax
    mov eax, dword ptr [edx + _sprite]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [edx + _sprite + 4]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _sprite + 8]
    mov dword ptr [esp + 4], eax
    movsx eax, word ptr [esp + 0x40]
    {noimm8s} add eax, 0x200
    movsx ebx, byte ptr [edx + _sprite + 16]
    {noimm8s} and eax, 0x7ff
    shl ebx, 3
    movsx ebp, word ptr [eax*2 + _sintable]
    imul ebp, ebx
    mov eax, dword ptr [esp + 0x40]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    imul ebx, eax
    movsx ecx, word ptr [ecx + _WeaponInfo + 28]
    test ecx, ecx
    je gun_at_0dbb
    mov ax, word ptr [_totalmoves]
    dec ecx
    {noimm8s} add eax, 0x65
    and eax, ecx
    mov edx, eax
    xor dh, ah
    and dl, 1
    movsx edx, dx
    test edx, edx
    je gun_at_0d77
    movsx ecx, ax
    neg ecx
    jmp gun_at_0d7a
gun_at_0d77:
    movsx ecx, ax
gun_at_0d7a:
    mov eax, dword ptr [esp + 0x40]
    add ah, 2
    and ah, 7
    mov dword ptr [esp + 0x20], eax
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 0xb
    imul eax, ecx
    add ebp, eax
    mov eax, dword ptr [esp + 0x20]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 0xb
    imul eax, ecx
    add ebx, eax
gun_at_0dbb:
    movsx eax, word ptr [esp + 0x30]
    call GetSpriteHeight_
    mov edx, eax
    neg edx
    movsx eax, word ptr [esp + 0x1c]
    sar edx, 1
    cmp eax, 6
    jge gun_at_0ddd
    {noimm8s} sub edx, 0x700
    jmp gun_at_0df3
gun_at_0ddd:
    cmp word ptr [esp + 0x2c], 0
    je gun_at_0ded
    {noimm8s} sub edx, 0xa00
    jmp gun_at_0df3
gun_at_0ded:
    {noimm8s} add edx, 0x400
gun_at_0df3:
    movsx eax, word ptr [esp + 0x30]
    mov dword ptr [esp + 0x10], eax
    imul ecx, eax, 0x2b
    mov ax, word ptr [ecx + _sprite + 33]
    mov dword ptr [esp + 0x18], eax
    cmp di, 7
    {disp32} ja gun_at_10fb
    xor eax, eax
    mov ax, di
    shl eax, 2
    jmp dword ptr cs:[eax + gun_dispatch_0588]
gun_at_0e23:
    movsx eax, si
    mov ebx, eax
    shl ebx, 5
    mov bl, byte ptr [ebx + _sPlayerInput + 14]
    {noimm8s} mov ecx, 0x5c
    {noimm8s} and ebx, 0xff
    sub ecx, ebx
    mov ebx, ecx
    shl ebx, 6
    mov ebp, dword ptr [esp + 4]
    add edx, ebx
    shl eax, 6
    add ebp, edx
    movsx eax, word ptr [eax + _PlayerList + 58]
    mov dword ptr [esp + 4], ebp
    cmp eax, 2
    jne gun_at_0e68
    {noimm8s} mov dword ptr [esp + 0x3c], 6
    jmp gun_at_0e70
gun_at_0e68:
    {noimm8s} mov dword ptr [esp + 0x3c], 9
gun_at_0e70:
    lea eax, [esp + 0x18]
    lea ecx, [esp + 4]
    lea ebx, [esp + 8]
    movsx ebp, si
    push eax
    lea edx, [esp + 0x10]
    mov eax, ebp
    call CheckCloseRange_
    mov ebx, eax
    test eax, eax
    {disp32} je gun_at_0f56
    mov cx, word ptr [ebp*2 + _nPlayerDouble]
    mov dx, word ptr [_BulletInfo]
    test cx, cx
    je gun_at_0eab
    add edx, edx
gun_at_0eab:
    mov eax, ebx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb gun_at_0f56
    jbe gun_at_0ecb
    {noimm8s} cmp eax, 0xc000
    je gun_at_0ed5
    {disp32} jmp gun_at_0f56
gun_at_0ecb:
    add dword ptr [esp + 0x3c], 2
    {disp32} jmp gun_at_0f56
gun_at_0ed5:
    and bh, 0x3f
    movsx eax, bx
    imul ecx, eax, 0x2b
    mov bx, word ptr [ecx + _sprite + 12]
    xor bh, bh
    and bl, 0x50
    movsx ebx, bx
    test ebx, ebx
    jne gun_at_0ecb
    movsx ebx, word ptr [ecx + _sprite + 35]
    cmp ebx, 0x5a
    jle gun_at_0f2d
    {noimm8s} cmp ebx, 0xc7
    jg gun_at_0f2d
    movsx ebx, dx
    movsx edx, word ptr [esp + 0x30]
    call DamageEnemy_
    mov ax, word ptr [ecx + _sprite + 35]
    {noimm8s} cmp ax, 0x66
    jb gun_at_0f27
    jbe gun_at_0f2d
    {noimm8s} cmp ax, 0x8d
    je gun_at_0ecb
gun_at_0f27:
    inc dword ptr [esp + 0x3c]
    jmp gun_at_0f56
gun_at_0f2d:
    push 0
    push 0x1e
    movsx eax, word ptr [esp + 0x20]
    push eax
    mov eax, dword ptr [esp + 0x10]
    mov edx, dword ptr [esp + 0x14]
    push eax
    mov ecx, dword ptr [esp + 0x1c]
    xor ebx, ebx
    push edx
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov edx, 0xc
    call BuildAnim_
gun_at_0f56:
    movsx eax, si
    shl eax, 6
    mov edx, dword ptr [esp + 0x3c]
    mov word ptr [eax + _PlayerList + 58], dx
    xor edx, edx
    mov word ptr [eax + _PlayerList + 52], dx
    {disp32} jmp gun_at_10fb
gun_at_0f75:
    movsx eax, si
    mov dword ptr [esp], eax
    shl eax, 5
    mov al, byte ptr [eax + _sPlayerInput + 14]
    {noimm8s} and eax, 0xff
    sub eax, 0x5c
    lea ecx, [edx - 0xa00]
    push eax
    mov edx, ebp
    mov eax, dword ptr [esp + 4]
    call ThrowGrenade_
    {disp32} jmp gun_at_10fb
gun_at_0fa3:
    movsx ebx, si
    mov eax, ebx
    call BuildSnake_
    {noimm8s} mov dword ptr [ebx*4 + _nQuake], 0x200
    movsx edx, word ptr [ecx + _sprite + 23]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    mov eax, ebx
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebx, dword ptr [ebx*4 + _nXDamage]
    shl edx, 9
    sub ebx, edx
    mov dx, word ptr [ecx + _sprite + 23]
    and dh, 7
    movsx edx, dx
    movsx edx, word ptr [edx*2 + _sintable]
    mov ecx, dword ptr [eax*4 + _nYDamage]
    shl edx, 9
    sub ecx, edx
    mov dword ptr [eax*4 + _nXDamage], ebx
    mov dword ptr [eax*4 + _nYDamage], ecx
    {disp32} jmp gun_at_10fb
gun_at_1015:
    cmp word ptr [esp + 0x38], 0
    je gun_at_104f
    movsx edx, si
    mov eax, edx
    call DoBubbles_
    mov eax, edx
    {noimm8s} mov edx, 1
    shl eax, 6
    xor ebx, ebx
    mov word ptr [eax + _PlayerList + 58], dx
    mov word ptr [eax + _PlayerList + 52], bx
    mov eax, dword ptr [esp + 0x10]
    call StopSpriteSound_
    {disp32} jmp gun_at_10fb
gun_at_104f:
    cmp word ptr [esp + 0x2c], 0
    je gun_at_105f
    {noimm8s} add edx, 0x300
    jmp gun_at_1075
gun_at_105f:
    {noimm8s} sub edx, 0xa00
    jmp gun_at_1075
gun_at_1067:
    movsx eax, si
    {noimm8s} mov dword ptr [eax*4 + _nQuake], 0x80
gun_at_1075:
    movsx eax, si
    shl eax, 5
    xor ecx, ecx
    mov cl, byte ptr [eax + _sPlayerInput + 14]
    sub ecx, 0x5c
    shl ecx, 2
    mov dword ptr [esp + 0x14], ecx
    movsx ecx, cx
    mov ax, word ptr [eax + _sPlayerInput + 12]
    sub edx, ecx
    test ax, ax
    jl gun_at_10a7
    {noimm8s} add eax, 0x2710
    mov dword ptr [esp + 0x14], eax
gun_at_10a7:
    movsx eax, word ptr [esp + 0x48]
    push eax
    movsx eax, word ptr [esp + 0x18]
    mov ecx, ebx
    push eax
    movsx eax, word ptr [esp + 0x48]
    mov ebx, ebp
    push eax
    movsx eax, word ptr [esp + 0x3c]
    push edx
    movsx edx, word ptr [esp + 0x54]
    call BuildBullet_
    jmp gun_at_10fb
gun_at_10cf:
    movsx edx, si
    mov bx, word ptr [edx*2 + _nPlayerDouble]
    mov ax, word ptr [_BulletInfo + 224]
    test bx, bx
    je gun_at_10e7
    add eax, eax
gun_at_10e7:
    movsx ebx, word ptr [_BulletInfo + 240]
    movsx edx, ax
    movsx eax, word ptr [esp + 0x30]
    call RadialDamageEnemy_
gun_at_10fb:
    movsx eax, di
    cmp eax, 7
    {disp32} jge gun_at_11c6
    cmp eax, 4
    je gun_at_115c
    shl eax, 6
    mov ax, word ptr [eax + _WeaponInfo + 30]
    neg eax
    test ax, ax
    je gun_at_112d
    movsx edx, word ptr [esp + 0x44]
    movsx ebx, ax
    movsx eax, si
    call AddAmmo_
gun_at_112d:
    movsx edx, di
    cmp edx, 2
    jne gun_at_114c
    shl edx, 6
    movsx eax, si
    mov dx, word ptr [edx + _WeaponInfo + 30]
    sub word ptr [eax*2 + _nPlayerClip], dx
    jmp gun_at_115c
gun_at_114c:
    cmp edx, 1
    jne gun_at_115c
    movsx eax, si
    dec word ptr [eax*2 + _nPistolClip]
gun_at_115c:
    movsx ebx, di
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _WeaponInfo + 30], 0
    je gun_at_1196
    movsx edx, word ptr [eax + _WeaponInfo + 26]
    movsx eax, si
    mov ecx, eax
    add edx, edx
    shl ecx, 6
    cmp word ptr [ecx + edx + _PlayerList + 32], 0
    jne gun_at_1196
    cmp ebx, 4
    je gun_at_11c6
    call SelectNewWeapon_
    jmp gun_at_11c6
gun_at_1196:
    movsx eax, di
    cmp eax, 2
    jne gun_at_11c6
    movsx edx, si
    cmp word ptr [edx*2 + _nPlayerClip], 0
    jg gun_at_11c6
    mov eax, edx
    {noimm8s} mov ecx, 3
    shl eax, 6
    xor edx, edx
    mov word ptr [eax + _PlayerList + 58], cx
gun_at_11bf:
    mov word ptr [eax + _PlayerList + 52], dx
gun_at_11c6:
    mov bx, word ptr [_frames]
    test bx, bx
    je gun_at_11e1
    mov ecx, ebx
    dec ecx
    mov word ptr [_frames], cx
    {disp32} jmp gun_at_06d4
gun_at_11e1:
    add esp, 0x4c
gun_at_11e4:
    pop ebp
gun_at_11e5:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
    nop
gun_dispatch_11ec:
    .long gun_at_13fb
gun_dispatch_11f0:
    .long gun_at_1485
gun_dispatch_11f4:
    .long gun_at_1538
gun_dispatch_11f8:
    .long gun_at_166b
gun_dispatch_11fc:
    .long gun_at_166b
gun_dispatch_1200:
    .long gun_at_15de
DrawWeapons_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x38
    cmp word ptr [_bCamera], 0
    {disp32} jne gun_at_166b
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    mov dx, word ptr [eax + _PlayerList + 50]
    mov dword ptr [esp + 0x18], edx
    movsx edx, dx
    cmp edx, -1
    {disp32} jl gun_at_166b
    mov ax, word ptr [eax + _PlayerList + 58]
    mov dword ptr [esp + 0x1c], eax
    mov eax, edx
    shl eax, 6
    movsx edx, word ptr [eax + _WeaponInfo]
    mov dx, word ptr [edx*2 + _SeqOffsets]
    mov dword ptr [esp + 0x20], edx
    movsx edx, word ptr [esp + 0x1c]
    add edx, edx
    add eax, edx
    mov bx, word ptr [eax + _WeaponInfo + 2]
    movsx eax, word ptr [_initsect]
    mov esi, eax
    shl esi, 3
    mov edx, dword ptr [esp + 0x20]
    add esi, eax
    add edx, ebx
    mov cl, byte ptr [eax + esi*4 + _sector + 20]
    mov eax, dword ptr [_nLocalPlayer]
    mov dword ptr [esp + 0x28], edx
    mov si, word ptr [eax*2 + _nPlayerDouble]
    xor ebx, ebx
    test si, si
    je gun_at_12c2
    cmp word ptr [_WeaponInfo + 708], 0
    je gun_at_12af
    {noimm8s} mov ebx, 5
gun_at_12af:
    cmp word ptr [_WeaponInfo + 708], 0
    sete al
    xor ah, ah
    mov word ptr [_WeaponInfo + 708], ax
gun_at_12c2:
    mov eax, dword ptr [_nLocalPlayer]
    mov esi, dword ptr [eax*4 + _totalvel]
    mov ax, word ptr [_bobangle]
    and ah, 3
    cwde
    movsx edi, word ptr [eax*2 + _sintable]
    sar esi, 1
    sar edi, 8
    imul edi, esi
    movsx eax, word ptr [esp + 0x1c]
    sar edi, 9
    cmp eax, 1
    jne gun_at_1319
    movsx eax, word ptr [_bobangle]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 8
    imul esi, eax
    sar esi, 8
    jmp gun_at_1326
gun_at_1319:
    {noimm8s} mov eax, 0x200
    xor esi, esi
    mov word ptr [_bobangle], ax
gun_at_1326:
    movsx eax, word ptr [esp + 0x18]
    cmp eax, 3
    jne gun_at_1345
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 1
    jne gun_at_1345
    movsx edx, di
    movsx eax, si
    call DrawPilotLightSeq_
gun_at_1345:
    cmp word ptr [esp + 0x18], 0
    jge gun_at_1365
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 6
    movsx eax, word ptr [eax + _PlayerList + 6]
    imul eax, eax, 0x2b
    mov cl, byte ptr [eax + _sprite + 14]
gun_at_1365:
    movsx ebp, bl
    movsx eax, cl
    movsx edi, di
    push ebp
    movsx esi, si
    mov dword ptr [esp + 8], eax
    push eax
    mov eax, dword ptr [_nLocalPlayer]
    mov ecx, edi
    shl eax, 6
    mov ebx, esi
    movsx edx, word ptr [eax + _PlayerList + 52]
    movsx eax, word ptr [esp + 0x30]
    call DrawGunSequence_
    movsx eax, word ptr [esp + 0x18]
    cmp eax, 2
    {disp32} jne gun_at_166b
    mov ebx, dword ptr [esp + 0x1c]
    cmp bx, 5
    {disp32} ja gun_at_166b
    mov eax, dword ptr [esp + 0x20]
    {noimm8s} add eax, 0xb
    mov edx, dword ptr [_nLocalPlayer]
    mov dword ptr [esp + 0x24], eax
    mov eax, dword ptr [esp + 0x20]
    xor ecx, ecx
    {noimm8s} add eax, 0xa
    mov cx, bx
    mov dword ptr [esp + 0x2c], eax
    mov eax, dword ptr [esp + 0x20]
    add edx, edx
    {noimm8s} add eax, 9
    mov ebx, dword ptr [esp + 0x20]
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [_nLocalPlayer]
    add ebx, 8
    shl eax, 6
    jmp dword ptr cs:[ecx*4 + gun_dispatch_11ec]
gun_at_13fb:
    mov dx, word ptr [edx + _nPlayerClip]
    mov ax, word ptr [eax + _PlayerList + 52]
    test dx, dx
    {disp32} jle gun_at_166b
    movsx edx, dx
    cmp edx, 3
    jg gun_at_1437
    push ebp
    mov edx, dword ptr [esp + 8]
    push edx
    movsx edx, ax
    mov eax, dword ptr [esp + 0x28]
    mov ecx, edi
    inc eax
gun_at_142a:
    mov ebx, esi
gun_at_142c:
    cwde
gun_at_142d:
    call DrawGunSequence_
    {disp32} jmp gun_at_166b
gun_at_1437:
    cmp edx, 6
    jg gun_at_1452
    push ebp
    movsx edx, ax
    mov ecx, edi
    mov ebp, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 0x24]
    push ebp
    {noimm8s} add eax, 2
    jmp gun_at_142a
gun_at_1452:
    cmp edx, 0x19
    jg gun_at_146f
    mov ecx, dword ptr [esp + 4]
    push ebp
    movsx edx, ax
    mov ebx, esi
    mov eax, dword ptr [esp + 0x24]
    push ecx
    {noimm8s} add eax, 3
gun_at_146b:
    mov ecx, edi
    jmp gun_at_142c
gun_at_146f:
    mov ebx, dword ptr [esp + 4]
    push ebp
    movsx edx, ax
    mov ecx, edi
    mov eax, dword ptr [esp + 0x24]
    push ebx
    {noimm8s} add eax, 4
    jmp gun_at_142a
gun_at_1485:
    mov cx, word ptr [edx + _nPlayerClip]
    movsx eax, cx
    mov dword ptr [esp + 0x14], eax
    {noimm8s} mov dword ptr [esp], 3
    mov eax, dword ptr [esp + 0x14]
    mov edx, eax
    sar edx, 0x1f
    idiv dword ptr [esp]
    shl edx, 2
    test cx, cx
    {disp32} jle gun_at_166b
    push ebp
    movsx eax, dx
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x10], eax
    push ecx
    mov edx, dword ptr [esp + 0x14]
    movsx eax, bx
    mov ecx, edi
    mov ebx, esi
    call DrawGunSequence_
    cmp dword ptr [esp + 0x14], 3
    {disp32} jle gun_at_166b
    mov edx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x34]
    mov ecx, edi
    push edx
    mov ebx, esi
    mov edx, dword ptr [esp + 0x14]
    call DrawGunSequence_
    cmp dword ptr [esp + 0x14], 6
    {disp32} jle gun_at_166b
    mov ecx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x30]
    mov edx, dword ptr [esp + 0x10]
    push ecx
    mov ebx, esi
    mov ecx, edi
    call DrawGunSequence_
    cmp dword ptr [esp + 0x14], 0x19
    {disp32} jle gun_at_166b
    mov edx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x28]
    mov ecx, edi
    push edx
    mov ebx, esi
    mov edx, dword ptr [esp + 0x14]
    {disp32} jmp gun_at_142d
gun_at_1538:
    mov dx, word ptr [edx + _nPlayerClip]
    mov ax, word ptr [eax + _PlayerList + 52]
    mov dword ptr [esp + 0x34], edx
    test dx, dx
    {disp32} jle gun_at_166b
    push ebp
    cwde
    mov ecx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x14], eax
    push ecx
    mov edx, dword ptr [esp + 0x18]
    movsx eax, bx
    mov ecx, edi
    mov ebx, esi
    call DrawGunSequence_
    movsx eax, word ptr [esp + 0x34]
    mov dword ptr [esp + 8], eax
    cmp eax, 3
    {disp32} jle gun_at_166b
    mov edx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x34]
    mov ecx, edi
    push edx
    mov ebx, esi
    mov edx, dword ptr [esp + 0x18]
    call DrawGunSequence_
    cmp dword ptr [esp + 8], 6
    {disp32} jle gun_at_166b
    mov ecx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x30]
    mov edx, dword ptr [esp + 0x14]
    push ecx
    mov ebx, esi
    mov ecx, edi
    call DrawGunSequence_
    cmp dword ptr [esp + 8], 0x19
    {disp32} jle gun_at_166b
    mov edx, dword ptr [esp + 4]
    push ebp
    movsx eax, word ptr [esp + 0x28]
    mov ecx, edi
    push edx
    mov ebx, esi
    mov edx, dword ptr [esp + 0x18]
    {disp32} jmp gun_at_142d
gun_at_15de:
    mov dx, word ptr [edx + _nPlayerClip]
    mov ax, word ptr [eax + _PlayerList + 52]
    test dx, dx
    {disp32} jle gun_at_166b
    movsx edx, dx
    cmp edx, 3
    jg gun_at_1616
    push ebp
    mov edx, dword ptr [esp + 8]
    push edx
    movsx edx, ax
    mov eax, dword ptr [esp + 0x28]
    mov ecx, edi
    {noimm8s} add eax, 0x14
    {disp32} jmp gun_at_142a
gun_at_1616:
    cmp edx, 6
    jg gun_at_1634
    push ebp
    movsx edx, ax
    mov ecx, edi
    mov ebp, dword ptr [esp + 8]
    mov eax, dword ptr [esp + 0x24]
    push ebp
    {noimm8s} add eax, 0x13
    {disp32} jmp gun_at_142a
gun_at_1634:
    cmp edx, 0x19
    jg gun_at_1652
    mov ecx, dword ptr [esp + 4]
    push ebp
    movsx edx, ax
    mov ebx, esi
    mov eax, dword ptr [esp + 0x24]
    push ecx
    {noimm8s} add eax, 0x12
    {disp32} jmp gun_at_146b
gun_at_1652:
    mov ebx, dword ptr [esp + 4]
    push ebp
    movsx edx, ax
    mov ecx, edi
    mov eax, dword ptr [esp + 0x24]
    push ebx
    {noimm8s} add eax, 0x11
    {disp32} jmp gun_at_142a
gun_at_166b:
    add esp, 0x38
    {disp32} jmp gun_at_11e4
FreeRa_:
    push ebx
    push edx
    movsx edx, ax
    shl edx, 4
    mov bx, word ptr [edx + _Ra + 6]
    movsx ebx, bx
    movsx eax, word ptr [edx + _Ra + 4]
    imul edx, ebx, 0x2b
    call SubRunRec_
    movsx eax, word ptr [edx + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [edx + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    mov eax, ebx
    call mydeletesprite_
    pop edx
    pop ebx
    ret
HideRa_:
    push ebx
    push ecx
    push edx
    push edi
    cwde
    shl eax, 4
    movsx edx, word ptr [eax + _Ra + 6]
    imul edx, edx, 0x2b
    xor ecx, ecx
    mov word ptr [eax + _Ra + 2], cx
    {noimm8s} mov edi, 0xffffffff
    mov word ptr [eax + _Ra], cx
    mov word ptr [eax + _Ra + 8], di
    {noimm8s} mov ebx, 0xffff8000
    mov word ptr [eax + _Ra + 12], cx
    mov word ptr [edx + _sprite + 12], bx
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
BuildRa_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    push eax
    movsx edi, ax
    mov eax, edi
    shl eax, 6
    mov ax, word ptr [eax + _PlayerList + 6]
    movsx ecx, ax
    imul ecx, ecx, 0x2b
    {noimm8s} mov edx, 0xcb
    movsx eax, word ptr [ecx + _sprite + 33]
    call insertsprite_
    movsx ebx, ax
    imul ebx, ebx, 0x2b
    {noimm8s} mov edx, 0xffff8000
    xor esi, esi
    mov word ptr [ebx + _sprite + 12], dx
    mov word ptr [ebx + _sprite + 25], si
    mov word ptr [ebx + _sprite + 27], si
    mov word ptr [ebx + _sprite + 29], si
    {noimm8s} mov esi, 0xffffffff
    mov dword ptr [esp + 4], eax
    mov word ptr [ebx + _sprite + 41], si
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    xor eax, eax
    mov word ptr [ebx + _sprite + 39], ax
    mov esi, edi
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0x210000
    dec eax
    mov edx, esi
    cwde
    call AddRunRec_
    mov dh, 1
    mov word ptr [ebx + _sprite + 31], ax
    mov ah, 0x40
    mov byte ptr [ebx + _sprite + 15], dh
    mov byte ptr [ebx + _sprite + 17], ah
    mov byte ptr [ebx + _sprite + 18], ah
    mov eax, dword ptr [ecx + _sprite]
    mov dword ptr [ebx + _sprite], eax
    mov eax, dword ptr [ecx + _sprite + 4]
    mov dword ptr [ebx + _sprite + 4], eax
    mov eax, dword ptr [ecx + _sprite + 8]
    mov dword ptr [ebx + _sprite + 8], eax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov ebx, edi
    mov eax, dword ptr [esp + 4]
    shl ebx, 4
    mov edx, esi
    mov word ptr [ebx + _Ra + 6], ax
    movsx eax, word ptr [_NewRun]
    {noimm8s} mov edi, 0xffffffff
    call AddRunRec_
    mov word ptr [ebx + _Ra + 4], ax
    xor edx, edx
    mov word ptr [ebx + _Ra + 8], di
    mov word ptr [ebx + _Ra + 2], dx
    mov word ptr [ebx + _Ra], dx
    mov eax, dword ptr [esp]
    mov word ptr [ebx + _Ra + 12], dx
    mov word ptr [ebx + _Ra + 14], ax
    mov eax, esi
    add esp, 8
    {disp32} jmp gun_at_11e5
InitRa_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0x80
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_Ra
    mov word ptr [_RaCount], dx
    {noimm8s} mov edx, 0xff
    {disp32} jmp gun_at_0164
MoveRaToEnemy_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    movsx edi, ax
    mov edx, edi
    shl edx, 4
    mov cx, word ptr [edx + _Ra + 8]
    mov si, word ptr [edx + _Ra + 6]
    mov bx, word ptr [edx + _Ra]
    movsx edx, cx
    cmp edx, -1
    {disp32} je gun_at_190c
    imul edx, edx, 0x2b
    mov di, word ptr [edx + _sprite + 12]
    {noimm8s} and edi, 0x101
    movsx edi, di
    test edi, edi
    je gun_at_18af
    movsx edi, word ptr [edx + _sprite + 33]
    {noimm8s} cmp edi, 0x400
    jne gun_at_18ed
gun_at_18af:
    movsx edx, ax
    shl edx, 4
    {noimm8s} mov word ptr [edx + _Ra + 8], 0xffff
    test bx, bx
    {disp32} je gun_at_11e4
    movsx eax, bx
    cmp eax, 3
    {disp32} je gun_at_11e4
    {noimm8s} mov eax, 3
    xor ebx, ebx
    mov word ptr [edx + _Ra], ax
    mov word ptr [edx + _Ra + 2], bx
    {disp32} jmp gun_at_11e4
gun_at_18ed:
    movsx eax, si
    imul ebp, eax, 0x2b
    mov bx, word ptr [ebp + _sprite + 33]
    cmp bx, word ptr [edx + _sprite + 33]
    je gun_at_195e
    mov edx, edi
    call mychangespritesect_
    jmp gun_at_195e
gun_at_190c:
    movsx edx, bx
    cmp edx, 1
    je gun_at_1919
    cmp edx, 2
    jne gun_at_1939
gun_at_1919:
    movsx edx, ax
    {noimm8s} mov ebx, 3
    shl edx, 4
    xor ecx, ecx
    mov word ptr [edx + _Ra], bx
    mov word ptr [edx + _Ra + 2], cx
    {disp32} jmp gun_at_11e4
gun_at_1939:
    test bx, bx
    {disp32} jne gun_at_11e4
    movsx eax, si
    imul eax, eax, 0x2b
    shl edi, 6
    {noimm8s} mov edx, 0xffff8000
    mov cx, word ptr [edi + _PlayerList + 6]
    mov word ptr [eax + _sprite + 12], dx
gun_at_195e:
    movsx eax, cx
    imul edx, eax, 0x2b
    movsx edi, si
    imul ebx, edi, 0x2b
    mov ebp, dword ptr [edx + _sprite]
    mov dword ptr [ebx + _sprite], ebp
    mov ebp, dword ptr [edx + _sprite + 4]
    mov dword ptr [ebx + _sprite + 4], ebp
    call GetSpriteHeight_
    mov ebp, dword ptr [edx + _sprite + 8]
    sub ebp, eax
    mov dword ptr [ebx + _sprite + 8], ebp
    mov ax, word ptr [ebx + _sprite + 33]
    mov si, word ptr [edx + _sprite + 33]
    cmp ax, si
    {disp32} je gun_at_11e4
    movsx edx, si
    mov eax, edi
    call mychangespritesect_
    {disp32} jmp gun_at_11e4
    nop
gun_dispatch_19bc:
    .long gun_at_1ae6
gun_dispatch_19c0:
    .long gun_at_1b28
gun_dispatch_19c4:
    .long gun_at_1b5b
gun_dispatch_19c8:
    .long gun_at_1c06
FuncRa_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov esi, eax
    movsx eax, bx
    {noimm8s} mov ecx, OFFSET FLAT:_Ra
    mov ax, word ptr [eax*8 + _RunData]
    xor edx, edx
    movsx ebp, ax
    mov dword ptr [esp + 4], eax
    mov eax, ebp
    mov ebx, ebp
    shl eax, 6
    shl ebx, 4
    mov ax, word ptr [eax + _PlayerList + 50]
    add ecx, ebx
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp], eax
    movsx eax, word ptr [ecx]
    mov dx, word ptr [_SeqOffsets + 136]
    mov di, word ptr [eax*4 + _ActionSeq]
    mov eax, esi
    add edx, edi
    {noimm8s} and eax, 0x7f0000
    mov di, word ptr [ecx + 6]
    {noimm8s} cmp eax, 0x80000
    jb gun_at_1a55
    {disp32} jbe gun_at_1c6b
    {noimm8s} cmp eax, 0x90000
    {disp32} jb gun_at_1c57
    {disp32} jbe gun_at_1c2e
    {noimm8s} cmp eax, 0xa0000
gun_at_1a4a:
    {disp32} je gun_at_1c6b
    {disp32} jmp gun_at_1c57
gun_at_1a55:
    {noimm8s} cmp eax, 0x20000
    {disp32} jb gun_at_1c57
    jbe gun_at_1a69
    {noimm8s} cmp eax, 0x30000
    jmp gun_at_1a4a
gun_at_1a69:
    shl ebp, 5
    mov ax, word ptr [ebp + _sPlayerInput + 12]
    mov word ptr [ebx + _Ra + 8], ax
    movsx eax, word ptr [ecx + 2]
    movsx esi, dx
    mov edx, eax
    mov eax, esi
    call GetSeqPicnum2_
    mov ebx, eax
    movsx eax, di
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 21], bx
    cmp word ptr [ecx], 0
    je gun_at_1acc
    mov edx, esi
    movsx ebx, word ptr [ecx + 2]
    call MoveSequence_
    mov ax, word ptr [ecx + 2]
    inc eax
    mov word ptr [ecx + 2], ax
    cmp ax, word ptr [esi*2 + _SeqSize]
    jl gun_at_1acc
    {noimm8s} mov ebx, 1
    {noimm8s} mov word ptr [ecx + 2], 0
    mov dword ptr [esp + 8], ebx
gun_at_1acc:
    mov ax, word ptr [ecx]
    {noimm8s} cmp ax, 3
    {disp32} ja gun_at_1c6b
    {noimm8s} and eax, 0xffff
    jmp dword ptr cs:[eax*4 + gun_dispatch_19bc]
gun_at_1ae6:
    movsx eax, word ptr [esp + 4]
    call MoveRaToEnemy_
    cmp word ptr [ecx + 0xc], 0
    je gun_at_1b14
    movsx eax, word ptr [ecx + 8]
    cmp eax, -1
    jle gun_at_1b14
    movsx eax, di
    imul eax, eax, 0x2b
    and byte ptr [eax + _sprite + 13], 0x7f
    {noimm8s} mov word ptr [ecx], 1
    jmp gun_at_1b75
gun_at_1b14:
    movsx eax, di
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x8000
    {disp32} jmp gun_at_1c6b
gun_at_1b28:
    mov si, word ptr [ecx + 0xc]
    test si, si
    jne gun_at_1b3f
    {noimm8s} mov word ptr [ecx], 3
    mov word ptr [ecx + 2], si
    {disp32} jmp gun_at_1c6b
gun_at_1b3f:
    cmp word ptr [esp + 8], 0
    je gun_at_1b4c
    {noimm8s} mov word ptr [ecx], 2
gun_at_1b4c:
    movsx eax, word ptr [esp + 4]
    call MoveRaToEnemy_
    {disp32} jmp gun_at_1c6b
gun_at_1b5b:
    movsx esi, word ptr [esp + 4]
    mov eax, esi
    call MoveRaToEnemy_
    movsx eax, word ptr [esp]
    cmp eax, 6
    je gun_at_1b80
gun_at_1b70:
    {noimm8s} mov word ptr [ecx], 3
gun_at_1b75:
    {noimm8s} mov word ptr [ecx + 2], 0
    {disp32} jmp gun_at_1c6b
gun_at_1b80:
    cmp word ptr [ecx + 2], 0
    jne gun_at_1bf9
    movsx eax, word ptr [ecx + 8]
    cmp eax, -1
    jle gun_at_1bf9
    mov edx, esi
    shl edx, 6
    cmp word ptr [edx + _PlayerList + 44], 0
    jle gun_at_1be2
    movsx edx, word ptr [ecx + 0xe]
    shl edx, 6
    movsx ebx, word ptr [_BulletInfo + 192]
    movsx edx, word ptr [edx + _PlayerList + 6]
    call DamageEnemy_
    mov ax, word ptr [_WeaponInfo + 414]
    neg eax
    {noimm8s} mov edx, 6
    movsx ebx, ax
    mov eax, esi
    call AddAmmo_
    {noimm8s} mov edx, 0x64
    movsx eax, di
    call SetQuake_
    {disp32} jmp gun_at_1c6b
gun_at_1be2:
    {noimm8s} mov word ptr [ecx], 3
    mov eax, esi
    {noimm8s} mov word ptr [ecx + 2], 0
    call SelectNewWeapon_
    {disp32} jmp gun_at_1c6b
gun_at_1bf9:
    cmp word ptr [esp + 8], 0
    je gun_at_1c6b
    {disp32} jmp gun_at_1b70
gun_at_1c06:
    cmp word ptr [esp + 8], 0
    je gun_at_1c6b
    movsx eax, di
    imul eax, eax, 0x2b
    or byte ptr [eax + _sprite + 13], 0x80
    {noimm8s} mov word ptr [ecx], 0
    {noimm8s} mov word ptr [ecx + 2], 0
    {noimm8s} mov word ptr [ecx + 0xc], 0
    jmp gun_at_1c6b
gun_at_1c2e:
    movsx edx, dx
    mov eax, esi
    movsx ebx, word ptr [ecx + 2]
    {noimm8s} mov ecx, 1
    cwde
    call PlotSequence_
    mov eax, esi
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
    jmp gun_at_1c6b
gun_at_1c57:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 3395
    call DebugOut_
    add esp, 8
gun_at_1c6b:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
