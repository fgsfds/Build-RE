# Reconstructed bubbles.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitBubbles_:
    push edx
    xor edx, edx
    xor eax, eax
    mov word ptr [_BubbleCount], dx
    mov word ptr [_nMachineCount], dx
bubbles_at_0013:
    mov byte ptr [eax + _nBubblesFree], al
    inc eax
    {noimm8s} cmp eax, 0xc8
    jl bubbles_at_0013
    mov word ptr [_nFreeCount], ax
    pop edx
    ret
DestroyBubble_:
    push ebx
    push ecx
    push edx
    push esi
    mov ecx, eax
    movsx edx, ax
    mov ax, word ptr [edx*8 + _BubbleList + 4]
    movsx esi, ax
    imul ebx, esi, 0x2b
    mov ax, word ptr [ebx + _sprite + 37]
    dec eax
    cwde
    call DoSubRunRec_
    movsx eax, word ptr [ebx + _sprite + 31]
    call DoSubRunRec_
    movsx eax, word ptr [edx*8 + _BubbleList + 6]
    call SubRunRec_
    mov eax, esi
    call mydeletesprite_
    mov dx, word ptr [_nFreeCount]
    movsx eax, word ptr [_nFreeCount]
    inc edx
    mov byte ptr [eax + _nBubblesFree], cl
    mov word ptr [_nFreeCount], dx
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GetBubbleSprite_:
    cwde
    mov ax, word ptr [eax*8 + _BubbleList + 4]
    ret
BuildBubble_:
    push esi
    push edi
    push ebp
    sub esp, 0xc
    mov ebp, eax
    mov esi, edx
    mov edi, ebx
    {noimm8s} mov eax, 3
    call RandomSize_
    movsx ebx, ax
    mov dword ptr [esp + 8], eax
    cmp ebx, 4
    jle bubbles_at_00c2
    sub eax, 4
    mov dword ptr [esp + 8], eax
bubbles_at_00c2:
    mov dx, word ptr [_nFreeCount]
    test dx, dx
    jg bubbles_at_00d8
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp bubbles_at_023c
bubbles_at_00d8:
    mov ebx, edx
    dec ebx
    movsx eax, bx
    mov word ptr [_nFreeCount], bx
    mov al, byte ptr [eax + _nBubblesFree]
    xor ah, ah
    {noimm8s} mov edx, 0x192
    mov dword ptr [esp], eax
    movsx eax, cx
    call insertsprite_
    mov dword ptr [esp + 4], eax
    test ax, ax
    jl bubbles_at_010e
    cwde
    {noimm8s} cmp eax, 0x1000
    jl bubbles_at_0124
bubbles_at_010e:
    {noimm8s} mov ecx, 0x76
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6400
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6410
    xor eax, eax
    call __assert_
bubbles_at_0124:
    movsx ebx, word ptr [esp + 4]
    imul ebx, ebx, 0x2b
    mov dword ptr [ebx + _sprite], ebp
    mov dword ptr [ebx + _sprite + 4], esi
    xor ecx, ecx
    mov dword ptr [ebx + _sprite + 8], edi
    mov ah, 0xe0
    mov word ptr [ebx + _sprite + 12], cx
    xor dl, dl
    mov byte ptr [ebx + _sprite + 14], ah
    mov byte ptr [ebx + _sprite + 15], dl
    mov dh, 5
    mov cl, 0x28
    mov byte ptr [ebx + _sprite + 16], dh
    mov byte ptr [ebx + _sprite + 17], cl
    mov byte ptr [ebx + _sprite + 18], cl
    mov byte ptr [ebx + _sprite + 19], dl
    {noimm8s} mov esi, 1
    mov byte ptr [ebx + _sprite + 20], dl
    mov ax, word ptr [_inita]
    mov word ptr [ebx + _sprite + 21], si
    xor edi, edi
    mov word ptr [ebx + _sprite + 23], ax
    mov word ptr [ebx + _sprite + 25], di
    mov word ptr [ebx + _sprite + 27], di
    {noimm8s} mov edx, 0xfffffb50
    {noimm8s} mov ecx, 0xffffffff
    mov word ptr [ebx + _sprite + 29], dx
    call HeadRun_
    mov word ptr [ebx + _sprite + 39], cx
    add eax, esi
    mov word ptr [ebx + _sprite + 41], cx
    mov word ptr [ebx + _sprite + 37], ax
    {noimm8s} mov eax, 3
    movsx esi, word ptr [esp]
    call GrabTimeSlot_
    mov eax, dword ptr [esp + 4]
    mov edx, dword ptr [esp + 8]
    mov word ptr [esi*8 + _BubbleList + 4], ax
    mov ax, word ptr [_SeqOffsets + 30]
    mov word ptr [esi*8 + _BubbleList], di
    add eax, edx
    mov ecx, esi
    mov word ptr [esi*8 + _BubbleList + 2], ax
    mov ax, word ptr [ebx + _sprite + 37]
    {noimm8s} or esi, 0x140000
    dec eax
    mov edx, esi
    cwde
    call AddRunRec_
    mov edx, esi
    mov word ptr [ebx + _sprite + 31], ax
    movsx eax, word ptr [_NewRun]
    call AddRunRec_
    mov word ptr [ecx*8 + _BubbleList + 6], ax
    mov eax, esi
bubbles_at_023c:
    add esp, 0xc
    pop ebp
    pop edi
    pop esi
    ret
FuncBubble_:
    push ecx
    push esi
    push edi
    sub esp, 4
    mov esi, eax
    movsx edi, bx
    mov di, word ptr [edi*8 + _RunData]
    test di, di
    jl bubbles_at_0265
    movsx eax, di
    {noimm8s} cmp eax, 0xc8
    jl bubbles_at_027b
bubbles_at_0265:
    {noimm8s} mov ecx, 0xac
    {noimm8s} mov ebx, OFFSET FLAT:__nullarea + 6400
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 6435
    xor eax, eax
    call __assert_
bubbles_at_027b:
    movsx ecx, di
    shl ecx, 3
    mov ax, word ptr [ecx + _BubbleList + 4]
    mov dword ptr [esp], eax
    mov eax, esi
    {noimm8s} and eax, 0x7f0000
    mov dx, word ptr [ecx + _BubbleList + 2]
    {noimm8s} cmp eax, 0x80000
    jb bubbles_at_02c7
    {disp32} jbe bubbles_at_03db
    {noimm8s} cmp eax, 0x90000
    {disp32} jb bubbles_at_03c7
    {disp32} jbe bubbles_at_039b
    {noimm8s} cmp eax, 0xa0000
    {disp32} je bubbles_at_03db
    {disp32} jmp bubbles_at_03c7
bubbles_at_02c7:
    {noimm8s} cmp eax, 0x20000
    {disp32} jne bubbles_at_03c7
    movsx eax, word ptr [esp]
    movsx esi, dx
    movsx ebx, word ptr [ecx + _BubbleList]
    mov edx, esi
    call MoveSequence_
    mov bx, word ptr [ecx + _BubbleList]
    inc ebx
    mov dx, word ptr [esi*2 + _SeqSize]
    mov word ptr [ecx + _BubbleList], bx
    cmp bx, dx
    jl bubbles_at_030c
    xor ebx, ebx
    mov word ptr [ecx + _BubbleList], bx
bubbles_at_030c:
    movsx ecx, word ptr [esp]
    imul ecx, ecx, 0x2b
    movsx eax, word ptr [ecx + _sprite + 29]
    add dword ptr [ecx + _sprite + 8], eax
    movsx edx, word ptr [ecx + _sprite + 33]
    mov eax, edx
    shl eax, 3
    mov esi, edx
    add eax, edx
    mov ebx, dword ptr [ecx + _sprite + 8]
    cmp ebx, dword ptr [esi + eax*4 + _sector + 12]
    {disp32} jg bubbles_at_03db
    mov ax, word ptr [edx*4 + _SectAbove]
    movsx edx, word ptr [ecx + _sprite + 39]
    cmp edx, -1
    jle bubbles_at_0391
    movsx esi, ax
    cmp esi, -1
    je bubbles_at_0391
    mov eax, esi
    push 0
    shl eax, 3
    push 0x40
    add eax, esi
    push esi
    mov edx, dword ptr [esi + eax*4 + _sector + 16]
    mov ebx, dword ptr [ecx + _sprite + 4]
    push edx
    mov ecx, dword ptr [ecx + _sprite]
    {noimm8s} mov eax, 0xffffffff
    push ebx
    {noimm8s} mov edx, 0x46
    xor ebx, ebx
    call BuildAnim_
bubbles_at_0391:
    movsx eax, di
    call DestroyBubble_
    jmp bubbles_at_03db
bubbles_at_039b:
    movsx edx, dx
    movsx eax, si
    movsx ebx, word ptr [ecx + _BubbleList]
    {noimm8s} mov ecx, 1
    call PlotSequence_
    mov eax, esi
    {noimm8s} and eax, 0xffff
    imul eax, eax, 0x2b
    {noimm8s} mov word ptr [eax + _tsprite + 31], 0xffff
    jmp bubbles_at_03db
bubbles_at_03c7:
    {noimm8s} and esi, 0x7f0000
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 6467
    call DebugOut_
    add esp, 8
bubbles_at_03db:
    add esp, 4
    pop edi
    pop esi
    pop ecx
    ret
DoBubbleMachines_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    {noimm8s} mov esi, OFFSET FLAT:_Machine
    xor edi, edi
    jmp bubbles_at_0430
bubbles_at_03f0:
    mov dx, word ptr [esi]
    dec edx
    mov word ptr [esi], dx
    test dx, dx
    jg bubbles_at_042c
    movsx ebx, word ptr [esi + 4]
    xor edx, edx
    call RandomWord_
    div ebx
    movsx eax, word ptr [esi + 2]
    imul eax, eax, 0x2b
    add edx, 0x1e
    {noimm8s} add eax, OFFSET FLAT:_sprite
    mov word ptr [esi], dx
    movsx ecx, word ptr [eax + 0x21]
    mov ebx, dword ptr [eax + 8]
    mov edx, dword ptr [eax + 4]
    mov eax, dword ptr [eax]
    call BuildBubble_
bubbles_at_042c:
    inc edi
    add esi, 6
bubbles_at_0430:
    movsx eax, word ptr [_nMachineCount]
    cmp edi, eax
    jl bubbles_at_03f0
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
BuildBubbleMachine_:
    push ebx
    push edx
    mov edx, eax
    movsx eax, word ptr [_nMachineCount]
    cmp eax, 0x7d
    jl bubbles_at_0466
    movsx eax, word ptr [_levelnew]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 6494
    call bail2dos_
    add esp, 8
bubbles_at_0466:
    movsx ebx, word ptr [_nMachineCount]
    mov eax, ebx
    shl eax, 2
    sub eax, ebx
    add eax, eax
    {noimm8s} add eax, OFFSET FLAT:_Machine
    {noimm8s} mov word ptr [eax + 4], 0x4b
    mov word ptr [eax + 2], dx
    mov bx, word ptr [eax + 4]
    mov word ptr [eax], bx
    movsx eax, dx
    imul eax, eax, 0x2b
    mov bx, word ptr [_nMachineCount]
    inc ebx
    {noimm8s} mov edx, 0xffff8000
    mov word ptr [_nMachineCount], bx
    mov word ptr [eax + _sprite + 12], dx
    pop edx
    pop ebx
    ret
DoBubbles_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 0x10
    mov esi, eax
    lea eax, [esp + 0xc]
    mov ecx, esp
    lea ebx, [esp + 4]
    lea edx, [esp + 8]
    push eax
    movsx eax, si
    call WheresMyMouth_
    movsx ecx, word ptr [esp + 0xc]
    mov ebx, dword ptr [esp]
    mov edx, dword ptr [esp + 4]
    mov eax, dword ptr [esp + 8]
    call BuildBubble_
    cwde
    call GetBubbleSprite_
    cwde
    imul eax, eax, 0x2b
    mov word ptr [eax + _sprite + 39], si
    add esp, 0x10
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
