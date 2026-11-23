# Reconstructed bullet.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitBullets_:
    push ebx
    push edx
    xor edx, edx
    xor eax, eax
    mov dword ptr [_nBulletCount], edx
    jmp bullet_at_0017
bullet_at_000e:
    mov word ptr [edx*2 + _BulletFree], ax
    inc eax
bullet_at_0017:
    movsx edx, ax
    {noimm8s} cmp edx, 0x1f4
    jl bullet_at_000e
    {noimm8s} mov ebx, 0x3e8
    {noimm8s} mov eax, OFFSET FLAT:_nBulletEnemy
    mov dword ptr [_nBulletsFree], edx
    {noimm8s} mov edx, 0xff
    call memset_
    pop edx
    pop ebx
    ret
GrabBullet_:
    push edx
    mov edx, dword ptr [_nBulletsFree]
    dec edx
    mov ax, word ptr [edx*2 + _BulletFree]
    mov dword ptr [_nBulletsFree], edx
    pop edx
    ret
DestroyBullet_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    movsx edx, ax
    shl edx, 5
    mov bx, word ptr [edx + _BulletList + 4]
    movsx eax, word ptr [edx + _BulletList + 6]
    movsx ebx, bx
    call DoSubRunRec_
    imul eax, ebx, 0x2b
    movsx eax, word ptr [eax + _sprite + 37]
    dec eax
    call DoSubRunRec_
    movsx eax, word ptr [edx + _BulletList + 8]
    call SubRunRec_
    mov eax, ebx
    call StopSpriteSound_
    mov eax, ebx
    call mydeletesprite_
    mov eax, dword ptr [_nBulletsFree]
    inc eax
    mov word ptr [eax*2 + _sPlayerInput + 510], cx
    mov dword ptr [_nBulletsFree], eax
    pop edx
    pop ecx
    pop ebx
    ret
IgniteSprite_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    cwde
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 39]
    add edx, 2
    {noimm8s} push 0x114
    mov word ptr [eax + _sprite + 39], dx
    push 0x28
    movsx edx, word ptr [eax + _sprite + 33]
    push edx
    mov edx, dword ptr [eax + _sprite + 8]
    mov ebx, dword ptr [eax + _sprite + 4]
    push edx
    mov ecx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x26
    xor ebx, ebx
    call BuildAnim_
    cwde
    call GetAnimSprite_
    mov ecx, eax
    cwde
    imul ebx, eax, 0x2b
    {noimm8s} mov edx, 0x194
    mov word ptr [ebx + _sprite + 39], si
    call changespritestat_
    movsx eax, word ptr [ebx + _sprite + 21]
    movsx edx, word ptr [eax*2 + _tilesizy]
    shl edx, 5
    movsx ebx, word ptr [_nFlameHeight]
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    movsx edx, ax
    cmp edx, 1
    jge bullet_at_0152
    {noimm8s} mov eax, 1
bullet_at_0152:
    movsx edx, cx
    imul edx, edx, 0x2b
    mov byte ptr [edx + _sprite + 18], al
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BulletHitsSprite_:
    push esi
    push edi
    push ebp
    sub esp, 0x20
    mov esi, eax
    mov dword ptr [esp + 0x14], edx
    mov dword ptr [esp + 0x18], ebx
    mov edi, ecx
    movsx ebx, bx
    imul eax, ebx, 0x2b
    movsx edx, word ptr [esi + 0xa]
    {noimm8s} mov ebp, OFFSET FLAT:_BulletInfo
    shl edx, 5
    add ebp, edx
    mov dword ptr [esp + 0x10], ebp
    mov dx, word ptr [esi + 0xa]
    mov cx, word ptr [eax + _sprite + 35]
    cmp dx, 8
    jb bullet_at_01d2
    cmp dx, 9
    {disp32} jbe bullet_at_024b
    cmp dx, 0xe
    jb bullet_at_01c3
    {disp32} jbe bullet_at_0236
    cmp dx, 0x10
    {disp32} jbe bullet_at_024b
    {disp32} jmp bullet_at_0347
bullet_at_01c3:
    cmp dx, 0xc
    {disp32} jb bullet_at_0347
    {disp32} jmp bullet_at_024b
bullet_at_01d2:
    cmp dx, 1
    {disp32} jb bullet_at_0347
    cmp dx, 2
    jbe bullet_at_024b
    cmp dx, 3
    {disp32} jne bullet_at_0347
    movsx edx, cx
    cmp edx, 0x6b
    {disp32} jg bullet_at_042c
    cmp edx, 0x62
    {disp32} je bullet_at_042c
    mov dx, word ptr [eax + _sprite + 39]
    inc edx
    mov word ptr [eax + _sprite + 39], dx
    movsx eax, dx
    cmp eax, 0xf
    jne bullet_at_021f
    mov eax, ebx
    call IgniteSprite_
bullet_at_021f:
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    {disp32} je bullet_at_03fb
    {disp32} jmp bullet_at_042c
bullet_at_0236:
    movsx eax, cx
    cmp eax, 0x6b
    {disp32} jg bullet_at_042c
    cmp eax, 0x62
    {disp32} je bullet_at_042c
bullet_at_024b:
    test cx, cx
    {disp32} je bullet_at_0347
    movsx ebx, cx
    cmp ebx, 0x62
    {disp32} jg bullet_at_0347
    movsx eax, word ptr [esp + 0x18]
    mov dword ptr [esp + 4], eax
    imul edx, eax, 0x2b
    movsx eax, word ptr [esi + 4]
    imul eax, eax, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    {noimm8s} add eax, OFFSET FLAT:_sprite
    cmp ebx, 0x62
    je bullet_at_02ea
    movsx ebx, word ptr [edx + 0x19]
    mov dword ptr [esp + 8], ebx
    movsx ebx, word ptr [eax + 0x17]
    {noimm8s} add ebx, 0x200
    {noimm8s} and ebx, 0x7ff
    movsx ebx, word ptr [ebx*2 + _sintable]
    sar ebx, 2
    mov dword ptr [esp + 0xc], ebx
    mov ebx, dword ptr [esp + 0xc]
    mov word ptr [edx + 0x19], bx
    mov ax, word ptr [eax + 0x17]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 2
    movsx ebx, word ptr [edx + 0x1b]
    mov word ptr [edx + 0x1b], ax
    mov eax, dword ptr [esp + 4]
    call MoveCreature_
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esp], ebx
    mov word ptr [edx + 0x19], ax
    mov eax, dword ptr [esp]
    mov word ptr [edx + 0x1b], ax
    jmp bullet_at_0347
bullet_at_02ea:
    mov ax, word ptr [eax + 0x17]
    inc ah
    mov dword ptr [esp + 0x1c], eax
    {noimm8s} mov eax, 9
    mov ebx, dword ptr [esp + 0x1c]
    call RandomSize_
    sub ebx, eax
    movsx eax, bx
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    mov ax, word ptr [eax*2 + _sintable]
    add eax, eax
    mov word ptr [edx + 0x19], ax
    mov eax, ebx
    and ah, 7
    cwde
    mov ax, word ptr [eax*2 + _sintable]
    add eax, eax
    mov word ptr [edx + 0x1b], ax
    {noimm8s} mov eax, 3
    call RandomSize_
    inc eax
    neg eax
    shl eax, 8
    mov word ptr [edx + 0x1d], ax
bullet_at_0347:
    mov eax, dword ptr [esp + 0x10]
    movsx edx, byte ptr [esi + 0x13]
    mov ax, word ptr [eax]
    cmp edx, 1
    jle bullet_at_0359
    add eax, eax
bullet_at_0359:
    movsx edx, word ptr [esp + 0x14]
    movsx ebx, ax
    movsx eax, word ptr [esp + 0x18]
    call DamageEnemy_
    movsx eax, cx
    cmp eax, 0x5a
    {disp32} jle bullet_at_03fb
    {noimm8s} cmp eax, 0xc7
    {disp32} jge bullet_at_03fb
    cmp cx, 0x66
    jb bullet_at_039c
    jbe bullet_at_03a7
    {noimm8s} cmp cx, 0x8d
    jb bullet_at_03cb
    jbe bullet_at_03a7
    {noimm8s} cmp cx, 0x98
    je bullet_at_03a7
    jmp bullet_at_03cb
bullet_at_039c:
    test cx, cx
    jbe bullet_at_03a7
    cmp cx, 0x62
    jne bullet_at_03cb
bullet_at_03a7:
    push 0
    push 0x28
    movsx eax, word ptr [esp + 0x40]
    push eax
    mov eax, dword ptr [esp + 0x40]
    mov edx, dword ptr [esp + 0x3c]
    push eax
    mov ecx, edi
    xor ebx, ebx
    push edx
    {noimm8s} mov eax, 0xffffffff
    {noimm8s} mov edx, 0xc
    jmp bullet_at_0427
bullet_at_03cb:
    push 0
    push 0x28
    movsx eax, word ptr [esp + 0x40]
    push eax
    mov ebx, dword ptr [esp + 0x40]
    mov ecx, dword ptr [esp + 0x3c]
    push ebx
    {noimm8s} mov edx, 0x27
    {noimm8s} mov eax, 0xffffffff
    push ecx
    xor ebx, ebx
    mov ecx, edi
    call BuildAnim_
    movsx eax, word ptr [esi + 0xa]
    cmp eax, 2
    jle bullet_at_042c
bullet_at_03fb:
    mov eax, dword ptr [esp + 0x10]
    movsx eax, word ptr [eax + 0xe]
    push eax
    push 0x28
    movsx eax, word ptr [esp + 0x40]
    mov esi, dword ptr [esp + 0x3c]
    push eax
    mov ebp, dword ptr [esp + 0x3c]
    mov edx, dword ptr [esp + 0x1c]
    push esi
    mov ecx, edi
    xor ebx, ebx
    push ebp
    movsx edx, word ptr [edx + 0xc]
    {noimm8s} mov eax, 0xffffffff
bullet_at_0427:
    call BuildAnim_
bullet_at_042c:
    add esp, 0x20
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
BackUpBullet_:
    push ecx
    push esi
    push edi
    movsx ecx, bx
    {noimm8s} add ecx, 0x200
    {noimm8s} and ecx, 0x7ff
    movsx ecx, word ptr [ecx*2 + _sintable]
    mov esi, dword ptr [eax]
    sar ecx, 0xb
    sub esi, ecx
    and bh, 7
    mov dword ptr [eax], esi
    movsx eax, bx
    movsx eax, word ptr [eax*2 + _sintable]
    mov edi, dword ptr [edx]
    sar eax, 0xb
    sub edi, eax
    mov dword ptr [edx], edi
    pop edi
    pop esi
    pop ecx
    ret
MoveBullet_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x3c
    push eax
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [esp + 0x28], edx
    mov dword ptr [esp + 0x30], edx
    mov dword ptr [esp + 0x34], edx
    movsx edx, ax
    mov edi, edx
    shl edi, 5
    {noimm8s} add edi, OFFSET FLAT:_BulletList
    mov ax, word ptr [edi + 0xa]
    mov dword ptr [esp + 0x3c], eax
    cwde
    {noimm8s} mov ebp, OFFSET FLAT:_BulletInfo
    shl eax, 5
    add ebp, eax
    mov ax, word ptr [edi + 4]
    mov dword ptr [esp + 0x38], eax
    cwde
    mov dword ptr [esp + 0x20], eax
    imul esi, eax, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esi + 8]
    movsx ecx, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x14], eax
    mov ax, word ptr [ecx*2 + _SectFlag]
    mov dword ptr [esp + 0x2c], eax
    xor eax, eax
    mov ax, word ptr [edi + 0x10]
    mov dword ptr [esp + 0x24], eax
    lea eax, [edx + edx]
    {noimm8s} cmp dword ptr [esp + 0x24], 0x7530
    {disp32} jge bullet_at_06c3
    movsx edx, word ptr [eax + _nBulletEnemy]
    cmp edx, -1
    jle bullet_at_0548
    imul ebx, edx, 0x2b
    mov bx, word ptr [ebx + _sprite + 12]
    {noimm8s} and ebx, 0x101
    movsx ebx, bx
    test ebx, ebx
    jne bullet_at_0532
    {noimm8s} mov word ptr [eax + _nBulletEnemy], 0xffff
    jmp bullet_at_0548
bullet_at_0532:
    push 0x10
    mov ebx, dword ptr [esp + 0x28]
    mov eax, dword ptr [esp + 0x24]
    xor ecx, ecx
    call AngleChase_
    {disp32} jmp bullet_at_05dc
bullet_at_0548:
    movsx eax, word ptr [esp + 0x3c]
    cmp eax, 3
    jne bullet_at_05bf
    movsx eax, word ptr [edi + 0xe]
    cmp eax, 8
    jge bullet_at_05ad
    mov dh, byte ptr [esi + 0x11]
    mov bl, byte ptr [esi + 0x12]
    dec dh
    add bl, 8
    mov byte ptr [esi + 0x11], dh
    mov byte ptr [esi + 0x12], bl
    {noimm8s} sub dword ptr [edi + 0x1c], 0xc8
    movsx eax, byte ptr [esi + 0xe]
    cmp eax, 0x5a
    jge bullet_at_0580
    add byte ptr [esi + 0xe], 0x23
bullet_at_0580:
    movsx eax, word ptr [edi + 0xe]
    cmp eax, 3
    jne bullet_at_05bf
    {noimm8s} mov word ptr [edi], 0x2d
    {noimm8s} mov word ptr [edi + 2], 0
    mov byte ptr [esi + 0x11], 0x28
    mov byte ptr [esi + 0x12], 0x28
    mov eax, dword ptr [esi + 8]
    mov byte ptr [esi + 0xe], 0
    {noimm8s} add eax, 0x200
    mov dword ptr [esi + 8], eax
    jmp bullet_at_05bf
bullet_at_05ad:
    mov ah, byte ptr [esi + 0x11]
    mov dl, byte ptr [esi + 0x12]
    add ah, 4
    add dl, 4
    mov byte ptr [esi + 0x11], ah
    mov byte ptr [esi + 0x12], dl
bullet_at_05bf:
    movsx eax, byte ptr [esi + 0x10]
    push 1
    sar eax, 1
    push eax
    mov ecx, dword ptr [edi + 0x1c]
    mov ebx, dword ptr [edi + 0x18]
    push eax
    movsx eax, word ptr [esp + 0x44]
    mov edx, dword ptr [edi + 0x14]
    call movesprite_
bullet_at_05dc:
    mov dword ptr [esp + 0x10], eax
    cmp dword ptr [esp + 0x10], 0
    je bullet_at_063e
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esi + 8]
    mov edx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 4], eax
    mov cl, byte ptr [esp + 0x12]
    mov ax, word ptr [esi + 0x21]
    and dh, 0x3f
    mov dword ptr [esp + 0x28], eax
    test cl, 3
    je bullet_at_061c
bullet_at_0613:
    mov dword ptr [esp + 0x30], edx
    {disp32} jmp bullet_at_0826
bullet_at_061c:
    mov eax, dword ptr [esp + 0x10]
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    jb bullet_at_063e
    jbe bullet_at_0613
    {noimm8s} cmp eax, 0xc000
    jne bullet_at_063e
    mov dword ptr [esp + 0x34], edx
    {disp32} jmp bullet_at_07a4
bullet_at_063e:
    movsx eax, word ptr [esi + 0x21]
    mov ax, word ptr [eax*2 + _SectFlag]
    movsx edx, word ptr [esp + 0x2c]
    {noimm8s} and eax, 0xffff
    xor eax, edx
    test ah, 0x20
    je bullet_at_066d
    movsx eax, word ptr [esp]
    {noimm8s} mov esi, 1
    call DestroyBullet_
    mov dword ptr [esp + 0x10], esi
bullet_at_066d:
    mov edi, dword ptr [esp + 0x10]
    test edi, edi
    {disp32} jne bullet_at_0a04
    movsx eax, word ptr [esp + 0x3c]
    cmp eax, 0xf
    {disp32} je bullet_at_0a04
    cmp eax, 3
    {disp32} je bullet_at_0a04
    movsx esi, word ptr [esp + 0x38]
    imul esi, esi, 0x2b
    push edi
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    movsx eax, word ptr [esi + _sprite + 33]
    call AddFlash_
    mov byte ptr [esi + _sprite + 15], 1
    {disp32} jmp bullet_at_0a04
bullet_at_06c3:
    {noimm8s} mov ebx, 1
    movsx edx, word ptr [eax + _nBulletEnemy]
    mov dword ptr [esp + 0x10], ebx
    cmp edx, -1
    jle bullet_at_0727
    mov ax, word ptr [eax + _nBulletEnemy]
    movsx ebx, ax
    imul edx, ebx, 0x2b
    mov dword ptr [esp + 0x34], eax
    mov eax, dword ptr [edx + _sprite]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [edx + _sprite + 4]
    mov dword ptr [esp + 8], eax
    mov eax, ebx
    call GetSpriteHeight_
    sar eax, 1
    mov edx, dword ptr [edx + _sprite + 8]
    sub edx, eax
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 33]
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0x28], eax
    jmp bullet_at_0796
bullet_at_0727:
    mov ax, word ptr [edi + 0xc]
    and ah, 7
    cwde
    movsx edx, word ptr [eax*2 + _sintable]
    lea eax, [esp + 4]
    push eax
    lea eax, [esp + 0xc]
    push eax
    lea eax, [esp + 0x14]
    push eax
    lea eax, [esp + 0x40]
    push eax
    lea eax, [esp + 0x40]
    push eax
    lea eax, [esp + 0x3c]
    neg edx
    push eax
    mov eax, edx
    shl eax, 3
    push eax
    mov ax, word ptr [esi + 0x17]
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    push eax
    movsx eax, word ptr [esi + 0x17]
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov ebx, dword ptr [esp + 0x34]
    push eax
    mov edx, dword ptr [esp + 0x3c]
    mov eax, dword ptr [esp + 0x40]
    call hitscan_
bullet_at_0796:
    movsx eax, word ptr [esp + 0x34]
    cmp eax, -1
    {disp32} jle bullet_at_081c
bullet_at_07a4:
    movsx eax, byte ptr [esi + 0xf]
    cmp eax, 5
    jne bullet_at_07f6
    movsx eax, word ptr [esp + 0x34]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne bullet_at_07f6
    call GetPlayerFromSprite_
    movsx ebx, ax
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    {disp32} jne bullet_at_0878
    {noimm8s} mov word ptr [eax + _PlayerList + 8], 1
    {noimm8s} mov edx, 7
    mov eax, ebx
    call SetNewWeapon_
    {disp32} jmp bullet_at_0878
bullet_at_07f6:
    movsx eax, word ptr [esp + 0x28]
    push eax
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp + 0xc]
    push ebx
    movsx edx, word ptr [esi + 0x1f]
    mov eax, edi
    push ecx
    movsx ebx, word ptr [esp + 0x40]
    mov ecx, dword ptr [esp + 0x18]
    call BulletHitsSprite_
    jmp bullet_at_0878
bullet_at_081c:
    movsx eax, word ptr [esp + 0x30]
    cmp eax, -1
    jle bullet_at_0878
bullet_at_0826:
    movsx eax, word ptr [esp + 0x30]
    shl eax, 5
    movsx eax, word ptr [eax + _wall + 14]
    {noimm8s} cmp eax, 0xe14
    jne bullet_at_0878
    movsx edx, word ptr [edi + 0xa]
    shl edx, 5
    movsx eax, byte ptr [edi + 0x13]
    movsx edx, word ptr [edx + _BulletInfo]
    cmp eax, 1
    jle bullet_at_0855
    add edx, edx
bullet_at_0855:
    movsx eax, word ptr [esp + 0x30]
    shl eax, 5
    movsx ebx, word ptr [eax + _wall + 10]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    movsx eax, word ptr [ebx + eax*4 + _sector + 35]
    call DamageEnemy_
bullet_at_0878:
    cmp word ptr [esp + 0x34], 0
    {disp32} jge bullet_at_0918
    cmp word ptr [esp + 0x30], 0
    {disp32} jge bullet_at_0918
    movsx eax, word ptr [esp + 0x28]
    shl eax, 2
    mov ebx, dword ptr [eax + _SectBelow]
    test ebx, ebx
    jl bullet_at_08b6
    mov ax, word ptr [ebx*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    jne bullet_at_08c5
bullet_at_08b6:
    movsx edx, word ptr [esp + 0x28]
    cmp dword ptr [edx*4 + _SectDepth], 0
    je bullet_at_08ed
bullet_at_08c5:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esi + 8], eax
    movsx edx, word ptr [esp + 0x28]
    movsx eax, word ptr [esp + 0x38]
    call BuildSplash_
    {disp32} jmp bullet_at_09fb
bullet_at_08ed:
    movsx eax, word ptr [ebp + 0xe]
    push eax
    push 0x28
    mov esi, dword ptr [esp + 0xc]
    push edx
    mov edi, dword ptr [esp + 0x14]
    mov ecx, dword ptr [esp + 0x18]
    push esi
    xor ebx, ebx
    {noimm8s} mov eax, 0xffffffff
    push edi
    movsx edx, word ptr [ebp + 0xc]
    call BuildAnim_
    {disp32} jmp bullet_at_09fb
bullet_at_0918:
    mov eax, dword ptr [esp + 0x30]
    mov di, word ptr [edi + 0xa]
    test ax, ax
    {disp32} jl bullet_at_0999
    lea edx, [esp + 8]
    lea eax, [esp + 0xc]
    movsx ebx, word ptr [esi + 0x17]
    call BackUpBullet_
    movsx eax, di
    cmp eax, 3
    jne bullet_at_0950
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne bullet_at_09bc
bullet_at_0950:
    {noimm8s} mov eax, 8
    call RandomSize_
    mov edx, eax
    call RandomBit_
    shl edx, 3
    test eax, eax
    jne bullet_at_096a
    neg edx
bullet_at_096a:
    movsx eax, word ptr [ebp + 0xe]
    push eax
    push 0x28
    movsx eax, word ptr [esp + 0x30]
    push eax
    mov eax, dword ptr [esp + 0x10]
    mov ecx, dword ptr [esp + 0x18]
    add edx, eax
    xor ebx, ebx
    push edx
    mov edx, dword ptr [esp + 0x18]
    {noimm8s} mov eax, 0xffffffff
    push edx
    movsx edx, word ptr [ebp + 0xc]
    call BuildAnim_
    jmp bullet_at_09bc
bullet_at_0999:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esi + 8], eax
    movsx edx, word ptr [esp + 0x28]
    movsx eax, word ptr [esp + 0x38]
    call mychangespritesect_
bullet_at_09bc:
    cmp word ptr [ebp + 0x10], 0
    je bullet_at_09fb
    mov word ptr [_nRadialBullet], di
    movsx eax, word ptr [esp + 0x38]
    movsx ebx, word ptr [ebp + 0x10]
    {disp8} movsx edx, word ptr [ebp]
    call RadialDamageEnemy_
    {noimm8s} mov word ptr [_nRadialBullet], 0xffff
    {noimm8s} push 0x80
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    mov edx, dword ptr [esi]
    movsx eax, word ptr [esi + 0x21]
    call AddFlash_
bullet_at_09fb:
    movsx eax, word ptr [esp]
    call DestroyBullet_
bullet_at_0a04:
    mov eax, dword ptr [esp + 0x10]
    add esp, 0x40
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SetBulletEnemy_:
    test ax, ax
    jl bullet_at_0a20
    cwde
    mov word ptr [eax*2 + _nBulletEnemy], dx
bullet_at_0a20:
    ret
BuildBullet_:
    push esi
    push edi
    push ebp
    sub esp, 0x38
    push eax
    mov edi, edx
    movsx ebp, dx
    shl ebp, 5
    {noimm8s} add ebp, OFFSET FLAT:_BulletInfo
    mov eax, dword ptr [ebp + 4]
    {noimm8s} cmp eax, 0x7530
    {disp32} jle bullet_at_0af1
    mov edx, dword ptr [esp + 0x54]
    {noimm8s} cmp edx, 0x2710
    {disp32} jl bullet_at_0af1
    lea ebx, [edx - 0x2710]
    mov dword ptr [esp + 0x54], ebx
    imul ebx, ebx, 0x2b
    {noimm8s} add ebx, OFFSET FLAT:_sprite
    mov ax, word ptr [ebx + 0xc]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je bullet_at_0aed
    mov al, byte ptr [esp + 0x58]
    movsx esi, word ptr [esp]
    mov byte ptr [esp + 0x17], al
    imul eax, esi, 0x2b
    {noimm8s} mov edx, 0xc8
    movsx eax, word ptr [eax + _sprite + 33]
    mov word ptr [esp + 0xe], di
    call insertsprite_
    movsx edi, ax
    mov word ptr [esp + 8], ax
    imul eax, edi, 0x2b
    mov edx, dword ptr [esp + 0x50]
    mov word ptr [eax + _sprite + 23], dx
    movsx eax, word ptr [ebx + 0x21]
    movsx edx, word ptr [esp + 0x54]
    push eax
    mov eax, edx
    call GetSpriteHeight_
    sar eax, 1
    mov ecx, dword ptr [ebx + 8]
    sub ecx, eax
    push ecx
    mov ebp, dword ptr [ebx + 4]
    lea eax, [esp + 0xc]
    push ebp
    mov ecx, dword ptr [ebx]
    mov ebx, edx
    mov edx, esi
    call BulletHitsSprite_
    mov eax, edi
    call mydeletesprite_
bullet_at_0ae3:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp bullet_at_105d
bullet_at_0aed:
    mov dword ptr [esp + 0x54], eax
bullet_at_0af1:
    cmp dword ptr [_nBulletsFree], 0
    je bullet_at_0ae3
    movsx edx, word ptr [esp]
    imul eax, edx, 0x2b
    movsx ebx, word ptr [eax + _sprite + 35]
    cmp ebx, 0x64
    jne bullet_at_0b1f
    mov eax, edx
    call GetPlayerFromSprite_
    cwde
    mov ax, word ptr [eax*2 + _nPlayerViewSect]
    jmp bullet_at_0b26
bullet_at_0b1f:
    mov ax, word ptr [eax + _sprite + 33]
bullet_at_0b26:
    {noimm8s} mov edx, 0xc8
    cwde
    call insertsprite_
    mov dword ptr [esp + 0x34], eax
    movsx eax, word ptr [esp]
    call GetSpriteHeight_
    mov edx, eax
    sar edx, 2
    sub eax, edx
    cmp dword ptr [esp + 0x4c], -1
    jne bullet_at_0b58
    mov ebx, eax
    mov dword ptr [esp + 0x4c], eax
    neg ebx
    mov dword ptr [esp + 0x4c], ebx
bullet_at_0b58:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx edx, word ptr [esp + 0x34]
    mov ecx, dword ptr [eax + _sprite]
    mov esi, dword ptr [eax + _sprite + 4]
    mov ebx, dword ptr [eax + _sprite + 8]
    imul eax, edx, 0x2b
    mov dword ptr [eax + _sprite], ecx
    mov dword ptr [eax + _sprite + 8], ebx
    mov ebx, dword ptr [esp + 0x34]
    mov dword ptr [eax + _sprite + 4], esi
    test bx, bx
    jl bullet_at_0b9c
    {noimm8s} cmp edx, 0x1000
    jl bullet_at_0bb2
bullet_at_0b9c:
    {noimm8s} mov ecx, 0x207
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4652
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4661
    xor eax, eax
    call __assert_
bullet_at_0bb2:
    call GrabBullet_
    mov dword ptr [esp + 0x38], eax
    cwde
    {noimm8s} mov esi, 0xffffffff
    mov ecx, eax
    mov word ptr [eax*2 + _nBulletEnemy], si
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    xor edx, edx
    mov word ptr [eax + _sprite + 12], dx
    mov byte ptr [eax + _sprite + 14], 0xc0
    mov dx, word ptr [ebp + 0xe]
    xor dh, dh
    and dl, 4
    shl ecx, 5
    movsx edx, dx
    {noimm8s} add ecx, OFFSET FLAT:_BulletList
    test edx, edx
    je bullet_at_0c05
    mov byte ptr [eax + _sprite + 15], 4
    jmp bullet_at_0c0d
bullet_at_0c05:
    xor dh, dh
    mov byte ptr [eax + _sprite + 15], dh
bullet_at_0c0d:
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 16], 0x19
    mov ax, word ptr [ebp + 0x12]
    test ax, ax
    jge bullet_at_0c2a
    {noimm8s} mov eax, 0x1e
bullet_at_0c2a:
    movsx edx, word ptr [esp + 0x34]
    imul edx, edx, 0x2b
    mov byte ptr [edx + _sprite + 17], al
    xor ebx, ebx
    mov byte ptr [edx + _sprite + 18], al
    mov word ptr [edx + _sprite + 25], bx
    mov word ptr [edx + _sprite + 27], bx
    mov word ptr [edx + _sprite + 29], bx
    xor al, al
    mov byte ptr [edx + _sprite + 19], al
    mov byte ptr [edx + _sprite + 20], al
    mov eax, dword ptr [esp + 0x50]
    mov word ptr [edx + _sprite + 23], ax
    mov eax, dword ptr [esp]
    mov word ptr [edx + _sprite + 31], ax
    call HeadRun_
    inc eax
    mov word ptr [edx + _sprite + 39], bx
    {noimm8s} mov esi, 0xffffffff
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    mov word ptr [edx + _sprite + 41], si
    call GrabTimeSlot_
    mov word ptr [ecx + 0x10], bx
    mov ax, word ptr [ebp + 2]
    mov word ptr [ecx + 0xe], ax
    mov word ptr [ecx + 2], bx
    movsx eax, word ptr [ebp + 8]
    cmp eax, -1
    je bullet_at_0cc5
    mov byte ptr [ecx + 0x12], 0
    mov ax, word ptr [ebp + 8]
    jmp bullet_at_0ccd
bullet_at_0cc5:
    mov byte ptr [ecx + 0x12], 1
    mov ax, word ptr [ebp + 0xa]
bullet_at_0ccd:
    movsx esi, ax
    xor ebx, ebx
    xor edx, edx
    mov word ptr [ecx], ax
    mov eax, esi
    call GetSeqPicnum_
    mov edx, eax
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 21], dx
    cmp esi, 0x1f
    jne bullet_at_0cfb
    or byte ptr [eax + _sprite + 13], 0x80
bullet_at_0cfb:
    mov eax, dword ptr [esp + 0x54]
    and ah, 7
    mov word ptr [ecx + 0xc], ax
    mov eax, dword ptr [esp + 0x34]
    mov word ptr [ecx + 0xa], di
    movsx edi, ax
    imul edi, edi, 0x2b
    mov word ptr [ecx + 4], ax
    movsx ebx, word ptr [esp + 0x38]
    mov ax, word ptr [edi + _sprite + 37]
    {noimm8s} or ebx, 0xb0000
    dec eax
    mov edx, ebx
    cwde
    call AddRunRec_
    mov word ptr [ecx + 6], ax
    mov edx, ebx
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ecx + 8], ax
    mov al, byte ptr [esp + 0x58]
    mov byte ptr [ecx + 0x13], al
    mov eax, dword ptr [esp + 0x4c]
    add dword ptr [edi + _sprite + 8], eax
    movsx ebx, word ptr [esp + 0x34]
    mov di, word ptr [edi + _sprite + 33]
bullet_at_0d66:
    imul esi, ebx, 0x2b
    movsx eax, di
    imul edx, eax, 0x25
    mov edi, dword ptr [esi + _sprite + 8]
    cmp edi, dword ptr [edx + _sector + 12]
    jge bullet_at_0daa
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], -1
    jne bullet_at_0d97
    mov eax, dword ptr [edx + _sector + 12]
    mov dword ptr [esi + _sprite + 8], eax
    jmp bullet_at_0daa
bullet_at_0d97:
    mov di, word ptr [eax + _SectAbove]
    movsx edx, di
    mov eax, ebx
    call mychangespritesect_
    jmp bullet_at_0d66
bullet_at_0daa:
    mov eax, dword ptr [esp + 0x54]
    {noimm8s} cmp eax, 0x2710
    jge bullet_at_0de8
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov edi, eax
    mov edx, dword ptr [ebp + 4]
    neg edi
    mov dword ptr [esp + 0x2c], eax
    mov eax, edi
    imul eax, edx
    mov dword ptr [esp + 0x2c], edi
    mov ebx, eax
    mov dword ptr [esp + 0x2c], eax
    sar ebx, 0xb
    mov dword ptr [esp + 0x2c], ebx
    {disp32} jmp bullet_at_0f90
bullet_at_0de8:
    lea edx, [eax - 0x2710]
    mov ebx, dword ptr [ebp + 4]
    mov dword ptr [esp + 0x54], edx
    {noimm8s} cmp ebx, 0x7530
    jbe bullet_at_0e13
    movsx eax, word ptr [esp + 0x38]
    mov edx, dword ptr [esp + 0x54]
    mov word ptr [eax*2 + _nBulletEnemy], dx
    {disp32} jmp bullet_at_0f90
bullet_at_0e13:
    imul edx, edx, 0x2b
    movsx eax, word ptr [esp + 0x54]
    call GetSpriteHeight_
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne bullet_at_0e33
    mov edx, eax
    sar edx, 2
    jmp bullet_at_0e37
bullet_at_0e33:
    mov edx, eax
    sar edx, 1
bullet_at_0e37:
    sub eax, edx
    mov edx, eax
    imul eax, dword ptr [esp + 0x54], 0x2b
    mov ebx, dword ptr [eax + _sprite + 8]
    sub ebx, edx
    movsx edx, word ptr [esp]
    mov dword ptr [esp + 0x28], ebx
    cmp edx, -1
    {disp32} je bullet_at_0f23
    imul edx, edx, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    {disp32} je bullet_at_0f23
    mov esi, dword ptr [eax + _sprite]
    movsx edx, word ptr [eax + _sprite + 35]
    mov ebx, dword ptr [eax + _sprite + 4]
    cmp edx, 0x64
    je bullet_at_0eb6
    movsx edx, word ptr [eax + _sprite + 25]
    mov dword ptr [esp + 0x30], edx
    mov edi, dword ptr [esp + 0x30]
    shl edx, 2
    add edx, edi
    shl edx, 2
    sar edx, 6
    add esi, edx
    movsx edx, word ptr [eax + _sprite + 27]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 2
    sar eax, 6
    jmp bullet_at_0eec
bullet_at_0eb6:
    movsx eax, word ptr [esp + 0x54]
    call GetPlayerFromSprite_
    movsx edx, ax
    cmp edx, -1
    jle bullet_at_0eee
    mov eax, dword ptr [edx*4 + _nPlayerDX]
    mov dword ptr [esp + 0x30], eax
    mov edi, dword ptr [esp + 0x30]
    shl eax, 4
    sub eax, edi
    mov edx, dword ptr [edx*4 + _nPlayerDY]
    add esi, eax
    mov eax, edx
    shl eax, 4
    sub eax, edx
bullet_at_0eec:
    add ebx, eax
bullet_at_0eee:
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov edi, dword ptr [eax + _sprite + 4]
    mov edx, dword ptr [eax + _sprite]
    sub ebx, edi
    sub esi, edx
    mov edx, ebx
    mov eax, esi
    call GetMyAngle_
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    mov dword ptr [esp + 0x50], eax
    mov word ptr [edx + _sprite + 23], ax
    jmp bullet_at_0f4c
bullet_at_0f23:
    imul edx, dword ptr [esp + 0x54], 0x2b
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov esi, dword ptr [edx + _sprite]
    mov edi, dword ptr [eax + _sprite]
    mov ebx, dword ptr [edx + _sprite + 4]
    mov edx, dword ptr [eax + _sprite + 4]
    sub esi, edi
    sub ebx, edx
bullet_at_0f4c:
    imul esi, esi
    mov eax, ebx
    imul eax, ebx
    add eax, esi
    call lsqrt_
    mov ebx, eax
    test eax, eax
    jbe bullet_at_0f8a
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 0x28]
    mov esi, dword ptr [eax + _sprite + 8]
    mov eax, edx
    mov edx, dword ptr [ebp + 4]
    sub eax, esi
    imul edx, eax
    mov dword ptr [esp + 0x2c], edx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    jmp bullet_at_0f8c
bullet_at_0f8a:
    xor eax, eax
bullet_at_0f8c:
    mov dword ptr [esp + 0x2c], eax
bullet_at_0f90:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx edx, word ptr [esp + 0x50]
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    add edx, edx
    movsx eax, byte ptr [eax + _sprite + 16]
    movsx ebx, word ptr [edx + _sintable]
    shl eax, 2
    imul ebx, eax
    mov dword ptr [esp + 0x24], ebx
    mov ebx, dword ptr [esp + 0x50]
    and bh, 7
    movsx ebx, bx
    add ebx, ebx
    movsx esi, word ptr [ebx + _sintable]
    imul eax, esi
    {noimm8s} mov edi, 0xffffffff
    {noimm8s} mov dword ptr [ecx + 0x1c], 0
    mov esi, dword ptr [esp + 0x24]
    mov dword ptr [ecx + 0x18], eax
    movsx eax, word ptr [esp + 0x38]
    mov dword ptr [ecx + 0x14], esi
    mov word ptr [eax*2 + _nBulletEnemy], di
    call MoveBullet_
    test eax, eax
    je bullet_at_100a
    mov dword ptr [esp + 0x34], edi
    jmp bullet_at_104e
bullet_at_100a:
    mov ax, word ptr [ebp + 4]
    mov word ptr [ecx + 0x10], ax
    movsx eax, word ptr [edx + _sintable]
    sar eax, 3
    mov dword ptr [ecx + 0x14], eax
    mov eax, dword ptr [ebp + 4]
    mov edx, dword ptr [ecx + 0x14]
    imul edx, eax
    mov dword ptr [ecx + 0x14], edx
    movsx eax, word ptr [ebx + _sintable]
    sar eax, 3
    mov dword ptr [ecx + 0x18], eax
    mov eax, dword ptr [ebp + 4]
    mov edx, dword ptr [ecx + 0x18]
    imul edx, eax
    mov eax, dword ptr [esp + 0x2c]
    mov dword ptr [ecx + 0x18], edx
    sar eax, 3
    mov dword ptr [ecx + 0x1c], eax
bullet_at_104e:
    movsx eax, word ptr [esp + 0x38]
    movsx edx, word ptr [esp + 0x34]
    shl eax, 0x10
    or eax, edx
bullet_at_105d:
    add esp, 0x3c
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0x10
FuncBullet_:
    push ecx
    push esi
    push edi
    sub esp, 8
    mov edi, eax
    movsx eax, bx
    mov esi, dword ptr [eax*8 + _RunData]
    {noimm8s} and esi, 0xffff
    test esi, esi
    jl bullet_at_108a
    {noimm8s} cmp esi, 0x1f4
    jl bullet_at_10a0
bullet_at_108a:
    {noimm8s} mov ecx, 0x2d7
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4652
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4686
    xor eax, eax
    call __assert_
bullet_at_10a0:
    mov eax, esi
    shl eax, 5
    movsx edx, word ptr [eax + _BulletList]
    mov dx, word ptr [edx*2 + _SeqOffsets]
    mov dword ptr [esp], edx
    mov edx, edi
    {noimm8s} and edx, 0x7f0000
    mov cx, word ptr [eax + _BulletList + 4]
    {noimm8s} cmp edx, 0x90000
    jb bullet_at_10e5
    {disp32} jbe bullet_at_11f8
    {noimm8s} cmp edx, 0xa0000
    {disp32} je bullet_at_1261
    {disp32} jmp bullet_at_124d
bullet_at_10e5:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne bullet_at_124d
    movsx edx, word ptr [esp]
    movsx ebx, word ptr [eax + _BulletList + 2]
    movsx eax, word ptr [edx*2 + _SeqBase]
    add eax, ebx
    mov ax, word ptr [eax*2 + _FrameFlag]
    movsx edi, cx
    mov dword ptr [esp + 4], eax
    mov eax, edi
    call MoveSequence_
    mov eax, dword ptr [esp + 4]
    xor ah, ah
    and al, 0x80
    cwde
    test eax, eax
    je bullet_at_1164
    imul eax, edi, 0x2b
    xor edx, edx
    push 0
    mov dl, byte ptr [eax + _sprite + 17]
    push edx
    movsx edx, word ptr [eax + _sprite + 33]
    push edx
    mov edx, dword ptr [eax + _sprite + 8]
    mov ebx, dword ptr [eax + _sprite + 4]
    push edx
    mov ecx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x2d
    xor ebx, ebx
    call BuildAnim_
bullet_at_1164:
    mov eax, esi
    shl eax, 5
    mov cx, word ptr [eax + _BulletList + 2]
    movsx edx, word ptr [esp]
    inc ecx
    mov di, word ptr [edx*2 + _SeqSize]
    mov word ptr [eax + _BulletList + 2], cx
    cmp cx, di
    jl bullet_at_11be
    cmp byte ptr [eax + _BulletList + 18], 0
    jne bullet_at_11b0
    movsx edx, word ptr [eax + _BulletList + 10]
    shl edx, 5
    mov dx, word ptr [edx + _BulletInfo + 10]
    mov word ptr [eax + _BulletList], dx
    inc byte ptr [eax + _BulletList + 18]
bullet_at_11b0:
    mov eax, esi
    shl eax, 5
    xor edx, edx
    mov word ptr [eax + _BulletList + 2], dx
bullet_at_11be:
    mov eax, esi
    shl eax, 5
    movsx edx, word ptr [eax + _BulletList + 14]
    cmp edx, -1
    je bullet_at_11ee
    mov bx, word ptr [eax + _BulletList + 14]
    dec bx
    mov word ptr [eax + _BulletList + 14], bx
    jne bullet_at_11ee
    movsx eax, si
    call DestroyBullet_
    {disp32} jmp bullet_at_1261
bullet_at_11ee:
    movsx eax, si
    call MoveBullet_
    jmp bullet_at_1261
bullet_at_11f8:
    mov esi, edi
    {noimm8s} and esi, 0xffff
    imul esi, esi, 0x2b
    {noimm8s} mov word ptr [esi + _tsprite + 35], 0x3e8
    movsx edx, word ptr [eax + _BulletList + 10]
    cmp edx, 0xf
    jne bullet_at_122d
    movsx edx, word ptr [esp]
    movsx ebx, word ptr [eax + _BulletList + 2]
    movsx eax, di
    call PlotArrowSequence_
    jmp bullet_at_1261
bullet_at_122d:
    movsx edx, word ptr [esp]
    movsx ebx, word ptr [eax + _BulletList + 2]
    xor ecx, ecx
    movsx eax, di
    call PlotSequence_
    {noimm8s} mov word ptr [esi + _tsprite + 31], 0xffff
    jmp bullet_at_1261
bullet_at_124d:
    {noimm8s} and edi, 0x7f0000
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 4720
    call printf_
    add esp, 8
bullet_at_1261:
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
