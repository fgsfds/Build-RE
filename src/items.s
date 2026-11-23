# Reconstructed items.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
BuildItemAnim_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    movsx edi, ax
    imul eax, edi, 0x2b
    mov dx, word ptr [eax + _sprite + 35]
    {noimm8s} sub edx, 0x38a
    movsx ebp, dx
    mov edx, ebp
    shl edx, 2
    cmp word ptr [edx + _nItemAnimInfo], 0
    {disp32} jl items_at_00bc
    push 0x14
    movsx ebx, word ptr [edx + _nItemAnimInfo + 2]
    push ebx
    movsx ebx, word ptr [eax + _sprite + 33]
    push ebx
    mov ebx, dword ptr [eax + _sprite + 8]
    push ebx
    mov ecx, dword ptr [eax + _sprite + 4]
    push ecx
    movsx ebx, word ptr [edx + _nItemAnimInfo]
    {noimm8s} mov edx, 0x29
    mov ecx, dword ptr [eax + _sprite]
    mov eax, edi
    call BuildAnim_
    mov dword ptr [esp], eax
    cwde
    call GetAnimSprite_
    mov ecx, eax
    cmp ebp, 0x2c
    jne items_at_0088
    cwde
    imul eax, eax, 0x2b
    or byte ptr [eax + _sprite + 12], 2
items_at_0088:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    movsx edi, cx
    mov eax, edi
    movsx edx, word ptr [ebx + _sprite + 35]
    call changespritestat_
    imul eax, edi, 0x2b
    mov edx, dword ptr [esp]
    mov word ptr [eax + _sprite + 31], dx
    mov dx, word ptr [ebx + _sprite + 39]
    mov word ptr [eax + _sprite + 39], dx
    jmp items_at_00da
items_at_00bc:
    {noimm8s} mov ecx, 0xffffffff
    mov dl, byte ptr [edx + _nItemAnimInfo + 2]
    mov word ptr [eax + _sprite + 31], cx
    mov byte ptr [eax + _sprite + 18], dl
    mov byte ptr [eax + _sprite + 17], dl
items_at_00da:
    add esp, 4
items_at_00dd:
    pop ebp
items_at_00de:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
items_at_00e3:
    ret
DestroyItemAnim_:
    cwde
    imul eax, eax, 0x2b
    mov ax, word ptr [eax + _sprite + 31]
    test ax, ax
    jl items_at_00e3
    cwde
    {disp32} jmp DestroyAnim_
ItemFlash_:
    push ebx
    push edx
    {noimm8s} mov ebx, 4
    mov edx, ebx
    mov eax, ebx
    call TintPalette_
    pop edx
    pop ebx
    ret
FillItems_:
    push ebx
    push edx
    push esi
    push edi
    mov edi, eax
    mov dl, 5
    movsx esi, di
    xor eax, eax
items_at_011a:
    mov ebx, esi
    inc eax
    shl ebx, 6
    mov byte ptr [ebx + eax + _PlayerList + 23], dl
    cmp eax, 6
    jl items_at_011a
    {noimm8s} mov word ptr [ebx + _PlayerList + 22], 0x3e8
    cmp esi, dword ptr [_nLocalPlayer]
    jne items_at_0147
    call ItemFlash_
    call SetMagicFrame_
items_at_0147:
    movsx eax, di
    movsx edx, word ptr [eax*2 + _nPlayerItem]
    cmp edx, -1
    jne items_at_015e
    xor edx, edx
    call SetPlayerItem_
items_at_015e:
    pop edi
    pop esi
    pop edx
    pop ebx
    ret
UseEye_:
    push ebx
    push ecx
    push edx
    movsx edx, ax
    mov ebx, edx
    add edx, edx
    shl ebx, 6
    mov cx, word ptr [edx + _nPlayerInvisible]
    mov bx, word ptr [ebx + _PlayerList + 6]
    test cx, cx
    jl items_at_018c
    {noimm8s} mov word ptr [edx + _nPlayerInvisible], 0x384
items_at_018c:
    movsx edx, bx
    imul edx, edx, 0x2b
    or byte ptr [edx + _sprite + 13], 0x80
    movsx edx, ax
    movsx edx, word ptr [edx*2 + _nPlayerFloorSprite]
    cmp edx, -1
    jle items_at_01b3
    imul edx, edx, 0x2b
    or byte ptr [edx + _sprite + 13], 0x80
items_at_01b3:
    mov edx, dword ptr [_nLocalPlayer]
    cwde
    cmp eax, edx
    jne items_at_01d3
    call ItemFlash_
    xor eax, eax
    movsx edx, bx
    mov ax, word ptr [_StaticSound + 62]
    call D3PlayFX_
