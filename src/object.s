# Reconstructed object.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitObjects_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 0xa0
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:_sTrail
    mov word ptr [_ObjectCount], dx
    mov word ptr [_nTraps], dx
    mov word ptr [_nDrips], dx
    mov word ptr [_nBobs], dx
    mov word ptr [_nTrails], dx
    mov word ptr [_nTrailPoints], dx
    mov word ptr [_nMoveSects], dx
    {noimm8s} mov edx, 0xff
    xor ecx, ecx
    call memset_
    mov word ptr [_nEnergyBlocks], cx
    mov word ptr [_nDronePitch], cx
    mov word ptr [_nFinaleStage], cx
    xor edx, edx
    xor ebx, ebx
    mov dword ptr [_lFinaleStart], edx
    mov word ptr [_nSmokeSparks], bx
    pop edx
    pop ecx
    pop ebx
    ret
InitElev_:
    {noimm8s} mov word ptr [_ElevCount], 0x400
    ret
BuildWallSprite_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    movsx ebx, ax
    mov ecx, ebx
    shl ecx, 3
    add ecx, ebx
    shl ecx, 2
    add ecx, ebx
    mov dx, word ptr [ecx + _sector]
    movsx eax, dx
    shl eax, 5
    mov edi, dword ptr [eax + _wall]
    inc edx
    mov dword ptr [esp + 4], edi
    mov edi, dword ptr [eax + _wall + 4]
    movsx eax, dx
    shl eax, 5
    mov edx, dword ptr [eax + _wall]
    mov ebp, dword ptr [eax + _wall + 4]
    mov dword ptr [esp], edx
    mov eax, ebx
    {noimm8s} mov edx, 0x191
    mov ebx, dword ptr [esp]
    call insertsprite_
    mov edx, dword ptr [esp + 4]
    add edx, ebx
    mov esi, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebx, si
    imul ebx, ebx, 0x2b
    lea edx, [edi + ebp]
    mov dword ptr [ebx + _sprite], eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edi, dword ptr [ecx + _sector + 12]
    mov edx, dword ptr [ecx + _sector + 16]
    add edx, edi
    mov dword ptr [ebx + _sprite + 4], eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    {noimm8s} mov edx, 0xffff8000
    mov dword ptr [ebx + _sprite + 8], eax
    mov eax, esi
    mov word ptr [ebx + _sprite + 12], dx
    add esp, 8
    {disp32} jmp object_at_232e
FindWallSprites_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x10
    push eax
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    add edx, eax
    {noimm8s} mov ecx, 0x7fffffff
    {noimm8s} mov edi, 0x80000002
    mov ax, word ptr [edx + _sector]
    mov dx, word ptr [edx + _sector + 2]
    mov dword ptr [esp + 8], ecx
    mov dword ptr [esp + 0xc], edx
    mov edx, ecx
    mov esi, edi
    xor edx, ecx
    jmp object_at_01cb
object_at_017d:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall]
    cmp ebp, dword ptr [esp + 8]
    jge object_at_0193
    mov dword ptr [esp + 8], ebp
object_at_0193:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall]
    cmp esi, ebp
    jge object_at_01a5
    mov esi, ebp
object_at_01a5:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall + 4]
    cmp ecx, ebp
    jle object_at_01b7
    mov ecx, ebp
object_at_01b7:
    movsx ebx, ax
    shl ebx, 5
    mov ebp, dword ptr [ebx + _wall + 4]
    cmp edi, ebp
    jge object_at_01c9
    mov edi, ebp
object_at_01c9:
    inc eax
    inc edx
object_at_01cb:
    movsx ebx, word ptr [esp + 0xc]
    cmp edx, ebx
    jl object_at_017d
    {noimm8s} mov edx, 0xffffffff
    mov ebx, dword ptr [esp + 8]
    sub ecx, 5
    add esi, 5
    add edi, 5
    xor eax, eax
    sub ebx, 5
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 8], ebx
    xor edx, edx
object_at_01f5:
    cmp word ptr [eax + _sprite + 37], 0
    jne object_at_0248
    mov bx, word ptr [eax + _sprite + 12]
    xor bh, bh
    and bl, 0x50
    movsx ebx, bx
    cmp ebx, 0x50
    jne object_at_0248
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [esp + 4], ebx
    mov ebp, dword ptr [esp + 4]
    mov ebx, dword ptr [eax + _sprite + 4]
    cmp ebp, dword ptr [esp + 8]
    jl object_at_0248
    cmp esi, ebp
    jl object_at_0248
    cmp ebx, ecx
    jl object_at_0248
    cmp ebx, edi
    jg object_at_0248
    mov ebx, dword ptr [esp + 0x10]
    mov dword ptr [esp + 0x10], edx
    mov word ptr [eax + _sprite + 31], bx
object_at_0248:
    inc edx
    add eax, 0x2b
    {noimm8s} cmp edx, 0x1000
    jl object_at_01f5
    cmp word ptr [esp + 0x10], 0
    {disp32} jge object_at_02df
    mov edx, dword ptr [esp + 8]
    add edx, esi
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    lea edx, [ecx + edi]
    mov esi, eax
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    movsx ebx, word ptr [esp]
    {noimm8s} mov edx, 0x191
    mov ecx, eax
    mov eax, ebx
    call insertsprite_
    mov dword ptr [esp + 0x10], eax
    cwde
    imul eax, eax, 0x2b
    mov edx, ebx
    shl edx, 3
    add edx, ebx
    mov dword ptr [eax + _sprite], esi
    mov edx, dword ptr [ebx + edx*4 + _sector + 16]
    mov dword ptr [eax + _sprite + 4], ecx
    {noimm8s} mov ebx, 0xffff8000
    mov dword ptr [eax + _sprite + 8], edx
    mov word ptr [eax + _sprite + 12], bx
    {noimm8s} mov edx, 0xffffffff
    xor ecx, ecx
    mov word ptr [eax + _sprite + 31], dx
    mov word ptr [eax + _sprite + 37], cx
    mov word ptr [eax + _sprite + 39], cx
object_at_02df:
    mov eax, dword ptr [esp + 0x10]
    add esp, 0x14
    {disp32} jmp object_at_232e
BuildElevF_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp word ptr [_ElevCount], 0
    jg object_at_0310
    {noimm8s} mov ecx, 0x137
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1869
    xor eax, eax
    call __assert_
object_at_0310:
    mov bx, word ptr [_ElevCount]
    test bx, bx
    jg object_at_0326
    {noimm8s} mov edx, 0xffffffff
    {disp32} jmp object_at_0404
object_at_0326:
    mov ecx, ebx
    dec ecx
    movsx ebx, cx
    mov edx, ebx
    {noimm8s} mov edi, 2
    shl edx, 3
    mov eax, dword ptr [esp + 0x24]
    sub edx, ebx
    mov word ptr [_ElevCount], cx
    mov esi, ecx
    mov word ptr [edx*8 + _Elevator], di
    {noimm8s} mov ecx, 0xffffffff
    mov dword ptr [edx*8 + _Elevator + 6], eax
    mov word ptr [edx*8 + _Elevator + 50], cx
    mov eax, dword ptr [esp + 0x28]
    mov dword ptr [edx*8 + _Elevator + 10], eax
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [edx*8 + _Elevator + 2], ax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [edx*8 + _Elevator + 4], ax
    xor eax, eax
    mov word ptr [edx*8 + _Elevator + 14], ax
    mov word ptr [edx*8 + _Elevator + 16], ax
    mov edi, dword ptr [esp + 0x20]
    mov word ptr [edx*8 + _Elevator + 54], ax
    test di, di
    jge object_at_03b5
    movsx eax, word ptr [esp + 0x1c]
    call BuildWallSprite_
    mov dword ptr [esp + 0x20], eax
object_at_03b5:
    movsx ebx, si
    mov edx, ebx
    shl edx, 3
    mov eax, dword ptr [esp + 0x20]
    sub edx, ebx
    mov edi, dword ptr [esp + 0x2c]
    lea ebx, [esp + 0x30]
    mov word ptr [edx*8 + _Elevator + 52], ax
object_at_03d3:
    movsx ecx, si
    imul edx, ecx, 0x38
    mov ax, word ptr [edx + _Elevator + 14]
    cmp ax, di
    jge object_at_0402
    movsx ecx, ax
    inc eax
    shl ecx, 2
    mov word ptr [edx + _Elevator + 14], ax
    add edx, ecx
    mov ecx, dword ptr [ebx]
    add ebx, 4
    mov dword ptr [edx + _Elevator + 18], ecx
    jmp object_at_03d3
object_at_0402:
    mov edx, ecx
object_at_0404:
    mov eax, edx
    {disp32} jmp object_at_232f
BuildElevC_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, dword ptr [esp + 0x28]
    cmp word ptr [_ElevCount], 0
    jg object_at_0434
    {noimm8s} mov ecx, 0x161
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1869
    xor eax, eax
    call __assert_
object_at_0434:
    mov bx, word ptr [_ElevCount]
    test bx, bx
    jg object_at_0447
    {noimm8s} mov edx, 0xffffffff
    jmp object_at_0404
object_at_0447:
    mov ecx, ebx
    dec ecx
    movsx eax, cx
    mov edx, eax
    shl edx, 3
    sub edx, eax
    mov eax, dword ptr [esp + 0x18]
    mov word ptr [edx*8 + _Elevator], ax
    xor ah, ah
    and al, 4
    mov word ptr [_ElevCount], cx
    cwde
    mov esi, ecx
    test eax, eax
    je object_at_047e
    mov eax, edi
    cwd
    {load} sub ax, dx
    sar ax, 1
    mov edi, eax
object_at_047e:
    movsx eax, si
    mov edx, eax
    shl edx, 3
    sub edx, eax
    movsx ebx, di
    xor edi, edi
    mov dword ptr [edx*8 + _Elevator + 6], ebx
    mov word ptr [edx*8 + _Elevator + 14], di
    mov word ptr [edx*8 + _Elevator + 54], di
    movsx eax, word ptr [esp + 0x2c]
    mov word ptr [edx*8 + _Elevator + 16], di
    {noimm8s} mov ebx, 0xffffffff
    mov dword ptr [edx*8 + _Elevator + 10], eax
    mov eax, dword ptr [esp + 0x1c]
    mov word ptr [edx*8 + _Elevator + 50], bx
    mov word ptr [edx*8 + _Elevator + 2], ax
    mov eax, dword ptr [esp + 0x20]
    mov ecx, dword ptr [esp + 0x24]
    mov word ptr [edx*8 + _Elevator + 4], ax
    test cx, cx
    jge object_at_04f0
    cwde
    call BuildWallSprite_
    mov dword ptr [esp + 0x24], eax
object_at_04f0:
    movsx eax, si
    mov edx, eax
    shl edx, 3
    lea ebx, [esp + 0x34]
    sub edx, eax
    mov eax, dword ptr [esp + 0x24]
    mov edi, dword ptr [esp + 0x30]
    mov word ptr [edx*8 + _Elevator + 52], ax
object_at_050e:
    movsx ecx, si
    imul edx, ecx, 0x38
    mov ax, word ptr [edx + _Elevator + 14]
    cmp ax, di
    {disp32} jge object_at_0402
    movsx ecx, ax
    inc eax
    shl ecx, 2
    mov word ptr [edx + _Elevator + 14], ax
    add edx, ecx
    mov ecx, dword ptr [ebx]
    add ebx, 4
    mov dword ptr [edx + _Elevator + 18], ecx
    jmp object_at_050e
LongSeek_:
    sub edx, dword ptr [eax]
    test edx, edx
    jge object_at_0551
    neg ebx
    cmp ebx, edx
    jle object_at_054f
    mov edx, ebx
object_at_054f:
    add dword ptr [eax], edx
object_at_0551:
    test edx, edx
    jle object_at_055d
    cmp ecx, edx
    jge object_at_055b
    mov edx, ecx
object_at_055b:
    add dword ptr [eax], edx
object_at_055d:
    mov eax, edx
    ret
CheckSectorSprites_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push edx
    xor edx, edx
    mov ebx, dword ptr [esp]
    mov dword ptr [esp + 4], edx
    test bx, bx
    jne object_at_05b7
    cwde
    mov ax, word ptr [eax*2 + _headspritesect]
    jmp object_at_05a8
object_at_0582:
    imul eax, ecx, 0x2b
    mov ax, word ptr [eax + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    je object_at_05a0
object_at_0596:
    {noimm8s} mov eax, 1
    {disp32} jmp object_at_0696
object_at_05a0:
    mov ax, word ptr [ecx*2 + _nextspritesect]
object_at_05a8:
    movsx ecx, ax
    cmp ecx, -1
    jne object_at_0582
    xor eax, eax
    {disp32} jmp object_at_0696
object_at_05b7:
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    mov edx, ebx
    add eax, ebx
    mov ebp, dword ptr [edx + eax*4 + _sector + 16]
    mov ecx, dword ptr [edx + eax*4 + _sector + 12]
    mov di, word ptr [ebx*2 + _headspritesect]
    sub ebp, ecx
    {disp32} jmp object_at_0686
object_at_05e0:
    imul ecx, esi, 0x2b
    mov ax, word ptr [ecx + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je object_at_067b
    mov eax, esi
    call GetSpriteHeight_
    cmp ebp, eax
    {disp32} jge object_at_067b
    movsx eax, word ptr [esp]
    cmp eax, 1
    jne object_at_0596
    {noimm8s} mov eax, 1
    {noimm8s} mov ebx, 5
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [esp + 4], eax
    mov eax, esi
    call DamageEnemy_
    movsx eax, word ptr [ecx + _sprite + 35]
    cmp eax, 0x64
    jne object_at_067b
    mov eax, esi
    call GetPlayerFromSprite_
    cwde
    shl eax, 6
    cmp word ptr [eax + _PlayerList], 0
    jg object_at_067b
    mov ax, word ptr [ecx + _sprite + 33]
    mov ebx, dword ptr [ecx + _sprite + 4]
    or ah, 0x40
    mov edx, dword ptr [ecx + _sprite]
    cwde
    xor esi, esi
    push eax
    mov eax, dword ptr [ecx + _sprite + 8]
    mov si, word ptr [_StaticSound + 120]
    mov ecx, eax
    mov eax, esi
    call PlayFXAtXYZ_
object_at_067b:
    movsx edi, di
    mov di, word ptr [edi*2 + _nextspritesect]
object_at_0686:
    movsx esi, di
    cmp esi, -1
    {disp32} jne object_at_05e0
    mov eax, dword ptr [esp + 4]
object_at_0696:
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
MoveSectorSprites_:
    push ebx
    push ecx
    mov ecx, edx
    movsx edx, ax
    mov dx, word ptr [edx*2 + _headspritesect]
    jmp object_at_06d3
object_at_06b0:
    imul eax, eax, 0x2b
    movsx ebx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp ebx, 0xc8
    je object_at_06c8
    add dword ptr [eax + _sprite + 8], ecx
object_at_06c8:
    movsx edx, dx
    mov dx, word ptr [edx*2 + _nextspritesect]
object_at_06d3:
    movsx eax, dx
    cmp eax, -1
    jne object_at_06b0
    pop ecx
    pop ebx
    ret
StartElevSound_:
    xor dh, dh
    and dl, 2
    movsx edx, dx
    test edx, edx
    je object_at_06f6
    movsx edx, ax
    movsx eax, word ptr [_nElevSound]
    jmp object_at_0700
object_at_06f6:
    movsx edx, ax
    movsx eax, word ptr [_nStoneSound]
object_at_0700:
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    {disp32} jmp D3PlayFX_
FuncElev_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x28
    mov ebp, eax
    mov dword ptr [esp + 0x1c], ebx
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl object_at_0739
    movsx eax, si
    {noimm8s} cmp eax, 0x400
    jl object_at_074f
object_at_0739:
    {noimm8s} mov ecx, 0x1eb
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1881
    xor eax, eax
    call __assert_
object_at_074f:
    movsx edx, si
    mov eax, edx
    shl eax, 3
    sub eax, edx
    mov dx, word ptr [eax*8 + _Elevator + 2]
    mov dword ptr [esp + 0x24], edx
    movsx edx, dx
    {noimm8s} mov ecx, OFFSET FLAT:_channel
    mov ebx, edx
    mov ax, word ptr [eax*8 + _Elevator]
    shl ebx, 3
    mov dword ptr [esp + 0x20], eax
    add ecx, ebx
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 0xc], ecx
    test bx, bx
    jl object_at_0795
    {noimm8s} cmp edx, 0x1000
    jl object_at_07ab
object_at_0795:
    {noimm8s} mov ecx, 0x1f1
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1905
    xor eax, eax
    call __assert_
object_at_07ab:
    mov eax, ebp
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_0943
    mov edx, dword ptr [esp + 0x20]
    xor dh, dh
    and dl, 0x10
    mov dword ptr [esp + 0x14], edx
    {noimm8s} cmp eax, 0x10000
    jbe object_at_07e1
    {noimm8s} cmp eax, 0x20000
    {disp32} je object_at_094b
    {disp32} jmp object_at_0943
object_at_07e1:
    mov eax, dword ptr [esp + 0x20]
    xor ah, ah
    and al, 8
    mov edx, dword ptr [esp + 0xc]
    cwde
    mov dx, word ptr [edx + 4]
    test eax, eax
    je object_at_080c
    test dx, dx
    je object_at_0805
    {noimm8s} mov edi, 1
    {disp32} jmp object_at_08bd
object_at_0805:
    xor edi, edi
    {disp32} jmp object_at_08bd
object_at_080c:
    movsx eax, word ptr [esp + 0x14]
    test eax, eax
    je object_at_0867
    movsx edx, si
    mov ebp, edx
    shl ebp, 3
    sub ebp, edx
    shl ebp, 3
    cmp word ptr [ebp + _Elevator + 50], 0
    {disp32} jge object_at_08bd
    movsx eax, word ptr [esp + 0x1c]
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebp + _Elevator + 50], ax
    movsx edx, word ptr [esp + 0x20]
    movsx eax, word ptr [ebp + _Elevator + 52]
    {noimm8s} mov edi, 1
    call StartElevSound_
    jmp object_at_08bd
object_at_0867:
    test dx, dx
    jl object_at_0805
    movsx ebx, si
    mov eax, ebx
    shl eax, 3
    sub eax, ebx
    shl eax, 3
    cmp dx, word ptr [eax + _Elevator + 16]
    je object_at_08a6
    cmp dx, word ptr [eax + _Elevator + 14]
    jge object_at_08a6
    movsx edx, word ptr [esp + 0x24]
    mov dx, word ptr [edx*8 + _channel + 4]
    {noimm8s} mov edi, 1
    mov word ptr [eax + _Elevator + 16], dx
    jmp object_at_08bd
object_at_08a6:
    movsx ebx, si
    mov eax, ebx
    shl eax, 3
    sub eax, ebx
    {noimm8s} mov edi, 1
    mov word ptr [eax*8 + _Elevator + 54], dx
object_at_08bd:
    test di, di
    je object_at_0912
    movsx edx, si
    mov esi, edx
    shl esi, 3
    sub esi, edx
    shl esi, 3
    cmp word ptr [esi + _Elevator + 50], 0
    {disp32} jge object_at_0943
    movsx edx, word ptr [esp + 0x1c]
    movsx eax, word ptr [_NewRun]
    mov edx, dword ptr [edx*8 + _RunData]
    call AddRunRec_
    mov word ptr [esi + _Elevator + 50], ax
object_at_08fc:
    movsx edx, word ptr [esp + 0x20]
    movsx eax, word ptr [esi + _Elevator + 52]
    call StartElevSound_
    {disp32} jmp object_at_0943
object_at_0912:
    movsx edx, si
    mov esi, edx
    shl esi, 3
    sub esi, edx
    shl esi, 3
    mov dx, word ptr [esi + _Elevator + 50]
    test dx, dx
    {disp32} jl object_at_0943
    movsx eax, dx
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    mov word ptr [esi + _Elevator + 50], bx
object_at_0943:
    add esp, 0x28
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_094b:
    movsx eax, si
    mov esi, eax
    shl esi, 3
    sub esi, eax
    shl esi, 3
    mov ax, word ptr [esi + _Elevator + 4]
    mov dword ptr [esp + 0x18], eax
    mov eax, dword ptr [esp + 0x20]
    xor ah, ah
    and al, 2
    cwde
    mov di, word ptr [esi + _Elevator + 52]
    test eax, eax
    {disp32} je object_at_0a87
    movsx eax, word ptr [esi + _Elevator + 16]
    mov edx, dword ptr [esi + eax*4 + _Elevator + 18]
    movsx eax, word ptr [esp + 0x18]
    mov dword ptr [esp + 8], eax
    mov ebx, eax
    shl eax, 3
    add eax, ebx
    shl eax, 2
    mov ecx, dword ptr [esi + _Elevator + 10]
    add eax, ebx
    mov ebp, dword ptr [esi + _Elevator + 6]
    {noimm8s} add eax, OFFSET FLAT:_sector
    mov ebx, ebp
    add eax, 0x10
    call LongSeek_
    mov ebx, eax
    mov ebp, eax
    test eax, eax
    jne object_at_0a38
    movsx eax, word ptr [esp + 0x14]
    test eax, eax
    je object_at_09eb
    mov dl, byte ptr [esi + _Elevator + 16]
    xor dl, 1
    movsx eax, di
    mov byte ptr [esi + _Elevator + 16], dl
    movsx edx, word ptr [esp + 0x20]
    call StartElevSound_
    {disp32} jmp object_at_0bd1
object_at_09eb:
    movsx eax, di
    call StopSpriteSound_
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [esp + 0x24]
    mov word ptr [esi + _Elevator + 50], bx
    call ReadyChannel_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _Elevator + 52]
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    {disp32} jmp object_at_0bd1
object_at_0a38:
    mov edx, eax
    mov eax, dword ptr [esp + 8]
    call MoveSectorSprites_
    test ebx, ebx
    {disp32} jge object_at_0bd1
    {noimm8s} mov edx, 2
    mov eax, dword ptr [esp + 8]
    call CheckSectorSprites_
    test ax, ax
    {disp32} je object_at_0bd1
object_at_0a62:
    movsx eax, word ptr [esp + 0x24]
    cmp word ptr [eax*8 + _channel + 4], 0
    sete al
    xor ah, ah
    movsx edx, ax
    movsx eax, word ptr [esp + 0x24]
    call ChangeChannel_
    {disp32} jmp object_at_0943
object_at_0a87:
    movsx ebx, word ptr [esp + 0x18]
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    {noimm8s} mov edx, OFFSET FLAT:_sector
    add eax, ebx
    add edx, eax
    mov eax, dword ptr [edx + 0xc]
    mov ecx, dword ptr [esi + _Elevator + 10]
    mov dword ptr [esp], eax
    movsx eax, word ptr [esi + _Elevator + 16]
    mov ebx, dword ptr [esi + _Elevator + 6]
    mov eax, dword ptr [esi + eax*4 + _Elevator + 18]
    mov dword ptr [esp + 0x10], edx
    mov dword ptr [esp + 4], eax
    mov edx, eax
    mov eax, esp
    call LongSeek_
    mov ebp, eax
    test eax, eax
    jne object_at_0b3c
    movsx eax, word ptr [esp + 0x14]
    test eax, eax
    je object_at_0aeb
    xor byte ptr [esi + _Elevator + 16], 1
    {disp32} jmp object_at_08fc
object_at_0aeb:
    movsx eax, word ptr [esp + 0x1c]
    {noimm8s} mov edi, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [esi + _Elevator + 52]
    mov word ptr [esi + _Elevator + 50], di
    call StopSpriteSound_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _Elevator + 52]
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, word ptr [esp + 0x24]
    call ReadyChannel_
    {disp32} jmp object_at_0943
object_at_0b3c:
    {disp32} jle object_at_0bc7
    mov eax, dword ptr [esp]
    cmp eax, dword ptr [esp + 4]
    jne object_at_0b8b
    movsx eax, di
    imul esi, eax, 0x2b
    mov edx, dword ptr [esp + 0x20]
    xor dh, dh
    and dl, 4
    movsx edx, dx
    {noimm8s} add esi, OFFSET FLAT:_sprite
    test edx, edx
    je object_at_0b71
    {noimm8s} mov edx, 0x1e
    call SetQuake_
object_at_0b71:
    movsx eax, word ptr [esi + 0x21]
    mov ecx, dword ptr [esi + 8]
    mov ebx, dword ptr [esi + 4]
    push eax
    xor eax, eax
    mov edx, dword ptr [esi]
    mov ax, word ptr [_StaticSound + 52]
    call PlayFXAtXYZ_
object_at_0b8b:
    mov eax, dword ptr [esp + 0x20]
    xor ah, ah
    and al, 4
    cwde
    test eax, eax
    je object_at_0bb2
    movsx eax, word ptr [esp + 0x18]
    {noimm8s} mov edx, 1
    call CheckSectorSprites_
    test ax, ax
    {disp32} jne object_at_0943
    jmp object_at_0bc7
object_at_0bb2:
    movsx eax, word ptr [esp + 0x18]
    xor edx, edx
    call CheckSectorSprites_
    test ax, ax
    {disp32} jne object_at_0a62
object_at_0bc7:
    mov edx, dword ptr [esp + 0x10]
    mov eax, dword ptr [esp]
    mov dword ptr [edx + 0xc], eax
object_at_0bd1:
    movsx eax, di
    cmp eax, -1
    {disp32} je object_at_0943
    imul eax, eax, 0x2b
    mov ebx, dword ptr [eax + _sprite + 8]
    add ebx, ebp
    mov di, word ptr [eax + _sprite + 31]
    mov dword ptr [eax + _sprite + 8], ebx
    jmp object_at_0bd1
InitWallFace_:
    {noimm8s} mov word ptr [_WallFaceCount], 0x1000
    ret
BuildWallFace_:
    push ebx
    push ecx
    push edx
    push esi
    mov dx, word ptr [_WallFaceCount]
    test dx, dx
    jle object_at_0c20
    mov ebx, edx
    dec ebx
    mov word ptr [_WallFaceCount], bx
    movsx esi, bx
    jmp object_at_0c2d
object_at_0c20:
    {noimm8s} push OFFSET FLAT:__nullarea + 1929
    call bail2dos_
    add esp, 4
object_at_0c2d:
    imul eax, esi, 0x16
    xor ecx, ecx
    mov edx, dword ptr [esp + 0x18]
    mov word ptr [eax + _WallFace + 4], cx
    mov word ptr [eax + _WallFace + 2], dx
    mov edx, dword ptr [esp + 0x14]
    mov word ptr [eax + _WallFace], dx
    movsx eax, word ptr [esp + 0x1c]
    cmp eax, 8
    jle object_at_0c60
    {noimm8s} mov word ptr [esp + 0x1c], 8
object_at_0c60:
    lea ebx, [esp + 0x20]
    imul edx, esi, 0x16
object_at_0c67:
    mov ecx, dword ptr [esp + 0x1c]
    mov ax, word ptr [edx + _WallFace + 4]
    cmp ax, cx
    jge object_at_0c96
    movsx ecx, ax
    inc eax
    add ecx, ecx
    mov word ptr [edx + _WallFace + 4], ax
    lea eax, [edx + ecx]
    mov cx, word ptr [ebx]
    add ebx, 4
    mov word ptr [eax + _WallFace + 6], cx
    jmp object_at_0c67
object_at_0c96:
    mov eax, esi
    {noimm8s} or eax, 0x70000
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncWallFace_:
    push ecx
    push esi
    push edi
    mov edi, eax
    movsx esi, bx
    mov si, word ptr [esi*8 + _RunData]
    test si, si
    jl object_at_0cc1
    movsx eax, si
    {noimm8s} cmp eax, 0x1000
    jl object_at_0cd7
object_at_0cc1:
    {noimm8s} mov ecx, 0x2b2
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1951
    xor eax, eax
    call __assert_
object_at_0cd7:
    movsx eax, si
    imul eax, eax, 0x16
    {noimm8s} and edi, 0x7f0000
    mov bx, word ptr [eax + _WallFace]
    {noimm8s} cmp edi, 0x10000
    jne object_at_0d2d
    movsx esi, bx
    mov dx, word ptr [eax + _WallFace + 4]
    mov si, word ptr [esi*8 + _channel + 4]
    cmp si, dx
    jg object_at_0d2d
    test si, si
    jl object_at_0d2d
    movsx esi, si
    add esi, esi
    add esi, eax
    movsx eax, word ptr [eax + _WallFace + 2]
    shl eax, 5
    mov bx, word ptr [esi + _WallFace + 6]
    mov word ptr [eax + _wall + 14], bx
object_at_0d2d:
    pop edi
    pop esi
    pop ecx
    ret
InitPoint_:
    push edx
    xor edx, edx
    xor eax, eax
    mov word ptr [_PointCount], dx
    jmp object_at_0d48
object_at_0d3f:
    mov word ptr [edx*2 + _PointFree], ax
    inc eax
object_at_0d48:
    movsx edx, ax
    {noimm8s} cmp edx, 0x400
    jl object_at_0d3f
    pop edx
    ret
GrabPoint_:
    push edx
    mov ax, word ptr [_PointCount]
    movsx edx, ax
    inc eax
    mov dx, word ptr [edx*2 + _PointFree]
    mov word ptr [_PointCount], ax
    mov eax, edx
    pop edx
    ret
DropPoint_:
    push ebx
    push edx
    mov ebx, eax
    mov ax, word ptr [_PointCount]
    movsx edx, ax
    dec eax
    mov word ptr [edx*2 + _PointFree], bx
    mov word ptr [_PointCount], ax
    pop edx
    pop ebx
    ret
InitSlide_:
    push edx
    {noimm8s} mov edx, 0x80
    xor eax, eax
    mov dword ptr [_SlideCount], edx
    xor edx, edx
object_at_0da1:
    mov word ptr [eax + _SlideFree], dx
    inc edx
    add eax, 2
    {noimm8s} cmp edx, 0x80
    jl object_at_0da1
    pop edx
    ret
GrabSlide_:
    push edx
    mov edx, dword ptr [_SlideCount]
    dec edx
    mov ax, word ptr [edx*2 + _SlideFree]
    mov dword ptr [_SlideCount], edx
    pop edx
    ret
IdentifySector_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edi, eax
    xor esi, esi
    jmp object_at_0e11
object_at_0dd9:
    xor edx, edx
    jmp object_at_0dfa
object_at_0ddd:
    mov ax, word ptr [eax + _sector]
    {noimm8s} and eax, 0xffff
    add ebx, eax
    movsx eax, di
    cmp ebx, eax
    jne object_at_0df9
    mov eax, esi
    {disp32} jmp object_at_232f
object_at_0df9:
    inc edx
object_at_0dfa:
    movsx eax, si
    imul eax, eax, 0x25
    xor ecx, ecx
    movsx ebx, dx
    mov cx, word ptr [eax + _sector + 2]
    cmp ebx, ecx
    jl object_at_0ddd
    inc esi
object_at_0e11:
    cmp si, word ptr [_numsectors]
    jl object_at_0dd9
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp object_at_232f
BuildSlide_:
    push esi
    push edi
    push ebp
    sub esp, 0x14
    mov esi, eax
    mov dword ptr [esp + 4], edx
    mov ebp, ebx
    mov dword ptr [esp], ecx
    mov edx, dword ptr [_SlideCount]
    test edx, edx
    jg object_at_0e56
    {noimm8s} push OFFSET FLAT:__nullarea + 1975
    call bail2dos_
    {noimm8s} mov eax, 0xffffffff
    add esp, 4
    {disp32} jmp object_at_10c3
object_at_0e56:
    lea ebx, [edx - 1]
    mov dword ptr [_SlideCount], ebx
    mov ax, word ptr [_SlideCount]
    mov dword ptr [esp + 8], eax
    movsx edx, word ptr [esp + 8]
    movsx eax, word ptr [esp + 4]
    shl edx, 4
    {noimm8s} mov ecx, 0xffffffff
    call IdentifySector_
    mov word ptr [edx + _SlideData2 + 4], cx
    mov ebx, eax
    mov word ptr [edx + _SlideData2], si
    mov dword ptr [esp + 0x10], eax
    mov word ptr [edx + _SlideData2 + 2], cx
    call GrabPoint_
    mov ecx, eax
    cwde
    mov si, word ptr [edx + _SlideData2 + 2]
    shl eax, 4
    mov word ptr [edx + _SlideData2 + 2], cx
    mov word ptr [eax + _PointList + 14], si
    movsx edx, bx
    mov word ptr [eax + _PointList], bx
    mov eax, edx
    shl eax, 3
    add eax, edx
    mov bx, word ptr [edx + eax*4 + _sector]
    mov ax, word ptr [edx + eax*4 + _sector + 2]
    mov dword ptr [esp + 0xc], eax
object_at_0ee0:
    mov edi, dword ptr [esp + 0xc]
    dec edi
    mov dword ptr [esp + 0xc], edi
    cmp di, -1
    {disp32} je object_at_0f76
    movsx eax, word ptr [esp + 8]
    shl eax, 4
    mov ax, word ptr [eax + _SlideData2 + 2]
    jmp object_at_0f25
object_at_0f04:
    movsx edx, bx
    cwde
    shl edx, 5
    shl eax, 4
    mov dx, word ptr [edx + _wall + 10]
    cmp dx, word ptr [eax + _PointList]
    je object_at_0f70
    mov ax, word ptr [eax + _PointList + 14]
object_at_0f25:
    test ax, ax
    jge object_at_0f04
    movsx edx, bx
    shl edx, 5
    cmp word ptr [edx + _wall + 10], 0
    jl object_at_0f70
    call GrabPoint_
    movsx ecx, word ptr [esp + 8]
    mov esi, eax
    cwde
    shl ecx, 4
    shl eax, 4
    mov di, word ptr [ecx + _SlideData2 + 2]
    mov dx, word ptr [edx + _wall + 10]
    mov word ptr [eax + _PointList + 14], di
    mov word ptr [eax + _PointList], dx
    mov word ptr [ecx + _SlideData2 + 2], si
object_at_0f70:
    inc ebx
    {disp32} jmp object_at_0ee0
object_at_0f76:
    movsx edi, word ptr [esp + 8]
    mov eax, edi
    shl eax, 6
    mov edx, dword ptr [esp + 4]
    mov dword ptr [eax + _SlideData], edx
    mov edx, dword ptr [esp + 0x24]
    mov ecx, dword ptr [esp + 4]
    mov dword ptr [eax + _SlideData + 8], edx
    mov edx, dword ptr [esp + 0x28]
    shl ecx, 5
    mov dword ptr [eax + _SlideData + 12], edx
    mov edx, dword ptr [ecx + _wall]
    mov dword ptr [eax + _SlideData + 16], edx
    mov edx, dword ptr [ecx + _wall + 4]
    mov dword ptr [eax + _SlideData + 20], edx
    mov edx, dword ptr [esp + 0x24]
    shl edx, 5
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 28], edx
    mov edx, ebp
    shl edx, 5
    mov dword ptr [eax + _SlideData + 24], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 36], edx
    mov edx, dword ptr [esp + 0x28]
    shl edx, 5
    mov dword ptr [eax + _SlideData + 32], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 44], edx
    mov edx, dword ptr [esp]
    shl edx, 5
    mov dword ptr [eax + _SlideData + 40], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 52], edx
    mov edx, dword ptr [esp + 0x2c]
    mov dword ptr [eax + _SlideData + 4], ebp
    shl edx, 5
    mov dword ptr [eax + _SlideData + 48], ebx
    mov ebx, dword ptr [edx + _wall]
    mov edx, dword ptr [edx + _wall + 4]
    mov dword ptr [eax + _SlideData + 56], ebx
    movsx esi, word ptr [esp + 0x10]
    mov dword ptr [eax + _SlideData + 60], edx
    {noimm8s} mov edx, 0x383
    mov eax, esi
    call insertsprite_
    movsx edx, ax
    imul edx, edx, 0x2b
    mov ebx, edi
    shl ebx, 4
    mov word ptr [ebx + _SlideData2 + 6], ax
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    mov eax, dword ptr [ecx + _wall]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ecx + _wall + 4]
    mov dword ptr [edx + _sprite + 4], eax
    mov eax, esi
    shl eax, 3
    add eax, esi
    mov eax, dword ptr [esi + eax*4 + _sector + 16]
    mov dword ptr [edx + _sprite + 8], eax
    mov eax, edi
    xor edx, edx
    {noimm8s} or eax, 0x80000
    mov word ptr [ebx + _SlideData2 + 8], dx
object_at_10c3:
    add esp, 0x14
    pop ebp
    pop edi
    pop esi
    {noimm8s} ret 0xc
FuncSlide_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x30
    push eax
    mov esi, ebx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    xor ebp, ebp
    mov dword ptr [esp + 0x30], eax
    test ax, ax
    jl object_at_10f4
    cwde
    {noimm8s} cmp eax, 0x80
    jl object_at_110a
object_at_10f4:
    {noimm8s} mov ecx, 0x3ab
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 1993
    xor eax, eax
    call __assert_
object_at_110a:
    movsx edx, word ptr [esp + 0x30]
    mov edi, edx
    shl edi, 4
    mov ax, word ptr [edi + _SlideData2]
    mov dword ptr [esp + 0x2c], eax
    movsx ecx, ax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    mov cx, word ptr [ecx*8 + _channel + 4]
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_1564
    jbe object_at_114f
    {noimm8s} cmp eax, 0x20000
    {disp32} je object_at_11f4
    {disp32} jmp object_at_1564
object_at_114f:
    mov cx, word ptr [edi + _SlideData2 + 4]
    test cx, cx
    jl object_at_116c
    movsx eax, cx
    call SubRunRec_
    {noimm8s} mov word ptr [edi + _SlideData2 + 4], 0xffff
object_at_116c:
    movsx eax, word ptr [esp + 0x2c]
    shl eax, 3
    mov dx, word ptr [eax + _channel + 4]
    test dx, dx
    je object_at_118c
    movsx eax, dx
    cmp eax, 1
    {disp32} jne object_at_1564
object_at_118c:
    movsx edi, word ptr [esp + 0x2c]
    movsx eax, si
    movsx esi, word ptr [esp + 0x30]
    mov edx, dword ptr [eax*8 + _RunData]
    movsx eax, word ptr [_NewRun]
    shl esi, 4
    shl edi, 3
    call AddRunRec_
    mov bx, word ptr [esi + _SlideData2 + 8]
    mov word ptr [esi + _SlideData2 + 4], ax
    cmp bx, word ptr [edi + _channel + 4]
    {disp32} je object_at_1564
    xor eax, eax
    movsx edx, word ptr [esi + _SlideData2 + 6]
    mov ax, word ptr [_StaticSound + 46]
    call D3PlayFX_
    mov ax, word ptr [edi + _channel + 4]
    mov word ptr [esi + _SlideData2 + 8], ax
    {disp32} jmp object_at_1564
object_at_11f4:
    movsx eax, cx
    lea ebx, [ebp + 1]
    mov esi, edx
    mov dword ptr [esp + 0xc], ebx
    shl esi, 6
    cmp eax, 1
    {disp32} jne object_at_13a3
    mov edx, dword ptr [esi + _SlideData + 4]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 48]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 0x10], eax
    mov dword ptr [esp + 0x24], eax
    mov edx, dword ptr [esi + _SlideData + 52]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov dword ptr [esp + 0x18], eax
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esi + _SlideData + 4]
    xor ecx, ecx
    call dragpoint_
    push 1
    mov ebx, dword ptr [esp + 0x1c]
    mov edx, dword ptr [esp + 0x14]
    movsx eax, word ptr [edi + _SlideData2 + 6]
    push 0
    shl ebx, 0xe
    push 0
    shl edx, 0xe
    call movesprite_
    cmp dword ptr [esp + 0x10], 0
    jne object_at_12ac
    cmp dword ptr [esp + 0x18], 0
    jne object_at_12ac
    mov ebp, dword ptr [esp + 0xc]
object_at_12ac:
    movsx esi, word ptr [esp + 0x30]
    shl esi, 6
    mov eax, dword ptr [esi + _SlideData]
    shl eax, 5
    mov ecx, dword ptr [esp + 0x20]
    mov edx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    add eax, ecx
    mov ebx, dword ptr [esp + 0x24]
    mov dword ptr [esp + 4], eax
    add edx, ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _SlideData]
    mov dword ptr [esp + 8], edx
    call dragpoint_
    mov edx, dword ptr [esi + _SlideData + 12]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 56]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 0x14], eax
    mov dword ptr [esp + 0x24], eax
    mov edx, dword ptr [esi + _SlideData + 60]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov edi, eax
    mov dword ptr [esp + 0x20], eax
    mov eax, dword ptr [esi + _SlideData + 12]
    mov esi, dword ptr [esp + 0x14]
    call dragpoint_
    test esi, esi
    jne object_at_1363
    test edi, edi
    jne object_at_1363
    inc ebp
object_at_1363:
    movsx edx, word ptr [esp + 0x30]
    shl edx, 6
    mov eax, dword ptr [edx + _SlideData + 8]
    shl eax, 5
    mov edi, dword ptr [esp + 0x24]
    mov ebx, dword ptr [eax + _wall]
    add ebx, edi
    mov eax, dword ptr [eax + _wall + 4]
    mov dword ptr [esp + 8], ebx
    mov ebx, dword ptr [esp + 0x20]
    add eax, ebx
    mov dword ptr [esp + 4], eax
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [edx + _SlideData + 8]
    {disp32} jmp object_at_150c
object_at_13a3:
    test cx, cx
    {disp32} jne object_at_1515
    mov edx, dword ptr [esi + _SlideData]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 16]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov edi, eax
    mov dword ptr [esp + 0x28], eax
    mov edx, dword ptr [esi + _SlideData + 20]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov ecx, eax
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esi + _SlideData]
    call dragpoint_
    test edi, edi
    jne object_at_1420
    test ecx, ecx
    jne object_at_1420
    mov ebp, dword ptr [esp + 0xc]
object_at_1420:
    movsx esi, word ptr [esp + 0x30]
    shl esi, 6
    mov eax, dword ptr [esi + _SlideData + 4]
    shl eax, 5
    mov ecx, dword ptr [esp + 0x1c]
    mov edx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    add eax, ecx
    mov ebx, dword ptr [esp + 0x28]
    mov dword ptr [esp + 4], eax
    add edx, ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [esi + _SlideData + 4]
    mov dword ptr [esp + 8], edx
    call dragpoint_
    mov edx, dword ptr [esi + _SlideData + 8]
    shl edx, 5
    mov eax, dword ptr [edx + _wall]
    {noimm8s} mov ecx, 0x14
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [edx + _wall + 4]
    mov ebx, ecx
    mov dword ptr [esp + 4], eax
    mov edx, dword ptr [esi + _SlideData + 24]
    lea eax, [esp + 8]
    call LongSeek_
    {noimm8s} mov ecx, 0x14
    mov edi, eax
    mov dword ptr [esp + 0x28], eax
    mov edx, dword ptr [esi + _SlideData + 28]
    lea eax, [esp + 4]
    mov ebx, ecx
    call LongSeek_
    mov ebx, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov ecx, eax
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esi + _SlideData + 8]
    call dragpoint_
    test edi, edi
    jne object_at_14d1
    test ecx, ecx
    jne object_at_14d1
    inc ebp
object_at_14d1:
    movsx edx, word ptr [esp + 0x30]
    shl edx, 6
    mov eax, dword ptr [edx + _SlideData + 12]
    shl eax, 5
    mov edi, dword ptr [esp + 0x1c]
    mov ebx, dword ptr [eax + _wall]
    mov eax, dword ptr [eax + _wall + 4]
    mov esi, dword ptr [esp + 0x28]
    add eax, edi
    add ebx, esi
    mov dword ptr [esp + 4], eax
    mov dword ptr [esp + 8], ebx
    mov ebx, dword ptr [esp + 4]
    mov eax, dword ptr [edx + _SlideData + 12]
object_at_150c:
    mov edx, dword ptr [esp + 8]
    call dragpoint_
object_at_1515:
    cmp ebp, 2
    jl object_at_1564
    movsx esi, word ptr [esp + 0x30]
    shl esi, 4
    movsx eax, word ptr [esi + _SlideData2 + 4]
    {noimm8s} mov ebx, 0xffffffff
    call SubRunRec_
    movsx eax, word ptr [_nStopSound]
    movsx edx, word ptr [esi + _SlideData2 + 6]
    mov word ptr [esi + _SlideData2 + 4], bx
    mov ax, word ptr [eax*2 + _StaticSound]
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    movsx eax, word ptr [esp + 0x2c]
    call ReadyChannel_
object_at_1564:
    add esp, 0x34
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildTrap_:
    push esi
    push edi
    sub esp, 0x10
    mov esi, eax
    mov dword ptr [esp + 4], edx
    mov dword ptr [esp], ebx
    mov dword ptr [esp + 8], ecx
    movsx eax, word ptr [_nTraps]
    cmp eax, 0x28
    jl object_at_1597
    {noimm8s} push OFFSET FLAT:__nullarea + 2020
    call bail2dos_
    add esp, 4
object_at_1597:
    mov bx, word ptr [_nTraps]
    mov eax, ebx
    inc eax
    movsx ecx, si
    mov word ptr [_nTraps], ax
    mov eax, ecx
    imul ecx, ecx, 0x2b
    xor edx, edx
    call changespritestat_
    {noimm8s} mov edx, 0xffff8000
    xor edi, edi
    mov word ptr [ecx + _sprite + 12], dx
    mov word ptr [ecx + _sprite + 25], di
    mov word ptr [ecx + _sprite + 27], di
    mov dword ptr [esp + 0xc], ebx
    mov word ptr [ecx + _sprite + 29], di
    {noimm8s} mov edi, 0xffffffff
    movsx ebx, bx
    mov word ptr [ecx + _sprite + 41], di
    call HeadRun_
    mov edi, ebx
    inc eax
    {noimm8s} or edi, 0x1f0000
    mov word ptr [ecx + _sprite + 37], ax
    movsx eax, word ptr [_NewRun]
    mov edx, edi
    call AddRunRec_
    mov word ptr [ecx + _sprite + 39], ax
    mov ax, word ptr [ecx + _sprite + 37]
    dec eax
    mov edx, edi
    cwde
    call AddRunRec_
    mov word ptr [ecx + _sprite + 31], ax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov eax, ebx
    shl eax, 4
    mov edx, dword ptr [esp + 4]
    mov word ptr [eax + _sTrap + 2], si
    test dx, dx
    sete al
    {noimm8s} and eax, 0xff
    add eax, 0xe
    movsx edx, word ptr [esp + 0xc]
    mov ebx, eax
    mov eax, edx
    shl eax, 4
    mov word ptr [eax + _sTrap + 4], bx
    {noimm8s} mov word ptr [eax + _sTrap], 0xffff
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov ebx, 0x40
    add eax, eax
    sub ebx, eax
    lea eax, [edx + edx]
    movsx edx, bx
    mov word ptr [eax + _nTrapInterval], bx
    cmp edx, 5
    jge object_at_1699
    {noimm8s} mov word ptr [eax + _nTrapInterval], 5
object_at_1699:
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    xor edi, edi
    mov word ptr [eax + _sTrap + 12], di
    movsx edx, word ptr [esp]
    mov word ptr [eax + _sTrap + 10], di
    cmp edx, -1
    {disp32} je object_at_1756
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [eax + _sTrap + 6], dx
    mov word ptr [eax + _sTrap + 8], dx
    movsx eax, si
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov esi, OFFSET FLAT:_sector
    add eax, edx
    add esi, eax
    xor ecx, ecx
    mov bx, word ptr [esi]
    jmp object_at_174c
object_at_16f8:
    movsx edx, bx
    shl edx, 5
    mov edi, dword ptr [esp]
    cmp di, word ptr [edx + _wall + 28]
    jne object_at_174a
    movsx eax, word ptr [esp + 0xc]
    shl eax, 4
    movsx edi, word ptr [eax + _sTrap + 6]
    cmp edi, -1
    je object_at_1735
    mov dx, word ptr [edx + _wall + 14]
    mov word ptr [eax + _sTrap + 8], bx
    mov word ptr [eax + _sTrap + 12], dx
    jmp object_at_1756
object_at_1735:
    mov dx, word ptr [edx + _wall + 14]
    mov word ptr [eax + _sTrap + 6], bx
    mov word ptr [eax + _sTrap + 10], dx
object_at_174a:
    inc ecx
    inc ebx
object_at_174c:
    xor eax, eax
    mov ax, word ptr [esi + 2]
    cmp ecx, eax
    jl object_at_16f8
object_at_1756:
    movsx eax, word ptr [esp + 0xc]
    {noimm8s} or eax, 0x1f0000
    add esp, 0x10
    pop edi
    pop esi
    ret
FuncTrap_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov edi, eax
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx edx, ax
    mov esi, edx
    shl esi, 4
    {noimm8s} add esi, OFFSET FLAT:_sTrap
    mov ax, word ptr [esi + 2]
    mov dword ptr [esp], eax
    mov eax, edi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x30000
    jb object_at_17c7
    {disp32} jbe object_at_1937
    {noimm8s} cmp eax, 0x90000
    jb object_at_17c0
    {disp32} jbe object_at_1937
    {noimm8s} cmp eax, 0xa0000
object_at_17b5:
    {disp32} je object_at_1937
    {disp32} jmp object_at_1923
object_at_17c0:
    {noimm8s} cmp eax, 0x80000
    jmp object_at_17b5
object_at_17c7:
    {noimm8s} cmp eax, 0x10000
    {disp32} jb object_at_1923
    {disp32} jbe object_at_1901
    {noimm8s} cmp eax, 0x20000
    {disp32} jne object_at_1923
    mov bx, word ptr [esi]
    test bx, bx
    {disp32} jl object_at_1937
    mov ecx, ebx
    dec ecx
    movsx edi, cx
    mov word ptr [esi], cx
    cmp edi, 0xa
    {disp32} jg object_at_1937
    mov ax, word ptr [esi + 4]
    test cx, cx
    jne object_at_1856
    mov dx, word ptr [edx*2 + _nTrapInterval]
    cwde
    mov word ptr [esi], dx
    cmp eax, 0xe
    {disp32} jne object_at_1937
    movsx eax, word ptr [esi + 6]
    cmp eax, -1
    jle object_at_1836
    shl eax, 5
    mov dx, word ptr [esi + 0xa]
    mov word ptr [eax + _wall + 14], dx
object_at_1836:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    {disp32} jle object_at_1937
    shl eax, 5
    mov dx, word ptr [esi + 0xc]
    mov word ptr [eax + _wall + 14], dx
    {disp32} jmp object_at_1937
object_at_1856:
    cmp edi, 5
    {disp32} jne object_at_1937
    movsx edi, word ptr [esp]
    imul edx, edi, 0x2b
    push 1
    push 0
    movsx edx, word ptr [edx + _sprite + 23]
    movsx ebp, ax
    push edx
    xor ecx, ecx
    xor ebx, ebx
    push 0
    mov eax, edi
    mov edx, ebp
    call BuildBullet_
    cmp ebp, 0xf
    jne object_at_18b8
    cwde
    imul eax, eax, 0x2b
    mov dx, word ptr [eax + _sprite + 23]
    {noimm8s} sub edx, 0x200
    and dh, 7
    mov word ptr [eax + _sprite + 23], dx
    xor eax, eax
    mov edx, edi
    mov ax, word ptr [_StaticSound + 64]
object_at_18ae:
    call D3PlayFX_
    {disp32} jmp object_at_1937
object_at_18b8:
    cwde
    imul eax, eax, 0x2b
    mov byte ptr [eax + _sprite + 16], 0x32
    movsx eax, word ptr [esi + 6]
    cmp eax, -1
    jle object_at_18db
    mov dx, word ptr [esi + 0xa]
    shl eax, 5
    inc edx
    mov word ptr [eax + _wall + 14], dx
object_at_18db:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    jle object_at_18f3
    mov dx, word ptr [esi + 0xc]
    shl eax, 5
    inc edx
    mov word ptr [eax + _wall + 14], dx
object_at_18f3:
    xor eax, eax
    movsx edx, word ptr [esp]
    mov ax, word ptr [_StaticSound + 72]
    jmp object_at_18ae
object_at_1901:
    {noimm8s} and edi, 0x3fff
    movsx eax, di
    cmp word ptr [eax*8 + _channel + 4], 0
    jle object_at_191c
    {noimm8s} mov word ptr [esi], 0xc
    jmp object_at_1937
object_at_191c:
    {noimm8s} mov word ptr [esi], 0xffff
    jmp object_at_1937
object_at_1923:
    {noimm8s} and edi, 0x7f0000
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 2037
    call DebugOut_
    add esp, 8
object_at_1937:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildArrow_:
    push ebx
    push ecx
    {noimm8s} mov ebx, 0xffffffff
    movsx ecx, dx
    cwde
    xor edx, edx
    call BuildTrap_
    pop ecx
    pop ebx
    ret
BuildFireBall_:
    push ecx
    movsx ecx, bx
    cwde
    movsx ebx, dx
    {noimm8s} mov edx, 1
    call BuildTrap_
    pop ecx
    ret
BuildSpark_:
    push ebx
    push ecx
    push esi
    push edi
    sub esp, 4
    mov edi, eax
    mov esi, edx
    cwde
    imul eax, eax, 0x2b
    xor edx, edx
    movsx eax, word ptr [eax + _sprite + 33]
    call insertsprite_
    mov dword ptr [esp], eax
    test ax, ax
    jge object_at_1997
    {noimm8s} mov esi, 0xffffffff
    {disp32} jmp object_at_1b87
object_at_1997:
    cwde
    {noimm8s} cmp eax, 0x1000
    jl object_at_19b5
    {noimm8s} mov ecx, 0x81f
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 2062
    xor eax, eax
    call __assert_
object_at_19b5:
    movsx ebx, di
    imul ebx, ebx, 0x2b
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    mov eax, dword ptr [ebx + _sprite]
    mov dword ptr [edx + _sprite], eax
    mov eax, dword ptr [ebx + _sprite + 4]
    xor ecx, ecx
    mov dword ptr [edx + _sprite + 4], eax
    mov word ptr [edx + _sprite + 12], cx
    mov ah, 0x81
    mov cl, 1
    mov byte ptr [edx + _sprite + 14], ah
    mov byte ptr [edx + _sprite + 15], cl
    mov ch, 0x32
    xor ah, ah
    mov byte ptr [edx + _sprite + 17], ch
    mov byte ptr [edx + _sprite + 19], ah
    mov byte ptr [edx + _sprite + 20], ah
    movsx eax, si
    mov byte ptr [edx + _sprite + 18], ch
    cmp eax, 2
    {disp32} jge object_at_1ac5
    mov bx, word ptr [ebx + _sprite + 23]
    {noimm8s} mov eax, 9
    add bh, cl
    call RandomSize_
    sub ebx, eax
    mov eax, ebx
    and bh, 7
    test si, si
    jne object_at_1a67
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 6
    mov word ptr [edx + _sprite + 25], ax
    movsx eax, bx
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 6
    jmp object_at_1a92
object_at_1a67:
    cwde
    {noimm8s} add eax, 0x200
    {noimm8s} and eax, 0x7ff
    movsx eax, word ptr [eax*2 + _sintable]
    sar eax, 5
    movsx ebx, bx
    mov word ptr [edx + _sprite + 25], ax
    movsx eax, word ptr [ebx*2 + _sintable]
    sar eax, 5
object_at_1a92:
    mov word ptr [edx + _sprite + 27], ax
    movsx edx, word ptr [esp]
    imul edx, edx, 0x2b
    {noimm8s} mov eax, 4
    call RandomSize_
    shl eax, 7
    neg eax
    {noimm8s} add esi, 0x3d9
    mov word ptr [edx + _sprite + 29], ax
    mov word ptr [edx + _sprite + 21], si
    jmp object_at_1b09
object_at_1ac5:
    mov cx, word ptr [_nSmokeSparks]
    {noimm8s} mov esi, 0xe15
    inc ecx
    mov word ptr [edx + _sprite + 21], si
    mov word ptr [_nSmokeSparks], cx
    cmp eax, 3
    jne object_at_1af5
    mov ch, 0x78
    mov byte ptr [edx + _sprite + 18], ch
    mov byte ptr [edx + _sprite + 17], ch
    jmp object_at_1b09
object_at_1af5:
    mov al, byte ptr [ebx + _sprite + 17]
    add al, 0xf
    mov byte ptr [edx + _sprite + 18], al
    mov byte ptr [edx + _sprite + 17], al
object_at_1b09:
    movsx edx, di
    imul edx, edx, 0x2b
    movsx esi, word ptr [esp]
    imul ebx, esi, 0x2b
    mov eax, dword ptr [edx + _sprite + 8]
    mov dword ptr [ebx + _sprite + 8], eax
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    mov al, 1
    xor edi, edi
    mov byte ptr [ebx + _sprite + 16], al
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sprite + 39], di
    call GrabTimeSlot_
    {noimm8s} mov word ptr [ebx + _sprite + 41], 0xffff
    mov ecx, esi
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or ecx, 0x260000
    dec eax
    mov edx, ecx
    cwde
    call AddRunRec_
    mov edx, ecx
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ebx + _sprite + 39], ax
object_at_1b87:
    mov eax, esi
object_at_1b89:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
FuncSpark_:
    push ecx
    push esi
    push edi
    mov esi, eax
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl object_at_1bb0
    movsx eax, di
    {noimm8s} cmp eax, 0x1000
    jl object_at_1bc6
object_at_1bb0:
    {noimm8s} mov ecx, 0x869
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 1860
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 2077
    xor eax, eax
    call __assert_
object_at_1bc6:
    {noimm8s} and esi, 0x7f0000
    {noimm8s} cmp esi, 0x20000
    {disp32} jb object_at_1d14
    {disp32} ja object_at_1d14
    movsx esi, di
    imul eax, esi, 0x2b
    add byte ptr [eax + _sprite + 14], 3
    sub byte ptr [eax + _sprite + 17], 2
    xor edx, edx
    mov dl, byte ptr [eax + _sprite + 17]
    cmp edx, 4
    {disp32} jl object_at_1caf
    movsx edx, byte ptr [eax + _sprite + 14]
    cmp edx, 0x64
    {disp32} jg object_at_1caf
    mov bl, byte ptr [eax + _sprite + 18]
    sub bl, 2
    movsx edx, word ptr [eax + _sprite + 21]
    mov byte ptr [eax + _sprite + 18], bl
    {noimm8s} cmp edx, 0x3da
    jne object_at_1c4c
    mov al, byte ptr [eax + _sprite + 17]
    and al, 2
    {noimm8s} and eax, 0xff
    je object_at_1c4c
    {noimm8s} mov edx, 2
    mov eax, esi
    call BuildSpark_
object_at_1c4c:
    movsx eax, di
    imul esi, eax, 0x2b
    movsx edx, word ptr [esi + _sprite + 21]
    {noimm8s} cmp edx, 0xbb8
    {disp32} jge object_at_1d14
    push 1
    mov dx, word ptr [esi + _sprite + 29]
    movsx ebx, word ptr [esi + _sprite + 27]
    {noimm8s} push 0xfffff600
    {noimm8s} add edx, 0x80
    shl ebx, 0xc
    mov word ptr [esi + _sprite + 29], dx
    movsx ecx, dx
    movsx edx, word ptr [esi + _sprite + 25]
    {noimm8s} push 0xa00
    shl edx, 0xc
    call movesprite_
    test eax, eax
    je object_at_1d14
    cmp word ptr [esi + _sprite + 29], 0
    jle object_at_1d14
object_at_1caf:
    movsx eax, di
    imul eax, eax, 0x2b
    xor ecx, ecx
    mov word ptr [eax + _sprite + 29], cx
    mov word ptr [eax + _sprite + 27], cx
    mov word ptr [eax + _sprite + 25], cx
    movsx eax, word ptr [eax + _sprite + 21]
    {noimm8s} cmp eax, 0xbb8
    jle object_at_1ce1
    dec word ptr [_nSmokeSparks]
object_at_1ce1:
    movsx edx, di
    imul esi, edx, 0x2b
    movsx eax, word ptr [esi + _sprite + 31]
    call DoSubRunRec_
    mov ax, word ptr [esi + _sprite + 37]
    dec eax
    cwde
    call FreeRun_
    movsx eax, word ptr [esi + _sprite + 39]
    call SubRunRec_
    mov eax, edx
    call mydeletesprite_
object_at_1d14:
    pop edi
    pop esi
    pop ecx
    ret
DimLights_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp word ptr [_SlideCount + 4], 0
    sete al
    xor ah, ah
    mov word ptr [_SlideCount + 4], ax
    test ax, ax
    {disp32} je object_at_232f
    xor edi, edi
    xor ecx, ecx
    jmp object_at_1d9b
object_at_1d3f:
    movsx eax, byte ptr [ecx + _sector + 20]
    cmp eax, 0x64
    jge object_at_1d51
    inc byte ptr [ecx + _sector + 20]
object_at_1d51:
    movsx eax, byte ptr [ecx + _sector + 21]
    cmp eax, 0x64
    jge object_at_1d63
    inc byte ptr [ecx + _sector + 21]
object_at_1d63:
    mov dx, word ptr [ecx + _sector]
    xor eax, eax
    movsx esi, dx
    mov ax, word ptr [ecx + _sector + 2]
    add esi, eax
    jmp object_at_1d90
object_at_1d7a:
    shl eax, 5
    movsx ebx, byte ptr [eax + _wall + 18]
    cmp ebx, 0x64
    jge object_at_1d8f
    inc byte ptr [eax + _wall + 18]
object_at_1d8f:
    inc edx
object_at_1d90:
    movsx eax, dx
    cmp eax, esi
    jl object_at_1d7a
    add ecx, 0x25
    inc edi
object_at_1d9b:
    movsx eax, word ptr [_numsectors]
    cmp edi, eax
    jl object_at_1d3f
    {disp32} jmp object_at_232f
DoFinale_:
    push ebx
    push ecx
    push edx
    push esi
    push ebp
    cmp dword ptr [_lFinaleStart], 0
    {disp32} je object_at_1f31
    mov ebx, dword ptr [_SlideCount + 6]
    inc ebx
    mov dword ptr [_SlideCount + 6], ebx
    cmp ebx, 0x5a
    {disp32} jge object_at_1e55
    test byte ptr [_SlideCount + 6], 2
    jne object_at_1e03
    {noimm8s} mov eax, 0xb
    call RandomSize_
    mov ebx, eax
    movsx eax, word ptr [_nFinaleSpr]
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 23], bx
    {noimm8s} mov edx, 1
    call BuildSpark_
object_at_1e03:
    {noimm8s} mov eax, 2
    call RandomSize_
    test eax, eax
    {disp32} jne object_at_1f31
    mov ax, word ptr [_StaticSound + 156]
    movsx edx, word ptr [_nFinaleSpr]
    or ah, 0x20
    {noimm8s} and eax, 0xffff
    {noimm8s} mov ebp, 0x500
    call PlayFX2_
    movsx ebx, word ptr [_nTotalPlayers]
    xor edx, edx
    xor eax, eax
    jmp object_at_1e4b
object_at_1e41:
    add eax, 4
    inc edx
    mov dword ptr [eax + _statusmask + 3196], ebp
object_at_1e4b:
    cmp edx, ebx
    {disp32} jge object_at_1f31
    jmp object_at_1e41
object_at_1e55:
    call DimLights_
    movsx eax, word ptr [_nDronePitch]
    {noimm8s} cmp eax, 0xfffff6a0
    jle object_at_1e92
    mov cx, word ptr [_nDronePitch]
    {noimm8s} sub ecx, 0x80
    {noimm8s} mov esi, 1
    mov word ptr [_nDronePitch], cx
    call BendAmbientSound_
    mov word ptr [_nFinaleStage], si
    {disp32} jmp object_at_1f31
object_at_1e92:
    mov ax, word ptr [_nFinaleStage]
    {noimm8s} cmp ax, 2
    jb object_at_1eaf
    jbe object_at_1eeb
    {noimm8s} cmp ax, 3
    {disp32} je object_at_1f1f
    {disp32} jmp object_at_1f31
object_at_1eaf:
    {noimm8s} cmp ax, 1
    {disp32} jne object_at_1f31
    call StopLocalSound_
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 152]
    call PlayLocalSound_
    mov eax, dword ptr [_totalclock]
    mov bx, word ptr [_nFinaleStage]
    add eax, 0x78
    inc ebx
    mov dword ptr [_nDrips + 2], eax
    mov word ptr [_nFinaleStage], bx
    jmp object_at_1f31
object_at_1eeb:
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [_nDrips + 2]
    jl object_at_1f31
    xor eax, eax
    xor edx, edx
    mov ax, word ptr [_StaticSound + 154]
    call PlayLocalSound_
    inc word ptr [_nFinaleStage]
    mov eax, dword ptr [_totalclock]
    {noimm8s} add eax, 0x168
    mov dword ptr [_nDrips + 2], eax
    jmp object_at_1f31
object_at_1f1f:
    mov eax, dword ptr [_totalclock]
    cmp eax, dword ptr [_nDrips + 2]
    jl object_at_1f31
    call FinishLevel_
object_at_1f31:
    pop ebp
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BuildEnergyBlock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov edi, OFFSET FLAT:_sector
    add eax, edx
    add edi, eax
    xor esi, esi
    movzx ebp, word ptr [edi]
    xor ebx, ebx
    mov eax, ebp
    xor edx, edx
    shl eax, 5
    jmp object_at_1f93
object_at_1f67:
    add ebx, dword ptr [eax + _wall]
    mov ecx, dword ptr [eax + _wall + 4]
    add eax, 0x20
    add esi, ecx
    {noimm8s} mov word ptr [eax + _sintable + 4078], 0xe25
    xor cl, cl
    inc edx
    mov byte ptr [eax + _sintable + 4083], cl
    mov ch, 0x32
    inc ebp
    mov byte ptr [eax + _sintable + 4082], ch
object_at_1f93:
    xor ecx, ecx
    mov cx, word ptr [edi + 2]
    cmp edx, ecx
    jl object_at_1f67
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ecx
    mov ebx, eax
    mov edx, esi
    mov eax, esi
    sar edx, 0x1f
    idiv ecx
    mov esi, eax
    xor eax, eax
    mov ax, word ptr [edi]
    shl eax, 5
    {noimm8s} mov edx, 0x196
    mov ax, word ptr [eax + _wall + 10]
    movsx edi, word ptr [esp]
    mov dword ptr [esp + 8], eax
    mov eax, edi
    call insertsprite_
    movsx edx, ax
    imul edx, edx, 0x2b
    mov ecx, eax
    mov dword ptr [esp + 4], eax
    mov eax, edi
    shl eax, 3
    add eax, edi
    shl eax, 2
    mov dword ptr [edx + _sprite], ebx
    lea ebx, [edi + eax]
    mov dword ptr [edx + _sprite + 4], esi
    {noimm8s} mov eax, 3
    mov word ptr [ebx + _sector + 35], cx
    movsx ecx, word ptr [esp + 8]
    call GrabTimeSlot_
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov eax, dword ptr [ecx + eax*4 + _sector + 16]
    mov dword ptr [edx + _sprite + 8], eax
    sub eax, dword ptr [ebx + _sector + 16]
    sar eax, 8
    {noimm8s} cmp eax, 0xff
    jle object_at_203a
    {noimm8s} mov eax, 0xff
object_at_203a:
    movsx ecx, word ptr [esp + 4]
    imul ebx, ecx, 0x2b
    {noimm8s} mov esi, 0xffff8000
    mov byte ptr [ebx + _sprite + 17], al
    xor edi, edi
    mov word ptr [ebx + _sprite + 12], si
    mov word ptr [ebx + _sprite + 25], di
    mov word ptr [ebx + _sprite + 27], di
    mov word ptr [ebx + _sprite + 29], di
    {noimm8s} mov word ptr [ebx + _sprite + 41], 0xffff
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or ecx, 0x250000
    dec eax
    mov edx, ecx
    cwde
    mov word ptr [ebx + _sprite + 39], di
    call AddRunRec_
    mov word ptr [ebx + _sprite + 31], ax
    inc word ptr [_nEnergyBlocks]
    mov eax, ecx
    add esp, 0xc
    {disp32} jmp object_at_232e
KillCreatures_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} mov esi, 0x63
    {noimm8s} mov edi, 0xc6
    {noimm8s} mov ebp, 0xffffffff
object_at_20cb:
    cmp esi, 0x64
    je object_at_20f5
    movsx ecx, word ptr [edi + _headspritestat]
object_at_20d7:
    cmp ecx, -1
    je object_at_20f5
    {noimm8s} mov ebx, 0x640
    movsx eax, cx
    mov edx, ebp
    call DamageEnemy_
    movsx ecx, word ptr [ecx*2 + _nextspritestat]
    jmp object_at_20d7
object_at_20f5:
    inc esi
    add edi, 2
    cmp esi, 0x6b
    jle object_at_20cb
    {disp32} jmp object_at_232e
ExplodeEnergyBlock_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    push eax
    cwde
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, edx
    shl eax, 3
    add eax, edx
    shl eax, 2
    {noimm8s} mov ebx, OFFSET FLAT:_sector
    add eax, edx
    add ebx, eax
    movzx ebp, word ptr [ebx]
    mov edx, ebp
    xor esi, esi
    shl edx, 5
    jmp object_at_216d
object_at_2134:
    movsx edi, word ptr [edx + _wall + 12]
    mov eax, edi
    shl eax, 5
    movsx ecx, byte ptr [eax + _wall + 19]
    cmp ecx, 4
    jge object_at_2156
    xor ch, ch
    mov byte ptr [eax + _wall + 19], ch
    jmp object_at_215d
object_at_2156:
    mov byte ptr [eax + _wall + 19], 7
object_at_215d:
    mov al, 0x32
    shl edi, 5
    inc esi
    add edx, 0x20
    inc ebp
    mov byte ptr [edi + _wall + 18], al
object_at_216d:
    xor eax, eax
    mov ax, word ptr [ebx + 2]
    cmp esi, eax
    jl object_at_2134
    movsx eax, byte ptr [ebx + 0x1d]
    cmp eax, 4
    jge object_at_2186
    mov byte ptr [ebx + 0x1d], 0
    jmp object_at_218a
object_at_2186:
    mov byte ptr [ebx + 0x1d], 7
object_at_218a:
    movsx esi, word ptr [esp]
    imul ecx, esi, 0x2b
    mov byte ptr [ebx + 0x15], 0x32
    {noimm8s} mov word ptr [ebx + 0x23], 0xffff
    mov edx, dword ptr [ebx + 0x10]
    mov edi, dword ptr [ecx + _sprite + 8]
    add edx, edi
    mov eax, edx
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov dword ptr [ebx + 0x10], edi
    {noimm8s} mov edx, 3
    mov dword ptr [ecx + _sprite + 8], eax
    mov eax, esi
    call BuildSpark_
    xor edx, edx
    mov ah, 0x64
    mov word ptr [ecx + _sprite + 12], dx
    mov byte ptr [ecx + _sprite + 17], ah
    xor eax, eax
    mov edx, esi
    mov ax, word ptr [_StaticSound + 156]
    call PlayFX2_
    xor dl, dl
    mov byte ptr [ecx + _sprite + 17], dl
    mov cx, word ptr [_nEnergyTowers]
    dec ecx
    xor ebx, ebx
    mov word ptr [_nEnergyTowers], cx
object_at_21fd:
    {noimm8s} mov eax, 0xb
    call RandomSize_
    mov ecx, eax
    movsx eax, word ptr [esp]
    imul edx, eax, 0x2b
    mov word ptr [edx + _sprite + 23], cx
    {noimm8s} mov edx, 1
    inc ebx
    call BuildSpark_
    cmp ebx, 0x14
    jl object_at_21fd
    {noimm8s} mov ebx, 0x10
    mov edx, ebx
    mov eax, ebx
    call TintPalette_
    movsx ecx, word ptr [_nEnergyTowers]
    cmp ecx, 1
    jne object_at_2266
    movsx eax, word ptr [_nEnergyChan]
    mov edx, ecx
    call ChangeChannel_
    {noimm8s} push OFFSET FLAT:__nullarea + 2102
    {noimm8s} push 0x3e8
    call StatusMessage_
    add esp, 8
    {disp32} jmp object_at_2320
object_at_2266:
    cmp word ptr [_nEnergyTowers], 0
    je object_at_2288
    push ecx
    {noimm8s} push OFFSET FLAT:__nullarea + 2131
    {noimm8s} push 0x1f4
    call StatusMessage_
    add esp, 0xc
    {disp32} jmp object_at_2320
object_at_2288:
    mov eax, dword ptr [esp]
    mov word ptr [_nFinaleSpr], ax
    mov eax, dword ptr [_totalclock]
    mov dword ptr [_lFinaleStart], eax
    test eax, eax
    jne object_at_22a8
    lea edi, [eax + 1]
    mov dword ptr [_lFinaleStart], edi
object_at_22a8:
    xor edi, edi
    xor ecx, ecx
    jmp object_at_2310
object_at_22ae:
    movsx eax, byte ptr [ecx + _sector + 28]
    cmp eax, 1
    jne object_at_22c2
    xor ah, ah
    mov byte ptr [ecx + _sector + 28], ah
object_at_22c2:
    movsx eax, byte ptr [ecx + _sector + 29]
    cmp eax, 1
    jne object_at_22d6
    xor dl, dl
    mov byte ptr [ecx + _sector + 29], dl
object_at_22d6:
    mov dx, word ptr [ecx + _sector]
    xor esi, esi
    movsx eax, dx
    mov si, word ptr [ecx + _sector + 2]
    add esi, eax
    jmp object_at_2305
object_at_22ed:
    shl eax, 5
    movsx ebx, byte ptr [eax + _wall + 19]
    cmp ebx, 1
    jne object_at_2304
    xor bl, bl
    mov byte ptr [eax + _wall + 19], bl
object_at_2304:
    inc edx
object_at_2305:
    movsx eax, dx
    cmp eax, esi
    jl object_at_22ed
    add ecx, 0x25
    inc edi
object_at_2310:
    movsx eax, word ptr [_numsectors]
    cmp edi, eax
    jl object_at_22ae
    call KillCreatures_
object_at_2320:
    movsx eax, word ptr [esp]
    xor edx, edx
    call changespritestat_
object_at_232b:
    add esp, 4
object_at_232e:
    pop ebp
object_at_232f:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncEnergyBlock_:
    push ecx
    push esi
    push edi
    push ebp
    mov esi, eax
    mov ecx, edx
    movsx eax, bx
    mov di, word ptr [eax*8 + _RunData]
    mov eax, esi
    {noimm8s} and eax, 0x7f0000
    {noimm8s} cmp eax, 0x80000
    jb object_at_2379
    {disp32} jbe object_at_240c
    {noimm8s} cmp eax, 0x90000
    {disp32} jb object_at_2499
    {disp32} jbe object_at_24ad
    {noimm8s} cmp eax, 0xa0000
    je object_at_239a
    {disp32} jmp object_at_2499
object_at_2379:
    {noimm8s} cmp eax, 0x20000
    {disp32} jb object_at_2499
    {disp32} jbe object_at_24ad
    {noimm8s} cmp eax, 0x30000
    {disp32} je object_at_24ad
    {disp32} jmp object_at_2499
object_at_239a:
    movsx ecx, di
    imul edx, ecx, 0x2b
    mov ax, word ptr [edx + _sprite + 33]
    movsx ebx, ax
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    shl eax, 2
    add ebx, eax
    movsx eax, word ptr [ebx + _sector + 35]
    cmp eax, -1
    {disp32} je object_at_24ad
    mov eax, dword ptr [edx + _sprite + 8]
    mov ebp, dword ptr [ebx + _sector + 16]
    mov dword ptr [ebx + _sector + 16], eax
    {noimm8s} sub eax, 0x100
    mov dword ptr [edx + _sprite + 8], eax
    mov eax, ecx
    call CheckRadialDamage_
    mov dword ptr [ebx + _sector + 16], ebp
    mov ebx, dword ptr [edx + _sprite + 8]
    {noimm8s} add ebx, 0x100
    mov ecx, eax
    mov dword ptr [edx + _sprite + 8], ebx
    test eax, eax
    {disp32} jle object_at_24ad
object_at_240c:
    sar ecx, 2
    test ecx, ecx
    {disp32} jle object_at_24ad
    movsx ebx, di
    imul eax, ebx, 0x2b
    xor edx, edx
    mov dl, byte ptr [eax + _sprite + 17]
    cmp ecx, edx
    jl object_at_243d
    xor dh, dh
    mov byte ptr [eax + _sprite + 17], dh
    mov eax, ebx
    call ExplodeEnergyBlock_
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_243d:
    sub dl, cl
    mov byte ptr [eax + _sprite + 17], dl
    movsx eax, word ptr [_lasthitsect]
    xor edx, edx
    call insertsprite_
    movsx ebx, ax
    imul eax, ebx, 0x2b
    mov edx, dword ptr [_lasthitx]
    mov word ptr [eax + _sprite + 23], si
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [_lasthity]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [_lasthitz]
    mov dword ptr [eax + _sprite + 8], edx
    mov eax, ebx
    xor edx, edx
    call BuildSpark_
    mov eax, ebx
    call mydeletesprite_
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_2499:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 2151
    call DebugOut_
    add esp, 8
object_at_24ad:
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
BuildObject_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov edi, edx
    mov dword ptr [esp], ebx
    movsx eax, word ptr [_ObjectCount]
    {noimm8s} cmp eax, 0x80
    jl object_at_24db
    {noimm8s} push OFFSET FLAT:__nullarea + 2178
    call bail2dos_
    add esp, 4
object_at_24db:
    movsx eax, di
    mov cx, word ptr [_ObjectCount]
    movsx edx, word ptr [eax*2 + _ObjectStatnum]
    mov eax, ecx
    inc eax
    movsx ebx, si
    mov word ptr [_ObjectCount], ax
    mov eax, ebx
    imul ebx, ebx, 0x2b
    call changespritestat_
    mov dx, word ptr [ebx + _sprite + 12]
    {noimm8s} or edx, 0x101
    mov eax, edx
    {noimm8s} and eax, 0x7ffd
    xor edx, edx
    mov word ptr [ebx + _sprite + 12], ax
    mov word ptr [ebx + _sprite + 25], dx
    mov word ptr [ebx + _sprite + 27], dx
    mov word ptr [ebx + _sprite + 29], dx
    {noimm8s} mov word ptr [ebx + _sprite + 41], 0xffff
    call HeadRun_
    inc eax
    mov word ptr [ebx + _sprite + 37], ax
    movsx ebp, cx
    mov ax, word ptr [ebx + _sprite + 37]
    mov word ptr [ebx + _sprite + 39], dx
    dec eax
    mov edx, ebp
    cwde
    {noimm8s} or edx, 0x170000
    call AddRunRec_
    mov word ptr [ebx + _sprite + 31], ax
    {noimm8s} mov eax, 3
    call GrabTimeSlot_
    mov eax, ebp
    shl eax, 3
    sub eax, ebp
    movsx ebx, word ptr [ebx + _sprite + 35]
    add eax, eax
    cmp ebx, 0x61
    jne object_at_259c
    {noimm8s} mov word ptr [eax + _ObjectList + 2], 4
    jmp object_at_25a5
object_at_259c:
    {noimm8s} mov word ptr [eax + _ObjectList + 2], 0x78
object_at_25a5:
    movsx eax, cx
    mov ebx, eax
    shl ebx, 3
    mov edx, eax
    sub ebx, eax
    {noimm8s} or edx, 0x170000
    add ebx, ebx
    movsx eax, word ptr [_NewRun]
    mov word ptr [ebx + _ObjectList + 6], si
    call AddRunRec_
    mov word ptr [ebx + _ObjectList + 4], ax
    movsx eax, di
    movsx eax, word ptr [eax*2 + _ObjectSeq]
    cmp eax, -1
    {disp32} jle object_at_2679
    mov ax, word ptr [eax*2 + _SeqOffsets]
    mov word ptr [ebx + _ObjectList + 8], ax
    test di, di
    jne object_at_261c
    cwde
    movsx edx, word ptr [eax*2 + _SeqSize]
    lea ebp, [edx - 1]
    {noimm8s} mov eax, 4
    xor edx, edx
    call RandomSize_
    div ebp
    mov word ptr [ebx + _ObjectList], dx
object_at_261c:
    movsx ebx, si
    imul ebx, ebx, 0x2b
    xor edx, edx
    movsx eax, word ptr [ebx + _sprite + 33]
    call insertsprite_
    movsx edx, cx
    mov esi, eax
    mov eax, edx
    shl eax, 3
    sub eax, edx
    mov word ptr [eax*2 + _ObjectList + 10], si
    mov eax, esi
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x8000
    mov edx, dword ptr [ebx + _sprite]
    mov dword ptr [eax + _sprite], edx
    mov edx, dword ptr [ebx + _sprite + 4]
    mov dword ptr [eax + _sprite + 4], edx
    mov edx, dword ptr [ebx + _sprite + 8]
    mov dword ptr [eax + _sprite + 8], edx
    jmp object_at_26b5
object_at_2679:
    xor eax, eax
    mov word ptr [ebx + _ObjectList], ax
    movsx eax, si
    imul eax, eax, 0x2b
    {noimm8s} mov edi, 0xffffffff
    movsx eax, word ptr [eax + _sprite + 35]
    mov word ptr [ebx + _ObjectList + 8], di
    cmp eax, 0x61
    jne object_at_26a9
    mov word ptr [ebx + _ObjectList + 10], di
    jmp object_at_26b5
object_at_26a9:
    mov eax, dword ptr [esp]
    neg eax
    mov word ptr [ebx + _ObjectList + 10], ax
object_at_26b5:
    movsx eax, cx
    {noimm8s} or eax, 0x170000
    {disp32} jmp object_at_1937
ExplodeScreen_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    cwde
    imul ebx, eax, 0x2b
    call GetSpriteHeight_
    mov edx, eax
    sar edx, 0x1f
    {load} sub eax, edx
    sar eax, 1
    mov edx, dword ptr [ebx + _sprite + 8]
    sub edx, eax
    xor ecx, ecx
    mov dword ptr [ebx + _sprite + 8], edx
    movsx ebx, si
object_at_26ed:
    mov eax, ebx
    xor edx, edx
    inc ecx
    call BuildSpark_
    cmp ecx, 0x1e
    jl object_at_26ed
    imul eax, ebx, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x8000
    xor eax, eax
    mov edx, ebx
    mov ax, word ptr [_StaticSound + 156]
    call PlayFX2_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
FuncObject_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    push eax
    mov edi, edx
    movsx eax, bx
    mov ax, word ptr [eax*8 + _RunData]
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    sub eax, edx
    {noimm8s} mov esi, OFFSET FLAT:_ObjectList
    add eax, eax
    add esi, eax
    mov ax, word ptr [esi + 6]
    movsx edx, ax
    imul ecx, edx, 0x2b
    mov dword ptr [esp + 0xc], eax
    mov ax, word ptr [ecx + _sprite + 35]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    mov bx, word ptr [esi + 8]
    {noimm8s} cmp eax, 0x80000
    jb object_at_2797
    {disp32} jbe object_at_2c58
    {noimm8s} cmp eax, 0x90000
    {disp32} jb object_at_2ce6
    {disp32} jbe object_at_2cc4
    {noimm8s} cmp eax, 0xa0000
    {disp32} je object_at_2acc
    {disp32} jmp object_at_2ce6
object_at_2797:
    {noimm8s} cmp eax, 0x20000
    {disp32} jb object_at_2ce6
    jbe object_at_27b4
    {noimm8s} cmp eax, 0x30000
    {disp32} je object_at_29f9
    {disp32} jmp object_at_2ce6
object_at_27b4:
    movsx eax, word ptr [esp + 4]
    cmp eax, 0x61
    {disp32} je object_at_29f9
    mov cx, word ptr [ecx + _sprite + 12]
    {noimm8s} and ecx, 0x101
    movsx ecx, cx
    test ecx, ecx
    {disp32} je object_at_29f9
    {noimm8s} cmp eax, 0x98
    je object_at_27e8
    mov eax, edx
    call Gravity_
object_at_27e8:
    movsx eax, bx
    cmp eax, -1
    je object_at_2820
    mov dx, word ptr [esi]
    inc edx
    mov word ptr [esi], dx
    cmp dx, word ptr [eax*2 + _SeqSize]
    jl object_at_2806
    {noimm8s} mov word ptr [esi], 0
object_at_2806:
    movsx eax, bx
    movsx edx, word ptr [esi]
    call GetSeqPicnum2_
    movsx edx, word ptr [esp + 0xc]
    imul edx, edx, 0x2b
    mov word ptr [edx + _sprite + 21], ax
object_at_2820:
    mov di, word ptr [esi + 2]
    test di, di
    {disp32} jge object_at_2a01
    mov eax, edi
    inc ax
    mov word ptr [esi + 2], ax
    {disp32} jne object_at_2a01
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    je object_at_286c
    movsx edx, word ptr [esp + 0xc]
    imul edx, edx, 0x2b
    movsx ecx, word ptr [edx + _sprite + 33]
    mov eax, ecx
    shl eax, 3
    add eax, ecx
    mov edx, dword ptr [edx + _sprite + 8]
    cmp edx, dword ptr [ecx + eax*4 + _sector + 16]
    jge object_at_2876
object_at_286c:
    {noimm8s} mov dword ptr [esp + 8], 0x24
    jmp object_at_287e
object_at_2876:
    {noimm8s} mov dword ptr [esp + 8], 0x22
object_at_287e:
    movsx edi, word ptr [esp + 0xc]
    imul edi, edi, 0x2b
    {noimm8s} push 0x80
    mov ecx, dword ptr [edi + _sprite + 8]
    mov ebx, dword ptr [edi + _sprite + 4]
    mov edx, dword ptr [edi + _sprite]
    movsx eax, word ptr [edi + _sprite + 33]
    call AddFlash_
    movsx edx, word ptr [edi + _sprite + 33]
    mov eax, edx
    push 4
    shl eax, 3
    {noimm8s} push 0xf0
    add eax, edx
    mov ebp, dword ptr [edi + _sprite + 4]
    push edx
    mov ecx, dword ptr [edx + eax*4 + _sector + 16]
    xor ebx, ebx
    push ecx
    movsx edx, word ptr [esp + 0x18]
    push ebp
    {noimm8s} mov eax, 0xffffffff
    mov ecx, dword ptr [edi + _sprite]
    call BuildAnim_
    mov edi, dword ptr [esp + 0xc]
    movsx eax, word ptr [esp + 4]
    {noimm8s} or edi, 0x4000
    {noimm8s} cmp eax, 0x8d
    jne object_at_293c
    {noimm8s} mov ecx, 4
object_at_2900:
    mov eax, ecx
    sar eax, 2
    inc eax
    xor ebx, ebx
    movsx edx, ax
    {noimm8s} mov eax, 0x2e
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, di
    inc ecx
    call BuildCreatureChunk_
    cmp ecx, 8
    jl object_at_2900
    movsx eax, word ptr [esp + 0xc]
    {noimm8s} mov ebx, 0x14
    {noimm8s} mov edx, 0xc8
    call RadialDamageEnemy_
    jmp object_at_296c
object_at_293c:
    {noimm8s} cmp eax, 0x98
    jne object_at_296c
    xor ecx, ecx
object_at_2945:
    mov eax, ecx
    sar eax, 1
    add eax, 3
    xor ebx, ebx
    movsx edx, ax
    {noimm8s} mov eax, 0x2e
    call GetSeqPicnum_
    movsx edx, ax
    movsx eax, di
    inc ecx
    call BuildCreatureChunk_
    cmp ecx, 8
    jl object_at_2945
object_at_296c:
    movsx eax, word ptr [_levelnum]
    cmp eax, 0x14
    jle object_at_29d5
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x8d
    jne object_at_29d5
    movsx ecx, word ptr [esp + 0xc]
    mov eax, ecx
    imul edx, ecx, 0x2b
    call StartRegenerate_
    mov ax, word ptr [esi + 0xa]
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [esi + 2], 0x78
    mov ebx, dword ptr [eax + _sprite]
    mov dword ptr [edx + _sprite], ebx
    mov ebx, dword ptr [eax + _sprite + 4]
    mov dword ptr [edx + _sprite + 4], ebx
    mov ebx, dword ptr [eax + _sprite + 8]
    mov dword ptr [edx + _sprite + 8], ebx
    movsx edx, word ptr [eax + _sprite + 33]
    mov eax, ecx
    call mychangespritesect_
    jmp object_at_29f9
object_at_29d5:
    movsx edx, word ptr [esp + 0xc]
    imul eax, edx, 0x2b
    movsx eax, word ptr [eax + _sprite + 31]
    call SubRunRec_
    movsx eax, word ptr [esi + 4]
    call SubRunRec_
    mov eax, edx
object_at_29f4:
    call mydeletesprite_
object_at_29f9:
    add esp, 0x10
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
object_at_2a01:
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    je object_at_29f9
    movsx eax, word ptr [esp + 0xc]
    imul esi, eax, 0x2b
    push 0
    push 0
    push 0
    movsx ecx, word ptr [esi + _sprite + 29]
    movsx ebx, word ptr [esi + _sprite + 27]
    movsx edx, word ptr [esi + _sprite + 25]
    shl ebx, 6
    shl edx, 6
    call movesprite_
    mov ebx, eax
    movsx eax, word ptr [esi + _sprite + 35]
    {noimm8s} cmp eax, 0x8d
    jne object_at_2a52
    mov byte ptr [esi + _sprite + 15], 1
object_at_2a52:
    {noimm8s} test ebx, 0x20000
    je object_at_2a8c
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 25]
    mov ecx, edx
    sar ecx, 3
    sub edx, ecx
    mov word ptr [eax + _sprite + 25], dx
    movsx edx, word ptr [eax + _sprite + 27]
    mov ecx, edx
    sar ecx, 3
    sub edx, ecx
    mov word ptr [eax + _sprite + 27], dx
object_at_2a8c:
    mov eax, ebx
    {noimm8s} and eax, 0xc000
    {noimm8s} cmp eax, 0x8000
    {disp32} jb object_at_29f9
    {disp32} jbe object_at_29f9
    {noimm8s} cmp eax, 0xc000
    {disp32} jne object_at_29f9
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    xor ebx, ebx
    mov word ptr [eax + _sprite + 27], bx
    mov word ptr [eax + _sprite + 25], bx
    {disp32} jmp object_at_29f9
object_at_2acc:
    cmp word ptr [esi + 2], 0
    {disp32} jle object_at_29f9
    mov ax, word ptr [ecx + _sprite + 12]
    {noimm8s} and eax, 0x101
    cwde
    test eax, eax
    {disp32} je object_at_29f9
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x98
    jne object_at_2b3d
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0xc9
    je object_at_2b3d
    movsx eax, word ptr [_nRadialBullet]
    cmp eax, 3
    je object_at_2b21
    cmp eax, -1
    jg object_at_2b3d
object_at_2b21:
    movsx eax, word ptr [_nRadialSpr]
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x8d
    {disp32} jne object_at_29f9
object_at_2b3d:
    movsx edx, word ptr [esp + 0xc]
    mov eax, edx
    call CheckRadialDamage_
    mov edi, eax
    test eax, eax
    {disp32} jle object_at_29f9
    imul edx, edx, 0x2b
    movsx eax, word ptr [edx + _sprite + 35]
    cmp eax, 0x62
    je object_at_2b66
    sub word ptr [esi + 2], di
object_at_2b66:
    movsx eax, word ptr [esp + 0xc]
    imul eax, eax, 0x2b
    movsx edx, word ptr [eax + _sprite + 35]
    {noimm8s} cmp edx, 0x98
    jne object_at_2b96
    xor ebx, ebx
    mov word ptr [eax + _sprite + 29], bx
    mov word ptr [eax + _sprite + 27], bx
    mov word ptr [eax + _sprite + 25], bx
    jmp object_at_2bce
object_at_2b96:
    cmp edx, 0x62
    je object_at_2bce
    mov cx, word ptr [eax + _sprite + 25]
    mov di, word ptr [eax + _sprite + 27]
    mov dx, word ptr [eax + _sprite + 29]
    sar cx, 1
    sar di, 1
    mov word ptr [eax + _sprite + 25], cx
    sar dx, 1
    mov word ptr [eax + _sprite + 27], di
    mov word ptr [eax + _sprite + 29], dx
object_at_2bce:
    cmp word ptr [esi + 2], 0
    {disp32} jg object_at_29f9
    movsx eax, word ptr [esp + 0xc]
    imul edx, eax, 0x2b
    movsx edx, word ptr [edx + _sprite + 35]
    {noimm8s} cmp edx, 0x98
    jne object_at_2c2b
    mov ax, word ptr [esi + 0xa]
    {noimm8s} mov word ptr [esi + 2], 0xffff
    test ax, ax
    {disp32} jl object_at_29f9
    movsx edx, ax
    mov eax, edx
    shl eax, 3
    sub eax, edx
    add eax, eax
    cmp word ptr [eax + _ObjectList + 2], 0
    {disp32} jle object_at_29f9
    {noimm8s} mov word ptr [eax + _ObjectList + 2], 0xffff
    {disp32} jmp object_at_29f9
object_at_2c2b:
    cmp edx, 0x61
    jne object_at_2c40
    {noimm8s} mov word ptr [esi + 2], 0
object_at_2c36:
    call ExplodeScreen_
    {disp32} jmp object_at_29f9
object_at_2c40:
    {noimm8s} mov eax, 4
object_at_2c45:
    call RandomSize_
    inc eax
    mov edi, eax
    neg edi
    mov word ptr [esi + 2], di
    {disp32} jmp object_at_29f9
object_at_2c58:
    movsx eax, word ptr [esp + 4]
    {noimm8s} cmp eax, 0x96
    {disp32} jge object_at_29f9
    mov cx, word ptr [esi + 2]
    test cx, cx
    {disp32} jle object_at_29f9
    cmp eax, 0x62
    je object_at_2c9b
    mov ebx, ecx
    sub ebx, edi
    mov word ptr [esi + 2], bx
    test bx, bx
    {disp32} jg object_at_29f9
    cmp eax, 0x61
    jne object_at_2c94
    mov eax, edx
    jmp object_at_2c36
object_at_2c94:
    {noimm8s} mov eax, 3
    jmp object_at_2c45
object_at_2c9b:
    {noimm8s} mov eax, 2
    call RandomSize_
    mov ebx, eax
    mov ax, word ptr [_StaticSound + 94]
    shl ebx, 9
    or ah, 0x20
    or eax, ebx
    {noimm8s} and eax, 0xffff
    call D3PlayFX_
    {disp32} jmp object_at_29f9
object_at_2cc4:
    movsx edx, bx
    cmp edx, -1
    {disp32} jle object_at_29f9
    mov eax, dword ptr [esp]
    {noimm8s} mov ecx, 1
    movsx ebx, word ptr [esi]
    cwde
    call PlotSequence_
    {disp32} jmp object_at_29f9
object_at_2ce6:
    mov eax, dword ptr [esp]
    {noimm8s} and eax, 0x7f0000
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 2151
    call DebugOut_
    add esp, 8
    {disp32} jmp object_at_29f9
BuildDrip_:
    push ebx
    push edx
    mov ebx, eax
    movsx eax, word ptr [_nDrips]
    cmp eax, 0x32
    jl object_at_2d1e
    {noimm8s} push OFFSET FLAT:__nullarea + 2197
    call bail2dos_
    add esp, 4
object_at_2d1e:
    mov ax, word ptr [_nDrips]
    movsx edx, ax
    inc eax
    shl edx, 2
    mov word ptr [_nDrips], ax
    {noimm8s} mov eax, 8
    {noimm8s} add edx, OFFSET FLAT:_sDrip
    call RandomSize_
    {noimm8s} add eax, 0x5a
    mov word ptr [edx], bx
    mov word ptr [edx + 2], ax
    movsx edx, bx
    imul edx, edx, 0x2b
    {noimm8s} mov word ptr [edx + _sprite + 12], 0x8000
    pop edx
    pop ebx
    ret
DoDrips_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    {noimm8s} mov ecx, OFFSET FLAT:_sDrip
    xor edi, edi
    {disp32} jmp object_at_2ded
object_at_2d74:
    mov dx, word ptr [ecx + 2]
    dec edx
    mov word ptr [ecx + 2], dx
    test dx, dx
    jg object_at_2de9
    mov ax, word ptr [ecx]
    mov dword ptr [esp], eax
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 33]
    mov ax, word ptr [eax*2 + _SectFlag]
    xor al, al
    mov bx, word ptr [_SeqOffsets + 124]
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    jne object_at_2daf
    inc ebx
object_at_2daf:
    {noimm8s} mov eax, 2
    movsx esi, bx
    xor edx, edx
    movsx ebx, word ptr [esi*2 + _SeqSize]
    call RandomSize_
    div ebx
    movsx eax, word ptr [esp]
    movsx ebx, dx
    mov edx, esi
    call MoveSequence_
    {noimm8s} mov eax, 8
    call RandomSize_
    {noimm8s} add eax, 0x5a
    mov word ptr [ecx + 2], ax
object_at_2de9:
    inc edi
    add ecx, 4
object_at_2ded:
    movsx eax, word ptr [_nDrips]
    cmp edi, eax
    {disp32} jl object_at_2d74
    xor esi, esi
    xor ebx, ebx
    jmp object_at_2e73
object_at_2e02:
    add byte ptr [ebx + _sBob + 2], 4
    xor eax, eax
    mov al, byte ptr [ebx + _sBob + 2]
    shl eax, 3
    {noimm8s} and eax, 0x7ff
    movsx edx, word ptr [eax*2 + _sintable]
    mov cl, byte ptr [ebx + _sBob + 3]
    sar edx, 4
    test cl, cl
    je object_at_2e48
    movsx eax, word ptr [ebx + _sBob]
    imul eax, eax, 0x25
    mov ecx, dword ptr [ebx + _sBob + 4]
    add edx, ecx
    mov dword ptr [eax + _sector + 12], edx
    jmp object_at_2e6f
object_at_2e48:
    movsx eax, word ptr [ebx + _sBob]
    imul ecx, eax, 0x25
    mov edi, dword ptr [ebx + _sBob + 4]
    add edi, edx
    mov edx, edi
    mov ebp, dword ptr [ecx + _sector + 16]
    sub edx, ebp
    mov dword ptr [ecx + _sector + 16], edi
    call MoveSectorSprites_
object_at_2e6f:
    add ebx, 8
    inc esi
object_at_2e73:
    movsx eax, word ptr [_nBobs]
    cmp esi, eax
    jl object_at_2e02
    {disp32} jmp object_at_232b
SnapBobs_:
    push ebx
    push ecx
    push esi
    push edi
    push eax
    mov edi, edx
    {noimm8s} mov ecx, 0xffffffff
    xor edx, edx
    xor eax, eax
    mov ebx, ecx
    jmp object_at_2ebe
object_at_2e97:
    mov si, word ptr [eax + _sBob]
    cmp si, word ptr [esp]
    jne object_at_2eab
    movsx esi, cx
    mov ebx, edx
    jmp object_at_2eb5
object_at_2eab:
    cmp di, si
    jne object_at_2eba
    movsx esi, bx
    mov ecx, edx
object_at_2eb5:
    cmp esi, -1
    jne object_at_2ec9
object_at_2eba:
    add eax, 8
    inc edx
object_at_2ebe:
    movsx esi, word ptr [_nBobs]
    cmp edx, esi
    jl object_at_2e97
object_at_2ec9:
    movsx eax, cx
    cmp eax, -1
    {disp32} jle object_at_1b89
    movsx edx, bx
    cmp edx, -1
    {disp32} jle object_at_1b89
    mov dl, byte ptr [edx*8 + _sBob + 2]
    mov byte ptr [eax*8 + _sBob + 2], dl
    {disp32} jmp object_at_1b89
AddSectorBob_:
    push ecx
    sub esp, 4
    mov ecx, eax
    mov word ptr [esp], dx
    movsx eax, word ptr [_nBobs]
    {noimm8s} cmp eax, 0xc8
    jl object_at_2f19
    {noimm8s} push OFFSET FLAT:__nullarea + 2214
    call bail2dos_
    add esp, 4
object_at_2f19:
    movsx edx, word ptr [_nBobs]
    shl edx, 3
    mov byte ptr [edx + _sBob + 3], bl
    test bx, bx
    je object_at_2f41
    movsx ebx, cx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov eax, dword ptr [ebx + eax*4 + _sector + 12]
    jmp object_at_2f52
object_at_2f41:
    movsx ebx, cx
    mov eax, ebx
    shl eax, 3
    add eax, ebx
    mov eax, dword ptr [ebx + eax*4 + _sector + 16]
object_at_2f52:
    mov dword ptr [edx + _sBob + 4], eax
    mov bl, byte ptr [esp]
    movsx edx, word ptr [_nBobs]
    shl bl, 4
    mov eax, edx
    mov byte ptr [edx*8 + _sBob + 2], bl
    mov edx, dword ptr [esp]
    mov word ptr [eax*2 + _sBobID], dx
    mov dx, word ptr [_nBobs]
    movsx eax, dx
    mov word ptr [eax*8 + _sBob], cx
    movsx eax, cx
    mov bl, byte ptr [eax*2 + _SectFlag + 1]
    inc edx
    or bl, 0x10
    mov word ptr [_nBobs], dx
    mov byte ptr [eax*2 + _SectFlag + 1], bl
    add esp, 4
    pop ecx
    ret
FindTrail_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    movsx ebx, word ptr [_nTrails]
    xor edx, edx
    xor eax, eax
    jmp object_at_2fd1
object_at_2fbe:
    cmp cx, word ptr [eax + _sTrail + 2]
    jne object_at_2fcd
    mov eax, edx
    pop edx
    pop ecx
    pop ebx
    ret
object_at_2fcd:
    add eax, 8
    inc edx
object_at_2fd1:
    cmp edx, ebx
    jl object_at_2fbe
    mov dx, word ptr [_nTrails]
    movsx eax, dx
    {noimm8s} mov ebx, 0xffffffff
    mov word ptr [eax*8 + _sTrail + 2], cx
    mov word ptr [eax*8 + _sTrail], bx
    mov eax, edx
    inc edx
    mov word ptr [_nTrails], dx
    pop edx
    pop ecx
    pop ebx
    ret
ProcessTrailSprite_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 8
    push eax
    push edx
    mov edx, ebx
    movsx eax, word ptr [_nTrailPoints]
    cmp eax, 0x64
    jl object_at_3026
    {noimm8s} push OFFSET FLAT:__nullarea + 2230
    call bail2dos_
    add esp, 4
object_at_3026:
    movsx eax, word ptr [esp + 4]
    imul eax, eax, 0x2b
    mov bx, word ptr [_nTrailPoints]
    movsx edi, bx
    mov ebp, dword ptr [eax + _sprite]
    mov eax, dword ptr [eax + _sprite + 4]
    mov dword ptr [edi*8 + _sTrailPoint + 4], eax
    movsx eax, dx
    mov edx, ebx
    inc edx
    mov dword ptr [edi*8 + _sTrailPoint], ebp
    mov word ptr [_nTrailPoints], dx
    call FindTrail_
    mov dword ptr [esp + 8], eax
    movsx ecx, ax
    mov eax, dword ptr [esp]
    {noimm8s} {load} sub eax, 0x384
    mov word ptr [esp + 0xc], ax
    shl ecx, 3
    mov al, byte ptr [esp + 0xc]
    mov dx, word ptr [ecx + _sTrail]
    mov byte ptr [edi + _nTrailPointVal], al
    movsx eax, dx
    mov esi, ebx
    cmp eax, -1
    jne object_at_30bf
    mov word ptr [ecx + _sTrail], bx
    {noimm8s} mov edx, 0xffffffff
    mov word ptr [ecx + _sTrail + 4], bx
    mov word ptr [edi*2 + _nTrailPointNext], dx
    mov word ptr [edi*2 + _nTrailPointPrev], dx
    {disp32} jmp object_at_315a
object_at_30bf:
    {noimm8s} mov ecx, 0xffffffff
    mov edi, dword ptr [esp + 0xc]
object_at_30c8:
    movsx eax, dx
    cmp eax, -1
    je object_at_3125
    xor ebx, ebx
    mov bl, byte ptr [eax + _nTrailPointVal]
    add eax, eax
    cmp bx, di
    jle object_at_311a
    movsx ebx, si
    mov di, word ptr [eax + _nTrailPointPrev]
    mov word ptr [ebx*2 + _nTrailPointPrev], di
    mov word ptr [eax + _nTrailPointPrev], si
    movsx eax, word ptr [esp + 8]
    shl eax, 3
    mov word ptr [ebx*2 + _nTrailPointNext], dx
    cmp dx, word ptr [eax + _sTrail]
    jne object_at_3125
    mov word ptr [eax + _sTrail], si
    jmp object_at_3125
object_at_311a:
    mov ecx, edx
    mov dx, word ptr [eax + _nTrailPointNext]
    jmp object_at_30c8
object_at_3125:
    movsx eax, dx
    cmp eax, -1
    jne object_at_315a
    movsx eax, cx
    mov word ptr [eax*2 + _nTrailPointNext], si
    movsx eax, si
    mov word ptr [eax*2 + _nTrailPointPrev], cx
    {noimm8s} mov word ptr [eax*2 + _nTrailPointNext], 0xffff
    movsx eax, word ptr [esp + 8]
    mov word ptr [eax*8 + _sTrail + 4], si
object_at_315a:
    movsx eax, word ptr [esp + 4]
    {disp32} jmp object_at_29f4
SectIsMoving_:
    push ebx
    push ecx
    push edx
    mov ecx, eax
    xor edx, edx
    xor eax, eax
    jmp object_at_3185
object_at_316f:
    cmp cx, word ptr [eax + _sMoveSect]
    jne object_at_3181
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
object_at_3181:
    add eax, 0x10
    inc edx
object_at_3185:
    movsx ebx, word ptr [_nMoveSects]
    cmp edx, ebx
    jl object_at_316f
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
AddMovingSector_:
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov dword ptr [esp], edx
    mov edi, ecx
    movsx eax, word ptr [_nMoveSects]
    cmp eax, 0x32
    jl object_at_31bc
    {noimm8s} push OFFSET FLAT:__nullarea + 2298
    call bail2dos_
    add esp, 4
object_at_31bc:
    movsx eax, si
    movsx ecx, bx
    call CreatePushBlock_
    mov eax, ecx
    call FindTrail_
    movsx edx, word ptr [_nMoveSects]
    {noimm8s} mov ebx, 1
    mov word ptr [edx*2 + _sMoveDir], bx
    mov dx, word ptr [_nMoveSects]
    movsx ebp, dx
    shl ebp, 4
    add edx, ebx
    {noimm8s} mov ebx, OFFSET FLAT:_sMoveSect
    mov word ptr [_nMoveSects], dx
    add ebx, ebp
    movsx edx, word ptr [esp]
    {noimm8s} mov ebp, 0x3e8
    mov word ptr [ebx + 2], ax
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    {noimm8s} mov word ptr [ebx + 4], 0xffff
    {noimm8s} mov word ptr [ebx + 8], 0xffff
    mov word ptr [ebx + 6], di
    inc eax
    and edi, 8
    mov dword ptr [ebx + 0xa], eax
    movsx eax, di
    mov word ptr [ebx], si
    test eax, eax
    je object_at_324b
    mov edx, ecx
    mov eax, ecx
    sar edx, 0x1f
    idiv ebp
    movsx eax, dx
    call AllocChannel_
    mov word ptr [ebx + 0xe], ax
    jmp object_at_3251
object_at_324b:
    {noimm8s} mov word ptr [ebx + 0xe], 0xffff
object_at_3251:
    movsx edx, si
    mov ebx, edx
    shl ebx, 3
    add ebx, edx
    or byte ptr [edx + ebx*4 + _sector + 27], 0x40
    add esp, 4
    pop ebp
    pop edi
    pop esi
    ret
DoMovingSects_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x18
    {noimm8s} mov esi, OFFSET FLAT:_sMoveSect
    xor edx, edx
    xor edi, edi
    mov dword ptr [esp + 0x10], edx
    {disp32} jmp object_at_348a
object_at_3285:
    movsx eax, word ptr [esi]
    cmp eax, -1
    {disp32} je object_at_347b
    mov ax, word ptr [esi + 0xe]
    cwde
    cmp eax, -1
    je object_at_32aa
    cmp word ptr [eax*8 + _channel + 4], 0
    {disp32} je object_at_347b
object_at_32aa:
    mov ax, word ptr [esi]
    mov dword ptr [esp + 0x14], eax
    cwde
    imul eax, eax, 0x25
    movsx ecx, word ptr [eax + _sector + 35]
    shl ecx, 4
    movsx eax, word ptr [esi + 4]
    {noimm8s} add ecx, OFFSET FLAT:_sBlockInfo
    cmp eax, -1
    jne object_at_3335
    mov bx, word ptr [esi + 6]
    mov eax, ebx
    xor ah, bh
    and al, 0x20
    cwde
    test eax, eax
    je object_at_32e8
    movsx eax, word ptr [esi + 0xe]
    xor edx, edx
    call ChangeChannel_
object_at_32e8:
    xor bh, bh
    and bl, 0x10
    movsx eax, bx
    test eax, eax
    je object_at_3325
    mov ax, word ptr [edi + _sMoveDir]
    neg eax
    mov word ptr [edi + _sMoveDir], ax
    test ax, ax
    jle object_at_3317
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
    jmp object_at_3331
object_at_3317:
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail + 4]
    jmp object_at_3331
object_at_3325:
    movsx eax, word ptr [esi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
object_at_3331:
    mov word ptr [esi + 4], ax
object_at_3335:
    movsx eax, word ptr [esi + 4]
    shl eax, 3
    {noimm8s} add eax, OFFSET FLAT:_sTrailPoint
    mov ebp, dword ptr [ecx]
    mov ebx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    mov edx, dword ptr [ecx + 4]
    mov ecx, eax
    sub ebx, ebp
    sub ecx, edx
    mov eax, ebx
    mov edx, ecx
    call GetMyAngle_
    movsx edx, ax
    {noimm8s} add edx, 0x200
    {noimm8s} and edx, 0x7ff
    movsx edx, word ptr [edx*2 + _sintable]
    mov ebp, dword ptr [esi + 0xa]
    shl edx, 4
    imul ebp, edx
    and ah, 7
    cwde
    movsx eax, word ptr [eax*2 + _sintable]
    mov dword ptr [esp + 0xc], ebp
    shl eax, 4
    mov edx, dword ptr [esi + 0xa]
    imul edx, eax
    shl ebx, 0xe
    mov eax, ebp
    mov dword ptr [esp + 8], edx
    test eax, eax
    jns object_at_33a2
    neg eax
object_at_33a2:
    mov edx, eax
    mov eax, ebx
    shl ecx, 0xe
    test eax, eax
    jns object_at_33af
    neg eax
object_at_33af:
    cmp edx, eax
    jg object_at_33cb
    mov eax, dword ptr [esp + 8]
    test eax, eax
    jns object_at_33bd
    neg eax
object_at_33bd:
    mov edx, eax
    mov eax, ecx
    test eax, eax
    jns object_at_33c7
    neg eax
object_at_33c7:
    cmp edx, eax
    jle object_at_33fd
object_at_33cb:
    mov dword ptr [esp + 8], ecx
    mov cx, word ptr [edi + _sMoveDir]
    mov dword ptr [esp + 0xc], ebx
    test cx, cx
    jle object_at_33ed
    movsx eax, word ptr [esi + 4]
    mov ax, word ptr [eax*2 + _nTrailPointNext]
    jmp object_at_33f9
object_at_33ed:
    movsx eax, word ptr [esi + 4]
    mov ax, word ptr [eax*2 + _nTrailPointPrev]
object_at_33f9:
    mov word ptr [esi + 4], ax
object_at_33fd:
    movsx eax, word ptr [esi + 8]
    cmp eax, -1
    je object_at_3418
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    {noimm8s} mov edx, 0xffffffff
    call MoveSector_
object_at_3418:
    mov eax, dword ptr [esp + 0xc]
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    mov dword ptr [esp + 4], eax
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov edx, 0xffffffff
    mov dword ptr [esp], eax
    movsx eax, word ptr [esp + 0x14]
    call MoveSector_
    mov eax, dword ptr [esp + 0xc]
    cmp eax, dword ptr [esp + 4]
    jne object_at_3451
    mov eax, dword ptr [esp + 8]
    cmp eax, dword ptr [esp]
    je object_at_347b
object_at_3451:
    mov ecx, esp
    lea ebx, [esp + 4]
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [esi + 8]
    call MoveSector_
    lea ecx, [esp + 8]
    lea ebx, [esp + 0xc]
    {noimm8s} mov edx, 0xffffffff
    movsx eax, word ptr [esi + 8]
    call MoveSector_
object_at_347b:
    mov ebp, dword ptr [esp + 0x10]
    add edi, 2
    inc ebp
    add esi, 0x10
    mov dword ptr [esp + 0x10], ebp
object_at_348a:
    mov ebx, dword ptr [esp + 0x10]
    movsx eax, word ptr [_nMoveSects]
    cmp eax, ebx
    {disp32} jg object_at_3285
    add esp, 0x18
    {disp32} jmp object_at_232e
PostProcess_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x30
    {noimm8s} mov edi, OFFSET FLAT:_sMoveSect
    xor esi, esi
    xor ebp, ebp
    {disp32} jmp object_at_356a
object_at_34bc:
    movsx eax, word ptr [edi + 2]
    mov ax, word ptr [eax*8 + _sTrail]
    mov word ptr [edi + 4], ax
    mov ax, word ptr [edi + 6]
    xor ah, ah
    and al, 0x40
    cwde
    test eax, eax
    je object_at_34e7
    {noimm8s} mov edx, 1
    movsx eax, word ptr [edi + 0xe]
    call ChangeChannel_
object_at_34e7:
    movsx eax, word ptr [edi]
    mov dx, word ptr [eax*2 + _SectFlag]
    xor dl, dl
    and dh, 0x20
    {noimm8s} and edx, 0xffff
    je object_at_3563
    imul eax, eax, 0x25
    {noimm8s} add eax, OFFSET FLAT:_sector
    or byte ptr [eax + 0x1a], 0x40
    mov dh, byte ptr [eax + 0x1b]
    and dh, 0xbf
    xor ecx, ecx
    mov byte ptr [eax + 0x1b], dh
    xor eax, eax
    jmp object_at_3558
object_at_351a:
    cmp esi, ecx
    je object_at_3554
    mov dx, word ptr [edi + 2]
    cmp dx, word ptr [eax + _sMoveSect + 2]
    jne object_at_3554
    mov dx, word ptr [edi]
    xor ebx, ebx
    mov word ptr [eax + _sMoveSect + 8], dx
    movsx edx, dx
    movsx eax, word ptr [eax + _sMoveSect]
    {noimm8s} mov ecx, 0xffffffff
    call SnapSectors_
    mov word ptr [ebp + _sMoveSect], cx
    jmp object_at_3563
object_at_3554:
    add eax, 0x10
    inc ecx
object_at_3558:
    movsx edx, word ptr [_nMoveSects]
    cmp ecx, edx
    jl object_at_351a
object_at_3563:
    add ebp, 0x10
    inc esi
    add edi, 0x10
object_at_356a:
    movsx eax, word ptr [_nMoveSects]
    cmp esi, eax
    {disp32} jl object_at_34bc
    xor esi, esi
    mov dword ptr [esp + 0x20], esi
    mov dword ptr [esp + 4], esi
    {disp32} jmp object_at_35fb
object_at_3588:
    mov eax, dword ptr [esp + 0x20]
    cmp byte ptr [eax + _sBob + 3], 0
    jne object_at_35e4
    mov eax, dword ptr [esp + 4]
    mov ebp, dword ptr [esp + 0x20]
    xor ecx, ecx
    mov ax, word ptr [eax + _sBobID]
    xor edi, edi
    mov dword ptr [esp + 0x2c], eax
    jmp object_at_35d9
object_at_35ae:
    cmp ecx, esi
    je object_at_35d5
    cmp byte ptr [ebp + _sBob + 3], 0
    je object_at_35d5
    mov edx, dword ptr [esp + 0x2c]
    cmp dx, word ptr [edi + _sBobID]
    jne object_at_35d5
    movsx edx, cx
    movsx eax, si
    xor ebx, ebx
    call SnapSectors_
object_at_35d5:
    add edi, 2
    inc ecx
object_at_35d9:
    movsx eax, word ptr [_nBobs]
    cmp ecx, eax
    jl object_at_35ae
object_at_35e4:
    mov edx, dword ptr [esp + 0x20]
    mov ebx, dword ptr [esp + 4]
    inc esi
    add edx, 8
    add ebx, 2
    mov dword ptr [esp + 0x20], edx
    mov dword ptr [esp + 4], ebx
object_at_35fb:
    movsx eax, word ptr [_nBobs]
    cmp esi, eax
    jl object_at_3588
    movsx eax, word ptr [_levelnew]
    cmp eax, 0x14
    {disp32} jne object_at_36f9
    xor esi, esi
    xor ebp, ebp
    mov dword ptr [esp + 0x24], esi
    {disp32} jmp object_at_36a4
object_at_3623:
    mov eax, dword ptr [esp + 0x24]
    mov edx, dword ptr [esp + 0x24]
    xor edi, edi
    xor ecx, ecx
    mov di, word ptr [ebp + _sector]
    mov cx, word ptr [ebp + _sector + 2]
    mov word ptr [eax + _SectSoundSect], si
    mov ax, word ptr [_StaticSound + 124]
    mov ebx, edi
    add ecx, edi
    shl ebx, 5
    shl ecx, 5
    mov word ptr [edx + _SectSound], ax
    jmp object_at_3691
object_at_365d:
    movsx eax, word ptr [ebx + _wall + 14]
    {noimm8s} cmp eax, 0xe13
    jne object_at_368d
    mov ah, 1
    {noimm8s} mov edx, 0x197
    mov byte ptr [ebx + _wall + 19], ah
    movsx eax, si
    call insertsprite_
    cwde
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _sprite + 12], 0x8000
object_at_368d:
    add ebx, 0x20
    inc edi
object_at_3691:
    cmp ebx, ecx
    jl object_at_365d
    mov edi, dword ptr [esp + 0x24]
    add ebp, 0x25
    add edi, 2
    inc esi
    mov dword ptr [esp + 0x24], edi
object_at_36a4:
    movsx eax, word ptr [_numsectors]
    cmp esi, eax
    {disp32} jl object_at_3623
    xor esi, esi
    xor ecx, ecx
object_at_36b7:
    movsx eax, word ptr [ecx + _sprite + 35]
    {noimm8s} cmp eax, 0x400
    jge object_at_36e7
    movsx eax, word ptr [ecx + _sprite + 21]
    {noimm8s} cmp eax, 0xe13
    jne object_at_36e7
    {noimm8s} mov edx, 0x197
    movsx eax, si
    call changespritestat_
    mov byte ptr [ecx + _sprite + 15], 1
object_at_36e7:
    inc esi
    add ecx, 0x2b
    {noimm8s} cmp esi, 0x1000
    {disp32} jge object_at_3885
    jmp object_at_36b7
object_at_36f9:
    xor esi, esi
    mov dword ptr [esp + 0x18], esi
    mov dword ptr [esp + 8], esi
    mov dword ptr [esp], esi
    {disp32} jmp object_at_3876
object_at_370b:
    mov eax, dword ptr [esp + 8]
    {noimm8s} mov ecx, 0x7530
    mov bx, word ptr [eax + _SectSpeed]
    mov dword ptr [esp + 0x28], ecx
    test bx, bx
    je object_at_3769
    mov eax, dword ptr [esp + 0x18]
    cmp dword ptr [eax + _SectDepth], 0
    je object_at_3769
    mov eax, dword ptr [esp + 8]
    mov ax, word ptr [eax + _SectFlag]
    xor al, al
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    jne object_at_3769
    mov eax, dword ptr [esp + 8]
    mov edx, dword ptr [esp + 8]
    mov word ptr [eax + _SectSoundSect], si
    mov ax, word ptr [_StaticSound + 86]
    mov word ptr [edx + _SectSound], ax
    {disp32} jmp object_at_3856
object_at_3769:
    mov eax, dword ptr [esp]
    mov ebx, dword ptr [esp + 8]
    xor ecx, ecx
    xor ebp, ebp
    mov dword ptr [esp + 0xc], eax
    mov dword ptr [esp + 0x14], ecx
    {disp32} jmp object_at_3847
object_at_3781:
    cmp esi, ecx
    {disp32} je object_at_3838
    cmp word ptr [ebp + _SectSpeed], 0
    {disp32} je object_at_3838
    mov ax, word ptr [ebx + _SectFlag]
    xor al, al
    and ah, 0x40
    {noimm8s} and eax, 0xffff
    {disp32} jne object_at_3838
    mov edx, dword ptr [esp + 0xc]
    mov eax, dword ptr [esp + 0x14]
    mov dx, word ptr [edx + _sector]
    mov ax, word ptr [eax + _sector]
    movsx edx, dx
    cwde
    shl edx, 5
    mov edi, eax
    mov eax, dword ptr [edx + _wall]
    shl edi, 5
    mov dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [edi + _wall]
    sub dword ptr [esp + 0x1c], eax
    mov eax, dword ptr [esp + 0x1c]
    test eax, eax
    jns object_at_37ee
    neg eax
object_at_37ee:
    mov dword ptr [esp + 0x10], eax
    mov eax, dword ptr [edx + _wall + 4]
    sub eax, dword ptr [edi + _wall + 4]
    mov edi, dword ptr [esp + 0x10]
    test eax, eax
    jns object_at_3808
    neg eax
object_at_3808:
    {noimm8s} cmp edi, 0x3a98
    jge object_at_3838
    {noimm8s} cmp eax, 0x3a98
    jge object_at_3838
    add eax, edi
    cmp eax, dword ptr [esp + 0x28]
    jge object_at_3838
    mov dx, word ptr [_StaticSound + 86]
    mov dword ptr [esp + 0x28], eax
    mov word ptr [ebx + _SectSoundSect], cx
    mov word ptr [ebx + _SectSound], dx
object_at_3838:
    mov eax, dword ptr [esp + 0x14]
    add ebp, 2
    add eax, 0x25
    inc ecx
    mov dword ptr [esp + 0x14], eax
object_at_3847:
    movsx eax, word ptr [_numsectors]
    cmp ecx, eax
    {disp32} jl object_at_3781
object_at_3856:
    mov edx, dword ptr [esp + 0x18]
    mov ebx, dword ptr [esp + 8]
    mov ecx, dword ptr [esp]
    inc esi
    add edx, 4
    add ebx, 2
    add ecx, 0x25
    mov dword ptr [esp + 0x18], edx
    mov dword ptr [esp + 8], ebx
    mov dword ptr [esp], ecx
object_at_3876:
    movsx eax, word ptr [_numsectors]
    cmp esi, eax
    {disp32} jl object_at_370b
object_at_3885:
    xor esi, esi
    xor edx, edx
    {disp32} jmp object_at_391f
object_at_388e:
    mov ax, word ptr [edx + _ObjectList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x98
    {disp32} jne object_at_391b
    mov bx, word ptr [edx + _ObjectList + 10]
    test bx, bx
    je object_at_3912
    {noimm8s} mov eax, 0xffffffff
    mov edi, ebx
    xor ecx, ecx
    xor ebx, ebx
    mov word ptr [edx + _ObjectList + 10], ax
    jmp object_at_3905
object_at_38cb:
    cmp ecx, esi
    je object_at_3901
    mov ax, word ptr [ebx + _ObjectList + 6]
    cwde
    imul eax, eax, 0x2b
    movsx eax, word ptr [eax + _sprite + 35]
    {noimm8s} cmp eax, 0x98
    jne object_at_3901
    cmp di, word ptr [ebx + _ObjectList + 10]
    jne object_at_3901
    mov word ptr [edx + _ObjectList + 10], cx
    mov word ptr [ebx + _ObjectList + 10], si
    jmp object_at_391b
object_at_3901:
    add ebx, 0xe
    inc ecx
object_at_3905:
    movsx eax, word ptr [_ObjectCount]
    cmp ecx, eax
    jl object_at_38cb
    jmp object_at_391b
object_at_3912:
    {noimm8s} mov word ptr [edx + _ObjectList + 10], 0xffff
object_at_391b:
    add edx, 0xe
    inc esi
object_at_391f:
    movsx eax, word ptr [_ObjectCount]
    cmp esi, eax
    {disp32} jl object_at_388e
    add esp, 0x30
    {disp32} jmp object_at_232e
ps_module_end:
