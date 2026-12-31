; Original standalone block by default. PART=1 continues game_actor_helpers
; at the same origin. PART=2 emits only the trailing alignment.
; PART=4 continues the helpers and also emits the alignment.
%ifndef PART
%define PART 0
%endif
%if PART != 1 && PART != 4 && PART != 6
bits 32
org START_ADDRESS
%endif

%if PART != 2

    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 8
    mov di, word [PLAYER_HEAD]
loc_0010:
    test di, di
    jl short ACTOR_EXIT
    movsx ebp, di
    imul esi, ebp, 0x2c
    add esi, SPRITE
    mov ax, word [nosplit ebp*2 + NEXTSPRITESTAT]
    movsx ebx, word [esi + 0x22]
    mov dword [esp + 4], eax
    mov ecx, ebx
    shl ecx, 7
    lea eax, [ebp*8]
    sub ecx, ebx
    mov dx, word [esi + 0x1e]
    lea ecx, [ecx*4]
    add eax, ebp
    sub ecx, ebx
    lea eax, [eax*8]
    add ecx, ecx
    sub eax, ebp
    add ecx, PS
    test dx, dx
    jl near loc_0268
    cmp word [ecx + 0x31e], 0
    jl short loc_00b2
    mov edx, dword [ecx + 0x238]
    mov dword [esi], edx
    mov edx, dword [ecx + 0x23c]
    mov dword [esi + 4], edx
    mov edx, dword [ecx + 0x240]
    add edx, 0x2600
    mov dword [esi + 8], edx
    mov dword [eax + HIT_BPOSZ], edx
    mov ax, word [ecx + 0x29a]
    mov ebx, dword [esi + 4]
    mov edx, dword [esi]
    mov ecx, dword [esi + 8]
    mov word [esi + 0x1c], ax
    mov eax, ebp
    jmp near loc_0363
loc_00b2:
    cmp dword [MULTIMODE], 1
    jle short loc_00cc
    mov edx, esp
    mov eax, ebx
    call FINDOTHERPLAYER
    mov word [OTHERP], ax
    jmp short loc_00db
loc_00cc:
    mov ax, word [esi + 0x22]
    mov word [OTHERP], ax
    xor eax, eax
    mov dword [esp], eax
loc_00db:
    mov ebx, dword [esp]
    movsx eax, di
    movsx edx, word [esi + 0x22]
    call EXECUTE
    cmp dword [MULTIMODE], 1
    jle near loc_017d
    movsx edx, word [OTHERP]
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    movsx eax, word [nosplit eax*2 + PLAYER_SPRITE]
    imul eax, eax, 0x2c
    cmp word [eax + SPRITE_EXTRA], 0
    jle short loc_017d
    cmp byte [esi + 0x15], 0x20
    jbe short loc_017d
    cmp byte [eax + SPRITE_YREPEAT], 0x20
    jae short loc_017d
    cmp dword [esp], 0x578
    jge short loc_017d
    cmp word [ecx + 0x328], 0
    jne short loc_017d
    mov word [ecx + 0x328], 1
    mov word [ecx + 0x392], 0xffff
    movsx edx, word [OTHERP]
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    mov ax, word [nosplit eax*2 + PLAYER_SPRITE]
    mov word [ecx + 0x356], ax
loc_017d:
    cmp byte [GOD], 0
    je short loc_019f
    mov ax, word [MAX_PLAYER_HEALTH]
    mov word [esi + 0xc], 0x101
    mov word [esi + 0x2a], ax
    mov word [ecx + 0x388], 0x63f
loc_019f:
    cmp word [esi + 0x2a], 0
    jle short loc_01c7
    movsx edx, di
    lea eax, [edx*8]
    add eax, edx
    lea eax, [eax*8]
    sub eax, edx
    mov word [eax + HIT_OWNER], di
    jmp near loc_0258
loc_01c7:
    mov eax, dword [esi]
    mov dword [ecx + 0x214], eax
    mov eax, dword [esi + 4]
    mov dword [ecx + 0x218], eax
    mov eax, dword [esi + 8]
    mov word [ecx + 0x31e], 0xffff
    sub eax, 0x1400
    mov bx, word [ecx + 0x2c8]
    mov dword [ecx + 0x21c], eax
    test bx, bx
    jl short loc_0258
    movsx eax, bx
    imul eax, eax, 0x2c
    cmp word [eax + SPRITE_STATNUM], 0x400
    jge short loc_0258
    mov edx, dword [eax + SPRITE_Y]
    mov edi, dword [ecx + 0x218]
    mov ebp, dword [ecx + 0x214]
    mov eax, dword [eax + SPRITE]
    sub edx, edi
    sub eax, ebp
    call GETANGLE
    movsx edx, ax
    movsx eax, word [ecx + 0x298]
    call GETINCANGLE
    cwde
    mov edx, eax
    sar edx, 1
    movsx eax, word [ecx + 0x298]
    add eax, edx
    mov word [ecx + 0x298], ax
    and byte [ecx + 0x299], 7
loc_0258:
    mov ax, word [ecx + 0x298]
    mov word [esi + 0x1c], ax
    jmp near loc_0368
loc_0268:
    movsx edx, word [ecx + 0x38e]
    cmp edx, -1
    jne short loc_0280
    mov eax, ebp
    call DELETESPRITE
    jmp near loc_03a2
loc_0280:
    mov edx, dword [esi]
    mov dword [eax + HIT_BPOSX], edx
    mov edx, dword [esi + 4]
    mov dword [eax + HIT_BPOSY], edx
    mov edx, dword [esi + 8]
    mov dword [eax + HIT_BPOSZ], edx
    mov ah, byte [esi + 0x14]
    mov word [esi + 0xc], 0
    cmp ah, 0x2a
    jae short loc_02b6
    mov dl, ah
    add dl, 4
    mov byte [esi + 0x14], dl
    or byte [esi + 0xc], 2
    jmp short loc_02ba
loc_02b6:
    mov byte [esi + 0x14], 0x2a
loc_02ba:
    mov bl, byte [esi + 0x15]
    cmp bl, 0x24
    jae short loc_02cc
    mov bh, bl
    add bh, 4
    mov byte [esi + 0x15], bh
    jmp short loc_0316
loc_02cc:
    movsx edx, word [esi + 0x18]
    lea eax, [edx*4]
    add eax, edx
    mov byte [esi + 0x15], 0x24
    cmp word [eax*8 + SECTOR_LOTAG], 2
    je short loc_02f0
    movsx eax, di
    call MAKEITFALL
loc_02f0:
    cmp word [esi + 0x24], 0
    jne short loc_0316
    movsx edx, word [esi + 0x18]
    lea eax, [edx*4]
    add eax, edx
    cmp word [eax*8 + SECTOR_LOTAG], 1
    jne short loc_0316
    add dword [esi + 8], 0x2000
loc_0316:
    cmp word [esi + 0x2a], 8
    jge short loc_0346
    mov word [esi + 0x20], 0x80
    mov edx, 0x10001
    mov ax, word [ecx + 0x298]
    mov cx, word [esi + 0x2a]
    mov word [esi + 0x1c], ax
    inc ecx
    movsx eax, di
    mov word [esi + 0x2a], cx
    call SSP
    jmp short loc_0368
loc_0346:
    mov edx, 0x7ff
    mov ax, word [ecx + 0x298]
    mov ebx, dword [esi + 4]
    sub edx, eax
    mov ecx, dword [esi + 8]
    mov word [esi + 0x1c], dx
    movsx eax, di
    mov edx, dword [esi]
loc_0363:
    call SETSPRITE
loc_0368:
    movsx edx, word [esi + 0x18]
    lea eax, [edx*4]
    add eax, edx
    lea eax, [eax*8]
    test byte [eax + SECTOR_CEILINGSTAT], 1
    je short loc_038e
    movsx edx, byte [eax + SECTOR_CEILINGSHADE]
    jmp short loc_0395
loc_038e:
    movsx edx, byte [eax + SECTOR_FLOORSHADE]
loc_0395:
    movsx eax, byte [esi + 0x10]
    sub edx, eax
    sar edx, 1
    add eax, edx
    mov byte [esi + 0x10], al
loc_03a2:
    mov edi, dword [esp + 4]
    jmp near loc_0010
    db 0x8d, 0x40, 0x00    ; alignment: lea eax, [eax]
    db 0x8b, 0xc9    ; alignment: mov ecx, ecx
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov di, word [EFFECT_HEAD]
movefx_next:
    test di, di
    jl near loc_0867
    movsx ecx, di
    imul eax, ecx, 0x2c
    mov esi, SPRITE
    mov dx, word [nosplit ecx*2 + NEXTSPRITESTAT]
    add esi, eax
    mov dword [esp + 8], edx
    mov dx, word [esi + 0xe]
    cmp dx, 5
    jb near loc_085e
    jbe short loc_043c
    cmp dx, 9
    jne near loc_085e
    mov dx, word [eax + SPRITE_EXTRA]
    cmp dx, 0x42
    jne short loc_0423
    movsx edx, word [eax + SPRITE_HITAG]
    mov eax, ecx
    call SPAWN
    mov eax, ecx
    call DELETESPRITE
    jmp near loc_085e
loc_0423:
    cmp dx, 0x35
    jle near loc_085e
    mov ecx, edx
    inc ecx
    mov word [eax + SPRITE_EXTRA], cx
    jmp near loc_085e
loc_043c:
    movsx eax, word [esi + 0x28]
    mov dword [esp], eax
    lea eax, [ecx*8]
    add eax, ecx
    lea eax, [eax*8]
    sub eax, ecx
    mov ebx, dword [SOUND_TOGGLE]
    cmp ebx, dword [eax + HIT_TEMP1]
    je short loc_0471
    xor ecx, ecx
    mov dword [eax + HIT_TEMP1], ebx
    mov dword [eax + HIT_TEMP0], ecx
loc_0471:
    mov ax, word [esi + 0x26]
    cmp ax, 0x3e8
    jl near loc_054d
    cmp ax, 0x7d0
    jge near loc_054d
    movsx edx, word [SCREENPEEK]
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    movsx eax, word [nosplit eax*2 + PLAYER_SPRITE]
    imul eax, eax, 0x2c
    mov edx, esi
    add eax, SPRITE
    mov ecx, dword [esp]
    call LDIST
    mov dword [esp + 4], eax
    cmp eax, ecx
    jge short loc_04fb
    movsx edx, di
    lea eax, [edx*8]
    add eax, edx
    lea eax, [eax*8]
    sub eax, edx
    mov ebp, dword [eax + HIT_TEMP0]
    mov edx, eax
    test ebp, ebp
    jne short loc_04fb
    movsx eax, word [esi + 0x26]
    sub eax, 0x3e8
    call FX_SETREVERB
    mov dword [edx + HIT_TEMP0], 1
loc_04fb:
    mov eax, dword [esp + 4]
    cmp eax, dword [esp]
    jl near loc_085e
    movsx edx, di
    lea eax, [edx*8]
    add eax, edx
    lea eax, [eax*8]
    sub eax, edx
    mov ebx, dword [eax + HIT_TEMP0]
    mov edx, eax
    cmp ebx, 1
    jne near loc_085e
    xor eax, eax
    call FX_SETREVERB
    xor eax, eax
    xor ecx, ecx
    call FX_SETREVERBDELAY
    mov dword [edx + HIT_TEMP0], ecx
    mov edi, dword [esp + 8]
    jmp near movefx_next
loc_054d:
    cmp word [esi + 0x26], 0x3e7
    jge near loc_085e
    movsx edx, word [esi + 0x18]
    lea eax, [edx*4]
    add eax, edx
    movsx eax, word [eax*8 + SECTOR_LOTAG]
    cmp eax, 9
    jae near loc_085e
    cmp dword [AMBIENCE_TOGGLE], 0
    je near loc_085e
    movsx ecx, di
    imul eax, ecx, 0x2c
    movsx edx, word [eax + SPRITE_SECTNUM]
    lea eax, [edx*4]
    add eax, edx
    mov edx, dword [eax*8 + SECTOR_FLOORZ]
    cmp edx, dword [eax*8 + SECTOR_CEILINGZ]
    je near loc_085e
    movsx eax, word [esi + 0x26]
    test byte [eax + SOUNDM], 2
    je near loc_0772
    movsx edx, word [SCREENPEEK]
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    movsx eax, word [nosplit eax*2 + PLAYER_SPRITE]
    imul eax, eax, 0x2c
    mov edx, esi
    add eax, SPRITE
    mov ebp, dword [esp]
    call DIST
    mov dword [esp + 4], eax
    cmp eax, ebp
    jge near loc_0738
    lea eax, [ecx*8]
    add eax, ecx
    lea eax, [eax*8]
    sub eax, ecx
    cmp dword [eax + HIT_TEMP0], 0
    jne near loc_0738
    movsx eax, word [esi + 0x26]
    mov al, byte [eax + SOUNDPR]
    and eax, 0xff
    dec eax
    call FX_VOICEAVAILABLE
    test eax, eax
    je near loc_0738
    xor eax, eax
    mov ebx, dword [NUMVOICES]
    mov al, byte [NUMENVSNDS]
    cmp eax, ebx
    jne near loc_070c
    mov bx, word [EFFECT_HEAD]
loc_0654:
    test bx, bx
    jl near loc_0700
    movsx eax, di
    imul eax, eax, 0x2c
    cmp word [eax + SPRITE_PICNUM], 5
    jne near loc_06f0
    cmp bx, di
    je near loc_06f0
    movsx ecx, bx
    imul ebp, ecx, 0x2c
    cmp word [ebp + SPRITE_LOTAG], 0x3e7
    jge short loc_06f0
    lea eax, [ecx*8]
    add eax, ecx
    lea eax, [eax*8]
    sub eax, ecx
    cmp dword [eax + HIT_TEMP0], 1
    jne short loc_06f0
    movsx edx, word [SCREENPEEK]
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    movsx eax, word [nosplit eax*2 + PLAYER_SPRITE]
    imul edx, eax, 0x2c
    mov eax, SPRITE
    add edx, SPRITE
    add eax, ebp
    call DIST
    cmp eax, dword [esp + 4]
    jle short loc_06f0
    mov edx, ecx
    movsx eax, word [ebp + SPRITE_LOTAG]
    call STOPENVSOUND
    jmp short loc_0700
loc_06f0:
    movsx eax, bx
    mov bx, word [nosplit eax*2 + NEXTSPRITESTAT]
    jmp near loc_0654
loc_0700:
    movsx eax, bx
    cmp eax, -1
    je near loc_085e
loc_070c:
    movsx ecx, di
    xor eax, eax
    mov edx, ecx
    mov ax, word [esi + 0x26]
    call PLAY_SPRITE_SOUND
    lea eax, [ecx*8]
    add eax, ecx
    lea eax, [eax*8]
    sub eax, ecx
    mov dword [eax + HIT_TEMP0], 1
loc_0738:
    mov eax, dword [esp + 4]
    cmp eax, dword [esp]
    jl short loc_0772
    movsx ecx, di
    lea eax, [ecx*8]
    add eax, ecx
    lea eax, [eax*8]
    sub eax, ecx
    cmp dword [eax + HIT_TEMP0], 1
    jne short loc_0772
    xor edx, edx
    mov dword [eax + HIT_TEMP0], edx
    mov edx, ecx
    movsx eax, word [esi + 0x26]
    call STOPENVSOUND
loc_0772:
    movsx eax, word [esi + 0x26]
    test byte [eax + SOUNDM], 0x10
    je near loc_085e
    movsx edx, di
    lea eax, [edx*8]
    add eax, edx
    lea eax, [eax*8]
    sub eax, edx
    mov ebx, dword [eax + HIT_TEMP4]
    test ebx, ebx
    jle short loc_07b4
    lea ecx, [ebx - 1]
    mov dword [eax + HIT_TEMP4], ecx
    mov edi, dword [esp + 8]
    jmp near movefx_next
loc_07b4:
    mov cx, word [CONNECTHEAD]
    test cx, cx
    jge short loc_07c9
    mov edi, dword [esp + 8]
    jmp near movefx_next
loc_07c9:
    mov dx, word [MYCONNECTINDEX]
    cmp cx, dx
    jne short loc_084a
    movsx edx, dx
    mov eax, edx
    shl eax, 7
    sub eax, edx
    lea eax, [eax*4]
    sub eax, edx
    mov bx, word [esi + 0x18]
    cmp bx, word [nosplit eax*2 + PLAYER_SECTNUM]
    jne short loc_084a
    movsx eax, word [GLOBAL_RANDOM]
    movsx ebp, word [esi + 0x28]
    xor edx, edx
    inc ebp
    div ebp
    movsx eax, word [esi + 0x26]
    add edx, eax
    movsx eax, dx
    call SOUND
    movsx edx, word [GLOBAL_RANDOM]
    mov ebp, 0x410
    mov eax, edx
    sar edx, 0x1f
    idiv ebp
    mov ebp, edx
    movsx edx, di
    lea eax, [edx*8]
    add eax, edx
    lea eax, [eax*8]
    sub eax, edx
    add ebp, 0x410
    mov dword [eax + HIT_TEMP4], ebp
loc_084a:
    movsx eax, cx
    mov cx, word [nosplit eax*2 + CONNECTPOINT2]
    test cx, cx
    jge near loc_07c9
loc_085e:
    mov edi, dword [esp + 8]
    jmp near movefx_next
loc_0867:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
%endif
%if PART != 1
    db 0x8d, 0x80, 0x00, 0x00, 0x00, 0x00    ; alignment: lea eax, [eax]
    db 0x8d, 0x92, 0x00, 0x00, 0x00, 0x00    ; alignment: lea edx, [edx]
    db 0x8d, 0x40, 0x00    ; alignment: lea eax, [eax]
%endif