items_at_01d3:
    pop edx
    pop ecx
    pop ebx
    ret
UseMask_:
    push ebx
    push ecx
    push edx
    cwde
    mov edx, eax
    {noimm8s} mov ebx, 0x546
    shl edx, 6
    {noimm8s} mov ecx, 0x64
    mov word ptr [edx + _PlayerList + 18], bx
    mov ebx, dword ptr [_nLocalPlayer]
    mov word ptr [edx + _PlayerList + 14], cx
    cmp eax, ebx
    jne items_at_021b
    call SetAirFrame_
    xor eax, eax
    movsx edx, word ptr [edx + _PlayerList + 6]
    mov ax, word ptr [_StaticSound + 62]
    call D3PlayFX_
items_at_021b:
    pop edx
    pop ecx
    pop ebx
    ret
UseTorch_:
    push ebx
    push edx
    mov ebx, eax
    cwde
    cmp word ptr [eax*2 + _nPlayerTorch], 0
    jne items_at_0239
    {noimm8s} mov edx, 1
    call SetTorch_
items_at_0239:
    movsx eax, bx
    {noimm8s} mov word ptr [eax*2 + _nPlayerTorch], 0x384
    pop edx
    pop ebx
    ret
UseHeart_:
    push ebx
    push edx
    mov edx, eax
    cwde
    shl eax, 6
    movsx ebx, word ptr [eax + _PlayerList]
    {noimm8s} cmp ebx, 0x320
    jge items_at_0269
    {noimm8s} mov word ptr [eax + _PlayerList], 0x320
items_at_0269:
    mov ebx, dword ptr [_nLocalPlayer]
    movsx edx, dx
    cmp edx, ebx
    jne items_at_029e
    call ItemFlash_
    {noimm8s} mov eax, 1
    call SetHealthFrame_
    mov eax, ebx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 6]
    xor eax, eax
    mov ax, word ptr [_StaticSound + 62]
    call D3PlayFX_
items_at_029e:
    pop edx
    pop ebx
    ret
UseScarab_:
    push ebx
    push edx
    mov edx, eax
    cwde
    shl eax, 6
    movsx ebx, word ptr [eax + _PlayerList + 12]
    {noimm8s} cmp ebx, 0x384
    jge items_at_02c1
    {noimm8s} mov word ptr [eax + _PlayerList + 12], 0x384
items_at_02c1:
    mov ebx, dword ptr [_nLocalPlayer]
    movsx edx, dx
    cmp edx, ebx
    jne items_at_02ec
    call ItemFlash_
    mov eax, ebx
    shl eax, 6
    movsx edx, word ptr [eax + _PlayerList + 6]
    xor eax, eax
    mov ax, word ptr [_StaticSound + 62]
    call D3PlayFX_
items_at_02ec:
    pop edx
    pop ebx
    ret
UseHand_:
    push edx
    movsx edx, ax
    {noimm8s} mov word ptr [edx*2 + _nPlayerDouble], 0x546
    cmp edx, dword ptr [_nLocalPlayer]
    jne items_at_0321
    call ItemFlash_
    xor eax, eax
    shl edx, 6
    mov ax, word ptr [_StaticSound + 62]
    movsx edx, word ptr [edx + _PlayerList + 6]
    call D3PlayFX_
items_at_0321:
    pop edx
    ret
    nop
items_dispatch_0324:
    .long items_at_036c
items_dispatch_0328:
    .long items_at_0380
items_dispatch_032c:
    .long items_at_0376
items_dispatch_0330:
    .long items_at_038a
items_dispatch_0334:
    .long items_at_0358
items_dispatch_0338:
    .long items_at_0362
UseItem_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov ebx, edx
    cmp dx, 5
    ja items_at_0392
    xor eax, eax
    mov ax, dx
    jmp dword ptr cs:[eax*4 + items_dispatch_0324]
items_at_0358:
    movsx eax, cx
    call UseEye_
    jmp items_at_0392
items_at_0362:
    movsx eax, cx
    call UseMask_
    jmp items_at_0392
items_at_036c:
    movsx eax, cx
    call UseHeart_
    jmp items_at_0392
items_at_0376:
    movsx eax, cx
    call UseTorch_
    jmp items_at_0392
items_at_0380:
    movsx eax, cx
    call UseScarab_
    jmp items_at_0392
items_at_038a:
    movsx eax, cx
    call UseHand_
items_at_0392:
    movsx edx, cx
    mov eax, edx
    movsx edi, bx
    shl eax, 6
    dec byte ptr [edi + eax + _PlayerList + 24]
    mov ebp, dword ptr [_nLocalPlayer]
    movsx si, byte ptr [edi + eax + _PlayerList + 24]
    mov di, word ptr [edi*2 + _nItemMagic]
    cmp edx, ebp
    jne items_at_03d0
    mov eax, esi
    add eax, esi
    {noimm8s} add eax, 0x9c
    xor edx, ebp
    cwde
    call BuildStatusAnim_
