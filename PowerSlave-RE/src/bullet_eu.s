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
    mov ax, word ptr [eax + _sprite + 37]
    dec eax
    cwde
    call DoSubRunRec_
    movsx eax, word ptr [edx + _BulletList + 8]
    call SubRunRec_
    mov eax, ebx
    call StopSpriteSound_
    mov eax, ebx
    call mydeletesprite_
    mov eax, dword ptr [_nBulletsFree]
    inc eax
    mov word ptr [eax*2 + _sInputStack + 246], cx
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
    jge bullet_at_0153
    {noimm8s} mov eax, 1
bullet_at_0153:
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
    jb bullet_at_01d3
    cmp dx, 9
    {disp32} jbe bullet_at_024c
    cmp dx, 0xe
    jb bullet_at_01c4
    {disp32} jbe bullet_at_0237
    cmp dx, 0x10
    {disp32} jbe bullet_at_024c
    {disp32} jmp bullet_at_0348
bullet_at_01c4:
    cmp dx, 0xc
    {disp32} jb bullet_at_0348
    {disp32} jmp bullet_at_024c
bullet_at_01d3:
    cmp dx, 1
    {disp32} jb bullet_at_0348
    cmp dx, 2
    jbe bullet_at_024c
    cmp dx, 3
    {disp32} jne bullet_at_0348
    movsx edx, cx
    cmp edx, 0x6b
    {disp32} jg bullet_at_0439
    cmp edx, 0x62
    {disp32} je bullet_at_0439
    mov dx, word ptr [eax + _sprite + 39]
    inc edx
    mov word ptr [eax + _sprite + 39], dx
    movsx eax, dx
    cmp eax, 0xf
    jne bullet_at_0220
    mov eax, ebx
    call IgniteSprite_
bullet_at_0220:
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    {disp32} je bullet_at_0408
    {disp32} jmp bullet_at_0439
bullet_at_0237:
    movsx eax, cx
    cmp eax, 0x6b
    {disp32} jg bullet_at_0439
    cmp eax, 0x62
    {disp32} je bullet_at_0439
bullet_at_024c:
    test cx, cx
    {disp32} je bullet_at_0348
    movsx ebx, cx
    cmp ebx, 0x62
    {disp32} jg bullet_at_0348
    movsx eax, word ptr [esp + 0x18]
    mov dword ptr [esp + 4], eax
    imul edx, eax, 0x2b
    movsx eax, word ptr [esi + 4]
    imul eax, eax, 0x2b
    {noimm8s} add edx, OFFSET FLAT:_sprite
    {noimm8s} add eax, OFFSET FLAT:_sprite
    cmp ebx, 0x62
    je bullet_at_02eb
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
    jmp bullet_at_0348
bullet_at_02eb:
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
bullet_at_0348:
    mov eax, dword ptr [esp + 0x10]
    movsx edx, byte ptr [esi + 0x13]
    mov ax, word ptr [eax]
    cmp edx, 1
    jle bullet_at_035a
    add eax, eax
bullet_at_035a:
    movsx edx, word ptr [esp + 0x14]
    movsx ebx, ax
    movsx eax, word ptr [esp + 0x18]
    call DamageEnemy_
    movsx eax, cx
    cmp eax, 0x5a
    {disp32} jle bullet_at_0408
    {noimm8s} cmp eax, 0xc7
    {disp32} jge bullet_at_0408
    cmp cx, 0x62
    jb bullet_at_03a3
    jbe bullet_at_03b4
    {noimm8s} cmp cx, 0x8d
    jb bullet_at_039d
    jbe bullet_at_03b4
    {noimm8s} cmp cx, 0x98
bullet_at_0399:
    je bullet_at_03b4
    jmp bullet_at_03d8
bullet_at_039d:
    cmp cx, 0x66
    jmp bullet_at_0399
bullet_at_03a3:
    test cx, cx
    jbe bullet_at_03b4
    cmp cx, 0x61
    {disp32} je bullet_at_0439
    jmp bullet_at_03d8
bullet_at_03b4:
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
    jmp bullet_at_0434
bullet_at_03d8:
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
    jle bullet_at_0439
bullet_at_0408:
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
bullet_at_0434:
    call BuildAnim_
bullet_at_0439:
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
    cwde
    {noimm8s} mov edx, 0xffffffff
    mov edi, eax
    mov dword ptr [esp + 0x30], edx
    shl edi, 5
    mov dword ptr [esp + 0x2c], edx
    {noimm8s} add edi, OFFSET FLAT:_BulletList
    mov dword ptr [esp + 0x38], edx
    mov dword ptr [esp + 0x24], eax
    mov ax, word ptr [edi + 0xa]
    mov dword ptr [esp + 0x34], eax
    cwde
    {noimm8s} mov ebp, OFFSET FLAT:_BulletInfo
    shl eax, 5
    add ebp, eax
    mov ax, word ptr [edi + 4]
    mov dword ptr [esp + 0x3c], eax
    cwde
    mov dword ptr [esp + 0x20], eax
    imul esi, eax, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0x14], eax
    mov eax, dword ptr [esi + 4]
    movsx ecx, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x18], eax
    mov ax, word ptr [ecx*2 + _SectFlag]
    mov dword ptr [esp + 0x28], eax
    xor eax, eax
    mov ax, word ptr [edi + 0x10]
    mov ebx, dword ptr [esi + 8]
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0x24]
    mov edx, dword ptr [esp + 0x1c]
    add eax, eax
    {noimm8s} cmp edx, 0x7530
    {disp32} jge bullet_at_06e7
    movsx edx, word ptr [eax + _nBulletEnemy]
    cmp edx, -1
    jle bullet_at_0558
    imul ebx, edx, 0x2b
    mov bx, word ptr [ebx + _sprite + 12]
    {noimm8s} and ebx, 0x101
    movsx ebx, bx
    test ebx, ebx
    jne bullet_at_0542
    {noimm8s} mov word ptr [eax + _nBulletEnemy], 0xffff
    jmp bullet_at_0558
bullet_at_0542:
    push 0x10
    mov ebx, dword ptr [esp + 0x20]
    mov eax, dword ptr [esp + 0x24]
    xor ecx, ecx
    call AngleChase_
    {disp32} jmp bullet_at_05ed
bullet_at_0558:
    movsx eax, word ptr [esp + 0x34]
    cmp eax, 3
    jne bullet_at_05d0
    movsx eax, word ptr [edi + 0xe]
    cmp eax, 8
    jge bullet_at_05be
    mov dh, byte ptr [esi + 0x11]
    mov bl, byte ptr [esi + 0x12]
    dec dh
    add bl, 8
    mov byte ptr [esi + 0x11], dh
    mov byte ptr [esi + 0x12], bl
    {noimm8s} sub dword ptr [edi + 0x1c], 0xc8
    movsx eax, byte ptr [esi + 0xe]
    cmp eax, 0x5a
    jge bullet_at_0590
    add byte ptr [esi + 0xe], 0x23
bullet_at_0590:
    movsx eax, word ptr [edi + 0xe]
    cmp eax, 3
    jne bullet_at_05d0
    {noimm8s} mov word ptr [edi], 0x2d
    {noimm8s} mov word ptr [edi + 2], 0
    mov byte ptr [esi + 0x11], 0x28
    mov byte ptr [esi + 0x12], 0x28
    mov ecx, dword ptr [esi + 8]
    mov byte ptr [esi + 0xe], 0
    {noimm8s} add ecx, 0x200
    mov dword ptr [esi + 8], ecx
    jmp bullet_at_05d0
bullet_at_05be:
    mov ah, byte ptr [esi + 0x11]
    mov dl, byte ptr [esi + 0x12]
    add ah, 4
    add dl, 4
    mov byte ptr [esi + 0x11], ah
    mov byte ptr [esi + 0x12], dl
bullet_at_05d0:
    movsx eax, byte ptr [esi + 0x10]
    push 1
    sar eax, 1
    push eax
    mov ecx, dword ptr [edi + 0x1c]
    mov ebx, dword ptr [edi + 0x18]
    push eax
    movsx eax, word ptr [esp + 0x48]
    mov edx, dword ptr [edi + 0x14]
    call movesprite_
bullet_at_05ed:
    mov dword ptr [esp + 0x10], eax
    cmp dword ptr [esp + 0x10], 0
    je bullet_at_0652
    mov eax, dword ptr [esi]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [esi + 4]
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [esi + 8]
    mov dword ptr [esp + 4], eax
    mov ax, word ptr [esi + 0x21]
    mov dword ptr [esp + 0x30], eax
    mov eax, dword ptr [esp + 0x10]
    mov cl, byte ptr [esp + 0x12]
    and ah, 0x3f
    test cl, 3
    je bullet_at_062d
bullet_at_0624:
    mov dword ptr [esp + 0x2c], eax
    {disp32} jmp bullet_at_087d
bullet_at_062d:
    mov edx, dword ptr [esp + 0x10]
    {noimm8s} and edx, 0xc000
    {noimm8s} cmp edx, 0x8000
    jb bullet_at_0652
    jbe bullet_at_0624
    {noimm8s} cmp edx, 0xc000
    jne bullet_at_0652
    mov dword ptr [esp + 0x38], eax
    {disp32} jmp bullet_at_07f8
bullet_at_0652:
    movsx eax, word ptr [esi + 0x21]
    mov ax, word ptr [eax*2 + _SectFlag]
    movsx edx, word ptr [esp + 0x28]
    {noimm8s} and eax, 0xffff
    xor eax, edx
    test ah, 0x20
    je bullet_at_0681
    movsx eax, word ptr [esp]
    {noimm8s} mov ecx, 1
    call DestroyBullet_
    mov dword ptr [esp + 0x10], ecx
bullet_at_0681:
    mov esi, dword ptr [esp + 0x10]
    test esi, esi
    {disp32} jne bullet_at_0a74
    movsx eax, word ptr [esp + 0x34]
    cmp eax, 0xf
    {disp32} je bullet_at_0a74
    cmp eax, 3
    {disp32} je bullet_at_0a74
    push esi
    movsx esi, word ptr [esp + 0x40]
    imul esi, esi, 0x2b
    mov ecx, dword ptr [esi + _sprite + 8]
    mov ebx, dword ptr [esi + _sprite + 4]
    mov edx, dword ptr [esi + _sprite]
    movsx eax, word ptr [esi + _sprite + 33]
    call AddFlash_
    movsx eax, byte ptr [esi + _sprite + 15]
    cmp eax, 5
    {disp32} je bullet_at_0a74
    mov byte ptr [esi + _sprite + 15], 1
    {disp32} jmp bullet_at_0a74
bullet_at_06e7:
    {noimm8s} mov dword ptr [esp + 0x10], 1
    movsx edx, word ptr [eax + _nBulletEnemy]
    cmp edx, -1
    jle bullet_at_074a
    mov ax, word ptr [eax + _nBulletEnemy]
    movsx ebx, ax
    imul edx, ebx, 0x2b
    mov dword ptr [esp + 0x38], eax
    mov eax, dword ptr [edx + _sprite]
    mov dword ptr [esp + 0xc], eax
    mov eax, dword ptr [edx + _sprite + 4]
    mov dword ptr [esp + 8], eax
    mov eax, ebx
    call GetSpriteHeight_
    sar eax, 1
    mov edx, dword ptr [edx + _sprite + 8]
    sub edx, eax
    movsx eax, word ptr [esp + 0x38]
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 33]
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp + 0x30], eax
    jmp bullet_at_07b5
bullet_at_074a:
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
    lea eax, [esp + 0x44]
    push eax
    lea eax, [esp + 0x3c]
    push eax
    lea eax, [esp + 0x44]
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
    push eax
    mov edx, dword ptr [esp + 0x3c]
    mov eax, dword ptr [esp + 0x38]
    call hitscan_
bullet_at_07b5:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [_lasthitx], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [_lasthity], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [_lasthitz], eax
    mov eax, dword ptr [esp + 0x30]
    mov word ptr [_lasthitsect], ax
    mov eax, dword ptr [esp + 0x2c]
    mov word ptr [_lasthitwall], ax
    mov eax, dword ptr [esp + 0x38]
    mov word ptr [_lasthitsprite], ax
    cwde
    cmp eax, -1
    {disp32} jle bullet_at_0873
bullet_at_07f8:
    movsx eax, byte ptr [esi + 0xf]
    cmp eax, 5
    jne bullet_at_084a
    movsx eax, word ptr [esp + 0x38]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne bullet_at_084a
    call GetPlayerFromSprite_
    movsx ebx, ax
    mov eax, ebx
    shl eax, 6
    cmp word ptr [eax + _PlayerList + 8], 0
    {disp32} jne bullet_at_08e8
    {noimm8s} mov word ptr [eax + _PlayerList + 8], 1
    {noimm8s} mov edx, 7
    mov eax, ebx
    call SetNewWeapon_
    {disp32} jmp bullet_at_08e8
bullet_at_084a:
    movsx eax, word ptr [esp + 0x30]
    push eax
    mov edx, dword ptr [esp + 8]
    mov ebx, dword ptr [esp + 0xc]
    push edx
    mov ecx, dword ptr [esp + 0x14]
    mov eax, edi
    push ebx
    movsx edx, word ptr [esi + 0x1f]
    movsx ebx, word ptr [esp + 0x44]
    call BulletHitsSprite_
    {disp32} jmp bullet_at_08e8
bullet_at_0873:
    movsx eax, word ptr [esp + 0x2c]
    cmp eax, -1
    jle bullet_at_08e8
bullet_at_087d:
    movsx eax, word ptr [esp + 0x2c]
    shl eax, 5
    movsx edx, word ptr [eax + _wall + 14]
    {noimm8s} cmp edx, 0xe14
    jne bullet_at_08e8
    mov dx, word ptr [eax + _wall + 10]
    movsx eax, dx
    cmp eax, -1
    jle bullet_at_08e8
    movsx eax, word ptr [edi + 0xa]
    shl eax, 5
    movsx ebx, byte ptr [edi + 0x13]
    movsx eax, word ptr [eax + _BulletInfo]
    cmp ebx, 1
    jle bullet_at_08bc
    add eax, eax
bullet_at_08bc:
    movsx ebx, ax
    movsx eax, word ptr [esp + 0x2c]
    call GetWallNormal_
    and ah, 7
    movsx edx, dx
    movsx ecx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    movsx eax, word ptr [edx + eax*4 + _sector + 35]
    mov edx, ecx
    call DamageEnemy_
bullet_at_08e8:
    cmp word ptr [esp + 0x38], 0
    {disp32} jge bullet_at_0988
    cmp word ptr [esp + 0x2c], 0
    {disp32} jge bullet_at_0988
    movsx eax, word ptr [esp + 0x30]
    shl eax, 2
    mov ebx, dword ptr [eax + _SectBelow]
    test ebx, ebx
    jl bullet_at_0926
    mov ax, word ptr [ebx*2 + _SectFlag]
    xor al, al
    and ah, 0x20
    {noimm8s} and eax, 0xffff
    jne bullet_at_0935
bullet_at_0926:
    movsx edx, word ptr [esp + 0x30]
    cmp dword ptr [edx*4 + _SectDepth], 0
    je bullet_at_095d
bullet_at_0935:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esi + 8], eax
    movsx edx, word ptr [esp + 0x30]
    movsx eax, word ptr [esp + 0x3c]
    call BuildSplash_
    {disp32} jmp bullet_at_0a6b
bullet_at_095d:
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
    {disp32} jmp bullet_at_0a6b
bullet_at_0988:
    mov eax, dword ptr [esp + 0x2c]
    mov di, word ptr [edi + 0xa]
    test ax, ax
    {disp32} jl bullet_at_0a09
    lea edx, [esp + 8]
    lea eax, [esp + 0xc]
    movsx ebx, word ptr [esi + 0x17]
    call BackUpBullet_
    movsx eax, di
    cmp eax, 3
    jne bullet_at_09c0
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    jne bullet_at_0a2c
bullet_at_09c0:
    {noimm8s} mov eax, 8
    call RandomSize_
    mov edx, eax
    call RandomBit_
    shl edx, 3
    test eax, eax
    jne bullet_at_09da
    neg edx
bullet_at_09da:
    movsx eax, word ptr [ebp + 0xe]
    push eax
    push 0x28
    movsx eax, word ptr [esp + 0x38]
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
    jmp bullet_at_0a2c
bullet_at_0a09:
    mov eax, dword ptr [esp + 0xc]
    mov dword ptr [esi], eax
    mov eax, dword ptr [esp + 8]
    mov dword ptr [esi + 4], eax
    mov eax, dword ptr [esp + 4]
    mov dword ptr [esi + 8], eax
    movsx edx, word ptr [esp + 0x30]
    movsx eax, word ptr [esp + 0x3c]
    call mychangespritesect_
bullet_at_0a2c:
    cmp word ptr [ebp + 0x10], 0
    je bullet_at_0a6b
    mov word ptr [_nRadialBullet], di
    movsx eax, word ptr [esp + 0x3c]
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
bullet_at_0a6b:
    movsx eax, word ptr [esp]
    call DestroyBullet_
bullet_at_0a74:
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
    jl bullet_at_0a90
    cwde
    mov word ptr [eax*2 + _nBulletEnemy], dx
bullet_at_0a90:
    ret
BuildBullet_:
    push esi
    push edi
    push ebp
    sub esp, 0x38
    push eax
    mov esi, edx
    movsx edi, dx
    shl edi, 5
    {noimm8s} add edi, OFFSET FLAT:_BulletInfo
    mov eax, dword ptr [edi + 4]
    {noimm8s} cmp eax, 0x7530
    {disp32} jle bullet_at_0b61
    mov edx, dword ptr [esp + 0x54]
    {noimm8s} cmp edx, 0x2710
    {disp32} jl bullet_at_0b61
    lea ebx, [edx - 0x2710]
    mov dword ptr [esp + 0x54], ebx
    imul ebx, ebx, 0x2b
    {noimm8s} add ebx, OFFSET FLAT:_sprite
    mov ax, word ptr [ebx + 0xc]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je bullet_at_0b5d
    mov al, byte ptr [esp + 0x58]
    mov word ptr [esp + 0xe], si
    movsx esi, word ptr [esp]
    mov byte ptr [esp + 0x17], al
    imul eax, esi, 0x2b
    {noimm8s} mov edx, 0xc8
    movsx eax, word ptr [eax + _sprite + 33]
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
    mov eax, dword ptr [ebx + 4]
    push eax
    mov ecx, dword ptr [ebx]
    lea eax, [esp + 0x10]
    mov ebx, edx
    mov edx, esi
    call BulletHitsSprite_
    mov eax, edi
    call mydeletesprite_
bullet_at_0b53:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp bullet_at_10d1
bullet_at_0b5d:
    mov dword ptr [esp + 0x54], eax
bullet_at_0b61:
    cmp dword ptr [_nBulletsFree], 0
    je bullet_at_0b53
    movsx edx, word ptr [esp]
    imul eax, edx, 0x2b
    movsx ebx, word ptr [eax + _sprite + 35]
    cmp ebx, 0x64
    jne bullet_at_0b8f
    mov eax, edx
    call GetPlayerFromSprite_
    cwde
    mov ax, word ptr [eax*2 + _nPlayerViewSect]
    jmp bullet_at_0b96
bullet_at_0b8f:
    mov ax, word ptr [eax + _sprite + 33]
bullet_at_0b96:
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
    jne bullet_at_0bc8
    mov ebx, eax
    mov dword ptr [esp + 0x4c], eax
    neg ebx
    mov dword ptr [esp + 0x4c], ebx
bullet_at_0bc8:
    movsx eax, word ptr [esp]
    imul eax, eax, 0x2b
    movsx edx, word ptr [esp + 0x34]
    mov ecx, dword ptr [eax + _sprite]
    mov ebp, dword ptr [eax + _sprite + 4]
    mov ebx, dword ptr [eax + _sprite + 8]
    imul eax, edx, 0x2b
    mov dword ptr [eax + _sprite], ecx
    mov dword ptr [eax + _sprite + 8], ebx
    mov ebx, dword ptr [esp + 0x34]
    mov dword ptr [eax + _sprite + 4], ebp
    test bx, bx
    jl bullet_at_0c0c
    {noimm8s} cmp edx, 0x1000
    jl bullet_at_0c22
bullet_at_0c0c:
    {noimm8s} mov ecx, 0x21a
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4516
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4525
    xor eax, eax
    call __assert_
bullet_at_0c22:
    call GrabBullet_
    mov dword ptr [esp + 0x38], eax
    cwde
    {noimm8s} mov edx, 0xffffffff
    mov ecx, eax
    mov word ptr [eax*2 + _nBulletEnemy], dx
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    xor ebx, ebx
    mov dl, 0xc0
    mov word ptr [eax + _sprite + 12], bx
    mov byte ptr [eax + _sprite + 14], dl
    mov dx, word ptr [edi + 0xe]
    xor dh, dh
    and dl, 4
    shl ecx, 5
    movsx edx, dx
    {noimm8s} add ecx, OFFSET FLAT:_BulletList
    test edx, edx
    je bullet_at_0c76
    mov byte ptr [eax + _sprite + 15], 4
    jmp bullet_at_0c7e
bullet_at_0c76:
    xor dh, dh
    mov byte ptr [eax + _sprite + 15], dh
bullet_at_0c7e:
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 16], 0x19
    mov ax, word ptr [edi + 0x12]
    test ax, ax
    jge bullet_at_0c9b
    {noimm8s} mov eax, 0x1e
bullet_at_0c9b:
    movsx edx, word ptr [esp + 0x34]
    imul edx, edx, 0x2b
    mov byte ptr [edx + _sprite + 17], al
    mov byte ptr [edx + _sprite + 18], al
    xor al, al
    mov byte ptr [edx + _sprite + 19], al
    mov byte ptr [edx + _sprite + 20], al
    mov eax, dword ptr [esp + 0x50]
    mov word ptr [edx + _sprite + 23], ax
    xor eax, eax
    mov word ptr [edx + _sprite + 25], ax
    mov word ptr [edx + _sprite + 27], ax
    mov word ptr [edx + _sprite + 29], ax
    mov eax, dword ptr [esp]
    mov word ptr [edx + _sprite + 31], ax
    call HeadRun_
    inc eax
    mov word ptr [edx + _sprite + 37], ax
    {noimm8s} mov eax, 0xffffffff
    xor ebx, ebx
    mov word ptr [edx + _sprite + 41], ax
    {noimm8s} mov eax, 3
    mov word ptr [edx + _sprite + 39], bx
    call GrabTimeSlot_
    mov word ptr [ecx + 0x10], bx
    mov ax, word ptr [edi + 2]
    mov word ptr [ecx + 0xe], ax
    mov word ptr [ecx + 2], bx
    movsx eax, word ptr [edi + 8]
    cmp eax, -1
    je bullet_at_0d38
    mov byte ptr [ecx + 0x12], 0
    mov ax, word ptr [edi + 8]
    jmp bullet_at_0d40
bullet_at_0d38:
    mov byte ptr [ecx + 0x12], 1
    mov ax, word ptr [edi + 0xa]
bullet_at_0d40:
    movsx ebp, ax
    xor ebx, ebx
    xor edx, edx
    mov word ptr [ecx], ax
    mov eax, ebp
    call GetSeqPicnum_
    mov edx, eax
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 21], dx
    cmp ebp, 0x1f
    jne bullet_at_0d6e
    or byte ptr [eax + _sprite + 13], 0x80
bullet_at_0d6e:
    mov eax, dword ptr [esp + 0x54]
    and ah, 7
    mov word ptr [ecx + 0xc], ax
    mov eax, dword ptr [esp + 0x34]
    mov word ptr [ecx + 0xa], si
    movsx esi, ax
    imul esi, esi, 0x2b
    mov word ptr [ecx + 4], ax
    movsx ebx, word ptr [esp + 0x38]
    mov ax, word ptr [esi + _sprite + 37]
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
    add dword ptr [esi + _sprite + 8], eax
    movsx ebx, word ptr [esp + 0x34]
    mov si, word ptr [esi + _sprite + 33]
bullet_at_0dd9:
    imul edx, ebx, 0x2b
    movsx eax, si
    imul esi, eax, 0x25
    mov ebp, dword ptr [edx + _sprite + 8]
    cmp ebp, dword ptr [esi + _sector + 12]
    jge bullet_at_0e1d
    shl eax, 2
    cmp dword ptr [eax + _SectAbove], -1
    jne bullet_at_0e0a
    mov eax, dword ptr [esi + _sector + 12]
    mov dword ptr [edx + _sprite + 8], eax
    jmp bullet_at_0e1d
bullet_at_0e0a:
    mov si, word ptr [eax + _SectAbove]
    movsx edx, si
    mov eax, ebx
    call mychangespritesect_
    jmp bullet_at_0dd9
bullet_at_0e1d:
    mov eax, dword ptr [esp + 0x54]
    {noimm8s} cmp eax, 0x2710
    jge bullet_at_0e5b
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    mov ebp, eax
    mov edx, dword ptr [edi + 4]
    neg ebp
    mov dword ptr [esp + 0x30], eax
    mov eax, ebp
    imul eax, edx
    mov dword ptr [esp + 0x30], ebp
    mov ebx, eax
    mov dword ptr [esp + 0x30], eax
    sar ebx, 0xb
    mov dword ptr [esp + 0x30], ebx
    {disp32} jmp bullet_at_1003
bullet_at_0e5b:
    lea edx, [eax - 0x2710]
    mov ebx, dword ptr [edi + 4]
    mov dword ptr [esp + 0x54], edx
    {noimm8s} cmp ebx, 0x7530
    jbe bullet_at_0e86
    movsx eax, word ptr [esp + 0x38]
    mov edx, dword ptr [esp + 0x54]
    mov word ptr [eax*2 + _nBulletEnemy], dx
    {disp32} jmp bullet_at_1003
bullet_at_0e86:
    imul edx, edx, 0x2b
    movsx eax, word ptr [esp + 0x54]
    call GetSpriteHeight_
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    jne bullet_at_0ea6
    mov edx, eax
    sar edx, 2
    jmp bullet_at_0eaa
bullet_at_0ea6:
    mov edx, eax
    sar edx, 1
bullet_at_0eaa:
    sub eax, edx
    mov edx, eax
    imul eax, dword ptr [esp + 0x54], 0x2b
    mov ebx, dword ptr [eax + _sprite + 8]
    sub ebx, edx
    movsx edx, word ptr [esp]
    mov dword ptr [esp + 0x28], ebx
    cmp edx, -1
    {disp32} je bullet_at_0f96
    imul edx, edx, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    cmp edx, 0x64
    {disp32} je bullet_at_0f96
    mov esi, dword ptr [eax + _sprite]
    movsx edx, word ptr [eax + _sprite + 35]
    mov ebx, dword ptr [eax + _sprite + 4]
    cmp edx, 0x64
    je bullet_at_0f29
    movsx edx, word ptr [eax + _sprite + 25]
    mov dword ptr [esp + 0x2c], edx
    mov ebp, dword ptr [esp + 0x2c]
    shl edx, 2
    add edx, ebp
    shl edx, 2
    sar edx, 6
    add esi, edx
    movsx edx, word ptr [eax + _sprite + 27]
    mov eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 2
    sar eax, 6
    jmp bullet_at_0f5f
bullet_at_0f29:
    movsx eax, word ptr [esp + 0x54]
    call GetPlayerFromSprite_
    movsx edx, ax
    cmp edx, -1
    jle bullet_at_0f61
    mov eax, dword ptr [edx*4 + _nPlayerDX]
    mov dword ptr [esp + 0x2c], eax
    mov ebp, dword ptr [esp + 0x2c]
    shl eax, 4
    sub eax, ebp
    mov edx, dword ptr [edx*4 + _nPlayerDY]
    add esi, eax
    mov eax, edx
    shl eax, 4
    sub eax, edx
bullet_at_0f5f:
    add ebx, eax
bullet_at_0f61:
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov ebp, dword ptr [eax + _sprite + 4]
    mov edx, dword ptr [eax + _sprite]
    sub ebx, ebp
    sub esi, edx
    mov edx, ebx
    mov eax, esi
    call GetMyAngle_
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    mov dword ptr [esp + 0x50], eax
    mov word ptr [edx + _sprite + 23], ax
    jmp bullet_at_0fbf
bullet_at_0f96:
    imul edx, dword ptr [esp + 0x54], 0x2b
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov esi, dword ptr [edx + _sprite]
    mov ebp, dword ptr [eax + _sprite]
    mov ebx, dword ptr [edx + _sprite + 4]
    mov edx, dword ptr [eax + _sprite + 4]
    sub esi, ebp
    sub ebx, edx
bullet_at_0fbf:
    imul esi, esi
    mov eax, ebx
    imul eax, ebx
    add eax, esi
    call lsqrt_
    mov ebx, eax
    test eax, eax
    jbe bullet_at_0ffd
    movsx eax, word ptr [esp + 0x34]
    imul eax, eax, 0x2b
    mov edx, dword ptr [esp + 0x28]
    mov esi, dword ptr [eax + _sprite + 8]
    mov eax, edx
    mov edx, dword ptr [edi + 4]
    sub eax, esi
    imul edx, eax
    mov dword ptr [esp + 0x30], edx
    mov eax, edx
    sar edx, 0x1f
    idiv ebx
    jmp bullet_at_0fff
bullet_at_0ffd:
    xor eax, eax
bullet_at_0fff:
    mov dword ptr [esp + 0x30], eax
bullet_at_1003:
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
    {noimm8s} mov dword ptr [ecx + 0x1c], 0
    mov esi, dword ptr [esp + 0x24]
    mov dword ptr [ecx + 0x18], eax
    movsx eax, word ptr [esp + 0x38]
    mov dword ptr [ecx + 0x14], esi
    {noimm8s} mov word ptr [eax*2 + _nBulletEnemy], 0xffff
    call MoveBullet_
    test eax, eax
    je bullet_at_107e
    {noimm8s} mov dword ptr [esp + 0x34], 0xffffffff
    jmp bullet_at_10c2
bullet_at_107e:
    mov ax, word ptr [edi + 4]
    mov word ptr [ecx + 0x10], ax
    movsx eax, word ptr [edx + _sintable]
    sar eax, 3
    mov dword ptr [ecx + 0x14], eax
    mov eax, dword ptr [edi + 4]
    mov edx, dword ptr [ecx + 0x14]
    imul edx, eax
    mov dword ptr [ecx + 0x14], edx
    movsx eax, word ptr [ebx + _sintable]
    sar eax, 3
    mov dword ptr [ecx + 0x18], eax
    mov eax, dword ptr [edi + 4]
    mov edx, dword ptr [ecx + 0x18]
    imul edx, eax
    mov eax, dword ptr [esp + 0x30]
    mov dword ptr [ecx + 0x18], edx
    sar eax, 3
    mov dword ptr [ecx + 0x1c], eax
bullet_at_10c2:
    movsx eax, word ptr [esp + 0x38]
    movsx edx, word ptr [esp + 0x34]
    shl eax, 0x10
    or eax, edx
bullet_at_10d1:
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
    jl bullet_at_10fe
    {noimm8s} cmp esi, 0x1f4
    jl bullet_at_1114
bullet_at_10fe:
    {noimm8s} mov ecx, 0x2ea
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 4516
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 4550
    xor eax, eax
    call __assert_
bullet_at_1114:
    mov eax, esi
    shl eax, 5
    movsx edx, word ptr [eax + _BulletList]
    mov dx, word ptr [edx*2 + _SeqOffsets]
    mov dword ptr [esp], edx
    mov edx, edi
    {noimm8s} and edx, 0x7f0000
    mov cx, word ptr [eax + _BulletList + 4]
    {noimm8s} cmp edx, 0x90000
    jb bullet_at_1159
    {disp32} jbe bullet_at_126c
    {noimm8s} cmp edx, 0xa0000
    {disp32} je bullet_at_12d5
    {disp32} jmp bullet_at_12c1
bullet_at_1159:
    {noimm8s} cmp edx, 0x20000
    {disp32} jne bullet_at_12c1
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
    je bullet_at_11d8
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
bullet_at_11d8:
    mov eax, esi
    shl eax, 5
    mov cx, word ptr [eax + _BulletList + 2]
    movsx edx, word ptr [esp]
    inc ecx
    mov di, word ptr [edx*2 + _SeqSize]
    mov word ptr [eax + _BulletList + 2], cx
    cmp cx, di
    jl bullet_at_1232
    cmp byte ptr [eax + _BulletList + 18], 0
    jne bullet_at_1224
    movsx edx, word ptr [eax + _BulletList + 10]
    shl edx, 5
    mov dx, word ptr [edx + _BulletInfo + 10]
    mov word ptr [eax + _BulletList], dx
    inc byte ptr [eax + _BulletList + 18]
bullet_at_1224:
    mov eax, esi
    shl eax, 5
    xor edx, edx
    mov word ptr [eax + _BulletList + 2], dx
bullet_at_1232:
    mov eax, esi
    shl eax, 5
    movsx edx, word ptr [eax + _BulletList + 14]
    cmp edx, -1
    je bullet_at_1262
    mov bx, word ptr [eax + _BulletList + 14]
    dec bx
    mov word ptr [eax + _BulletList + 14], bx
    jne bullet_at_1262
    movsx eax, si
    call DestroyBullet_
    {disp32} jmp bullet_at_12d5
bullet_at_1262:
    movsx eax, si
    call MoveBullet_
    jmp bullet_at_12d5
bullet_at_126c:
    mov esi, edi
    {noimm8s} and esi, 0xffff
    imul esi, esi, 0x2b
    {noimm8s} mov word ptr [esi + _tsprite + 35], 0x3e8
    movsx edx, word ptr [eax + _BulletList + 10]
    cmp edx, 0xf
    jne bullet_at_12a1
    movsx edx, word ptr [esp]
    movsx ebx, word ptr [eax + _BulletList + 2]
    movsx eax, di
    call PlotArrowSequence_
    jmp bullet_at_12d5
bullet_at_12a1:
    movsx edx, word ptr [esp]
    movsx ebx, word ptr [eax + _BulletList + 2]
    xor ecx, ecx
    movsx eax, di
    call PlotSequence_
    {noimm8s} mov word ptr [esi + _tsprite + 31], 0xffff
    jmp bullet_at_12d5
bullet_at_12c1:
    {noimm8s} and edi, 0x7f0000
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 4584
    call DebugOut_
    add esp, 8
bullet_at_12d5:
    add esp, 8
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