items_at_03d0:
    test si, si
    jne items_at_03ff
    xor ebx, ebx
items_at_03d7:
    movsx eax, bx
    cmp eax, 6
    je items_at_03f2
    movsx edx, cx
    shl edx, 6
    cmp byte ptr [edx + eax + _PlayerList + 24], 0
    jg items_at_03f2
    inc ebx
    jmp items_at_03d7
items_at_03f2:
    movsx eax, bx
    cmp eax, 6
    jne items_at_03ff
    {noimm8s} mov ebx, 0xffffffff
items_at_03ff:
    movsx ecx, cx
    mov eax, ecx
    shl eax, 6
    sub word ptr [eax + _PlayerList + 22], di
    movsx edx, bx
    mov eax, ecx
    call SetPlayerItem_
    cmp ecx, dword ptr [_nLocalPlayer]
    jne items_at_0425
    call SetMagicFrame_
items_at_0425:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
UseCurItem_:
    push ebx
    push ecx
    push edx
    cwde
    mov dx, word ptr [eax*2 + _nPlayerItem]
    test dx, dx
    jl items_at_0468
    mov ebx, eax
    movsx ecx, dx
    shl ebx, 6
    cmp byte ptr [ecx + ebx + _PlayerList + 24], 0
    jle items_at_0468
    mov cx, word ptr [ecx*2 + _nItemMagic]
    cmp cx, word ptr [ebx + _PlayerList + 22]
    jg items_at_0468
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 15], dl
items_at_0468:
    pop edx
    pop ecx
    pop ebx
    ret
GrabItem_:
    push ebx
    push ecx
    push esi
    mov ecx, eax
    movsx ebx, ax
    mov eax, ebx
    movsx esi, dx
    shl eax, 6
    add eax, esi
    movsx esi, byte ptr [eax + _PlayerList + 24]
    cmp esi, 5
    jl items_at_0490
    xor eax, eax
    pop esi
    pop ecx
    pop ebx
    ret
items_at_0490:
    add ebx, ebx
    mov si, word ptr [ebx + _nPlayerItem]
    inc byte ptr [eax + _PlayerList + 24]
    test si, si
    jl items_at_04a9
    cmp dx, si
    jne items_at_04b4
items_at_04a9:
    movsx edx, dx
    movsx eax, cx
    call SetPlayerItem_
items_at_04b4:
    {noimm8s} mov eax, 1
    pop esi
    pop ecx
    pop ebx
    ret
DropMagic_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_lFinaleStart], 0
    {disp32} jne items_at_056f
    mov dx, word ptr [_nMagicCount]
    dec edx
    mov word ptr [_nMagicCount], dx
    test dx, dx
    {disp32} jg items_at_056f
    cwde
    imul eax, eax, 0x2b
    push 4
    push 0x30
    movsx edx, word ptr [eax + _sprite + 33]
    push edx
    mov ebx, dword ptr [eax + _sprite + 8]
    push ebx
    mov ecx, dword ptr [eax + _sprite + 4]
    {noimm8s} mov edx, 0x40
    push ecx
    xor ebx, ebx
    mov ecx, dword ptr [eax + _sprite]
    {noimm8s} mov eax, 0xffffffff
    call BuildAnim_
    mov edx, eax
    cwde
    call GetAnimSprite_
    movsx esi, ax
    imul eax, esi, 0x2b
    mov word ptr [eax + _sprite + 31], dx
    {noimm8s} push 0x80
    mov ecx, dword ptr [eax + _sprite + 8]
    mov ebx, dword ptr [eax + _sprite + 4]
    mov edx, dword ptr [eax + _sprite]
    movsx eax, word ptr [eax + _sprite + 33]
    call AddFlash_
    {noimm8s} mov edx, 0x3b6
    mov eax, esi
    call changespritestat_
    {noimm8s} mov eax, 2
    call RandomSize_
    mov word ptr [_nMagicCount], ax
items_at_056f:
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InitItems_:
    push ebx
    push edx
    xor edx, edx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [_nRegenerates], dx
    mov word ptr [_nFirstRegenerate], bx
    mov word ptr [_nMagicCount], dx
    pop edx
    pop ebx
    ret
StartRegenerate_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov esi, eax
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov ebx, OFFSET FLAT:_sprite
    {noimm8s} mov edi, 0xffffffff
    movsx ecx, word ptr [_nRegenerates]
    xor edx, edx
    add ebx, eax
    mov ax, word ptr [_nFirstRegenerate]
    jmp items_at_0604
items_at_05bd:
    cmp ax, si
    jne items_at_05f6
    movsx edx, di
    cmp edx, -1
    je items_at_05e3
    movsx eax, si
    imul eax, eax, 0x2b
    imul edx, edx, 0x2b
    mov ax, word ptr [eax + _sprite + 23]
    mov word ptr [edx + _sprite + 23], ax
    jmp items_at_05ed
items_at_05e3:
    mov ax, word ptr [ebx + 0x17]
    mov word ptr [_nFirstRegenerate], ax
items_at_05ed:
    dec word ptr [_nRegenerates]
    jmp items_at_0623
items_at_05f6:
    mov edi, eax
    cwde
    imul eax, eax, 0x2b
    inc edx
    mov ax, word ptr [eax + _sprite + 23]
items_at_0604:
    cmp edx, ecx
    jl items_at_05bd
    xor eax, eax
    mov al, byte ptr [ebx + 0x11]
    mov word ptr [ebx + 0x19], ax
    movsx ax, byte ptr [ebx + 0xe]
    mov word ptr [ebx + 0x1d], ax
    movsx ax, byte ptr [ebx + 0xf]
    mov word ptr [ebx + 0x1b], ax
items_at_0623:
    mov ax, word ptr [_nFirstRegenerate]
    {noimm8s} mov word ptr [ebx + 0x29], 0x546
    mov word ptr [ebx + 0x17], ax
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jg items_at_0651
    mov ax, word ptr [ebx + 0x29]
    {noimm8s} mov ecx, 5
    cwd
    idiv cx
    mov word ptr [ebx + 0x29], ax
items_at_0651:
    {noimm8s} mov word ptr [ebx + 0xc], 0x8000
    mov byte ptr [ebx + 0x11], 1
    mov byte ptr [ebx + 0x12], 1
    mov byte ptr [ebx + 0xf], 1
    mov bx, word ptr [_nRegenerates]
    inc ebx
    mov word ptr [_nFirstRegenerate], si
    mov word ptr [_nRegenerates], bx
    {disp32} jmp items_at_00de
DoRegenerates_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ax, word ptr [_nFirstRegenerate]
    movsx ebp, word ptr [_nRegenerates]
    {disp32} jmp items_at_076a
items_at_0696:
    movsx edi, ax
    imul esi, edi, 0x2b
    {noimm8s} add esi, OFFSET FLAT:_sprite
    mov dx, word ptr [esi + 0x29]
    test dx, dx
    jle items_at_06f0
    mov ecx, edx
    dec ecx
    mov word ptr [esi + 0x29], cx
    test cx, cx
    {disp32} jg items_at_0765
    push 4
    push 0x40
    movsx eax, word ptr [esi + 0x21]
    push eax
    mov edx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    push edx
    mov ecx, dword ptr [esi]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x26
    xor ebx, ebx
    call BuildAnim_
    xor eax, eax
    mov edx, edi
    mov ax, word ptr [_StaticSound + 24]
    call D3PlayFX_
    jmp items_at_0711
items_at_06f0:
    xor eax, eax
    mov bx, word ptr [esi + 0x19]
    mov al, byte ptr [esi + 0x11]
    cmp ax, bx
    jge items_at_0711
    mov ah, al
    mov dl, byte ptr [esi + 0x12]
    add ah, 2
    add dl, 2
    mov byte ptr [esi + 0x11], ah
    mov byte ptr [esi + 0x12], dl
    jmp items_at_0765
items_at_0711:
    mov al, byte ptr [esi + 0x19]
    {noimm8s} mov word ptr [esi + 0x1d], 0
    mov byte ptr [esi + 0x12], al
    mov byte ptr [esi + 0x11], al
    mov al, byte ptr [esi + 0x1b]
    mov byte ptr [esi + 0xf], al
    mov ax, word ptr [esi + 0x1d]
    mov word ptr [esi + 0x1b], ax
    mov word ptr [esi + 0x19], ax
    dec word ptr [_nRegenerates]
    movsx eax, word ptr [esi + 0x23]
    {noimm8s} cmp eax, 0x8d
    jne items_at_074c
    {noimm8s} mov word ptr [esi + 0xc], 0x101
    jmp items_at_0752
items_at_074c:
    {noimm8s} mov word ptr [esi + 0xc], 0
items_at_0752:
    cmp word ptr [_nRegenerates], 0
    jne items_at_0765
    {noimm8s} mov word ptr [_nFirstRegenerate], 0xffff
items_at_0765:
    dec ebp
    mov ax, word ptr [esi + 0x17]
items_at_076a:
    test ebp, ebp
    {disp32} jg items_at_0696
    {disp32} jmp items_at_00dd
ps_module_end:
