; CD-audio module; Watcom calling convention and prefix ordering.
bits 32
cpu 386
org CODE_ORG
CDRomdrivecheck_:
    push ebx
    push edx
    sub esp, 0x1c
    mov edx, strict dword 0x150b
    mov word [esp + 8], ax
    xor ebx, ebx
    mov eax, strict dword 0x2f
    mov word [esp], dx
    mov word [esp + 4], bx
    mov ebx, esp
    mov edx, esp
    call int386_
    xor eax, eax
    mov ax, word [esp + 4]
    cmp eax, strict dword 0xadad
    jne cdaudio_at_0048
    cmp word [esp], 0
    je cdaudio_at_0044
    mov eax, strict dword 1
    jmp cdaudio_at_004d
cdaudio_at_0044:
    xor eax, eax
    jmp cdaudio_at_004d
cdaudio_at_0048:
    mov eax, strict dword 0xffffffff
cdaudio_at_004d:
    add esp, 0x1c
    pop edx
    pop ebx
    ret
CallDevice_:
    push ebx
    push ecx
    push edx
    mov eax, strict dword _cmd + 6
    mov ebx, strict dword 0x32
    call segread_
    xor edx, edx
    mov eax, strict dword _cmd + 46
    mov ecx, strict dword _cmd + 46
    call memset_
    mov edx, strict dword 0x1510
    movsx eax, word [_CDunit]
    xor ebx, ebx
    mov dword [_cmd + 74], edx
    mov dword [_cmd + 70], eax
    mov dword [_cmd + 66], ebx
    mov ah, 0x2f
    mov dx, word [_dossegment]
    xor ebx, ebx
    mov word [_cmd + 80], dx
    mov byte [_cmd + 22], ah
    mov edx, strict dword 0x300
    mov word [_cmd + 26], bx
    mov word [_cmd + 18], dx
    xor dl, dl
    mov eax, strict dword _cmd + 46
    mov byte [_cmd + 23], dl
    mov edx, ds
    mov ebx, strict dword _cmd + 18
    mov eax, strict dword 0x31
    mov word [_cmd + 6], dx
    mov dword [_cmd + 38], ecx
    mov ecx, strict dword _cmd + 6
    mov edx, ebx
    call int386x_
    pop edx
    pop ecx
    pop ebx
    ret
check_mscdex_:
    push ebx
    push edx
    sub esp, 0x1c
    mov edx, strict dword 0x1500
    mov eax, strict dword 0x2f
    xor ebx, ebx
    mov word [esp], dx
    mov word [esp + 4], bx
    mov ebx, esp
    mov edx, esp
    call int386_
    cmp word [esp + 4], 0
    jne cdaudio_at_0128
    xor eax, eax
    jmp near cdaudio_at_004d
cdaudio_at_0128:
    mov eax, dword [esp + 8]
    mov word [_CDunit], ax
    xor eax, eax
    mov ax, word [esp + 8]
    jmp near cdaudio_at_004d
GetCDDeviceStatus_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    mov si, word [_selectorb]
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 5
    mov edx, esi
    xor edi, edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs eax, [_cmd]
    mov byte gs:[eax], 0x1a
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs eax, [_cmd]
    mov byte gs:[eax + 0xd], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 5
    lgs eax, [_cmd]
    mov word gs:[eax + 0x14], strict word 0
    lgs eax, [_cmd]
    xor ebx, ebx
    mov dword gs:[eax + 0x16], ebx
    mov gs, esi
    mov byte gs:[ebx], 6
    call CallDevice_
    mov gs, esi
    mov eax, dword gs:[ebx + 1]
cdaudio_at_0203:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
GetAudioStatus_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    mov si, word [_selectorb]
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 0xb
    mov edx, esi
    xor edi, edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs eax, [_cmd]
    mov byte gs:[eax], 0x1a
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs eax, [_cmd]
    mov byte gs:[eax + 0xd], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 0xb
    lgs eax, [_cmd]
    mov word gs:[eax + 0x14], strict word 0
    lgs eax, [_cmd]
    xor ebx, ebx
    mov dword gs:[eax + 0x16], ebx
    mov gs, esi
    mov byte gs:[ebx], 0xf
    call CallDevice_
    mov gs, esi
    xor eax, eax
    mov ax, word gs:[ebx + 1]
    jmp near cdaudio_at_0203
GetDiskInfo_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 8
    mov ecx, strict dword 0x1a
    mov ax, word [_selectorb]
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    mov dword [esp], eax
    mov dword [esp + 4], eax
    xor al, al
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 7
    mov edx, dword [esp]
    xor edi, edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs eax, [_cmd]
    mov byte gs:[eax], 0x1a
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs eax, [_cmd]
    mov byte gs:[eax + 0xd], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 7
    lgs eax, [_cmd]
    mov word gs:[eax + 0x14], strict word 0
    lgs eax, [_cmd]
    xor ebx, ebx
    mov dword gs:[eax + 0x16], ebx
    mov gs, edx
    mov byte gs:[ebx], 0xa
    call CallDevice_
    mov gs, edx
    xor eax, eax
    mov al, byte gs:[ebx + 1]
    mov dword [_nCDLowestTrack], eax
    xor eax, eax
    mov al, byte gs:[ebx + 2]
    xor esi, esi
    mov dword [_nCDHighestTrack], eax
    cmp eax, 0x1e
    jle cdaudio_at_03c8
    mov dword [_nCDHighestTrack], strict dword 0x1e
cdaudio_at_03c8:
    mov gs, word [esp + 4]
    mov eax, dword gs:[esi + 3]
    mov dword [_total_time], eax
    lgs eax, [_cmd]
    mov ax, word gs:[eax + 3]
    and eax, strict dword 0xffff
    add esp, 8
    jmp near cdaudio_at_0203
GetTrackInfo_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    push eax
    mov ebp, edx
    mov esi, ebx
    mov ecx, strict dword 0x1a
    mov ax, word [_selectorb]
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    mov dword [esp + 4], eax
    xor al, al
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 7
    mov edx, dword [esp + 4]
    xor edi, edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs edi, [_cmd]
    mov byte gs:[edi], 0x1a
    lgs edi, [_cmd]
    mov byte gs:[edi + 1], al
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs edi, [_cmd]
    mov byte gs:[edi + 0xd], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 7
    lgs edi, [_cmd]
    mov word gs:[edi + 0x14], strict word 0
    lgs edi, [_cmd]
    xor ebx, ebx
    mov dword gs:[edi + 0x16], ebx
    mov gs, edx
    mov al, byte [esp]
    mov byte gs:[ebx], 0xb
    mov byte gs:[ebx + 1], al
    call CallDevice_
    mov gs, edx
    mov eax, dword gs:[ebx + 2]
    mov dword [byte ebp], eax
    mov al, byte gs:[ebx + 6]
    mov byte [esi], al
    lgs ebx, [_cmd]
    xor eax, eax
    mov ax, word gs:[ebx + 3]
    add esp, 8
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
SeekTrack_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 4
    mov esi, eax
    mov ax, word [_selector]
    mov ecx, strict dword 0x18
    mov dword [esp], eax
    xor edi, edi
    mov edx, dword [esp]
    xor al, al
    xor ebx, ebx
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov gs, edx
    mov byte gs:[ebx], 0x18
    mov byte gs:[ebx + 2], 0x83
    mov byte gs:[ebx + 0xd], 1
    mov word gs:[ebx + 0x12], strict word 0
    mov byte gs:[ebx + 1], al
    mov dword gs:[ebx + 0xe], edi
    mov dword gs:[ebx + 0x14], esi
    call CallDevice_
    mov gs, edx
    xor eax, eax
    mov ax, word gs:[ebx + 3]
    add esp, 4
    jmp near cdaudio_at_0203
PlayAudio_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebp, eax
    mov esi, edx
    mov ax, word [_selector]
    mov ecx, strict dword 0x16
    mov dword [esp], eax
    xor edi, edi
    mov edx, dword [esp]
    xor al, al
    xor ebx, ebx
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov gs, edx
    mov byte gs:[ebx], 0x16
    mov byte gs:[ebx + 2], 0x84
    mov byte gs:[ebx + 0xd], 1
    mov byte gs:[ebx + 1], al
    mov dword gs:[ebx + 0xe], ebp
    mov dword gs:[ebx + 0x12], esi
    call CallDevice_
    mov gs, edx
    xor eax, eax
    mov ax, word gs:[ebx + 3]
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
ResumeAudio_:
    push ecx
    push edx
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs edi, [_cmd]
    mov byte gs:[edi], 0x16
    lgs edi, [_cmd]
    mov byte gs:[edi + 1], al
    lgs edi, [_cmd]
    mov byte gs:[edi + 2], 0x88
    call CallDevice_
    lgs edi, [_cmd]
    xor eax, eax
    mov ax, word gs:[edi + 3]
    pop edi
    pop edx
    pop ecx
    ret
StopAudio_:
    push ecx
    push edx
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs eax, [_cmd]
    mov byte gs:[eax], 0xd
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 0x85
    call CallDevice_
    mov dx, word [_curtrack]
    test dx, dx
    jl cdaudio_at_067a
    mov word [_lasttrack], dx
cdaudio_at_067a:
    mov word [_curtrack], strict word 0xffff
    lgs eax, [_cmd]
    mov ax, word gs:[eax + 3]
    and eax, strict dword 0xffff
    pop edi
    pop edx
    pop ecx
    ret
Red2Sierra_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    shr ebx, 8
    mov edx, eax
    and ebx, strict dword 0xff
    shr edx, 0x10
    mov ch, bl
    and edx, strict dword 0xff
    mov cl, al
    and edx, strict dword 0xff
    mov eax, edx
    shl eax, 5
    sub eax, edx
    shl eax, 2
    add eax, edx
    shl eax, 2
    mov edx, eax
    mov ebx, eax
    xor edx, eax
    shl ebx, 3
    mov dl, ch
    add ebx, eax
    mov eax, edx
    shl eax, 2
    add eax, edx
    mov edx, eax
    shl eax, 4
    sub eax, edx
    add ebx, eax
    xor eax, eax
    mov al, cl
    add eax, ebx
    sub eax, strict dword 0x96
    pop edx
    pop ecx
    pop ebx
    ret
GetVolSize_:
    push ebx
    push ecx
    push edx
    sub esp, 0x24
    mov edx, eax
    mov ah, 0x1a
    xor bl, bl
    xor cl, cl
    mov byte [esp], ah
    mov byte [esp + 1], bl
    xor ch, ch
    mov bh, 3
    mov eax, dword [_dossegmentb]
    mov word [esp + 0x14], cx
    mov ch, 8
    mov byte [esp + 2], bh
    mov byte [esp + 0xd], bl
    mov dword [esp + 0xe], eax
    call CallDevice_
    mov ebx, strict dword 5
    mov eax, dword [esp + 0x1d]
    mov byte [esp + 0x1c], ch
    mov word [esp + 0x12], bx
    mov dword [edx], eax
    xor eax, eax
    xor ebx, ebx
    mov ax, word [esp + 3]
    mov dword [esp + 0x16], ebx
    add esp, 0x24
    pop edx
    pop ecx
    pop ebx
    ret
SetVolume_:
    push ebx
    push ecx
    push edx
    push edi
    push eax
    mov ecx, strict dword 0x1a
    mov gs, word [_selectorb]
    xor al, al
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 9
    mov edx, gs
    xor edi, edi
    xor ebx, ebx
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov byte gs:[ebx], 3
    mov byte gs:[ebx + 3], 1
    mov byte gs:[ebx + 5], 2
    mov byte gs:[ebx + 7], 3
    mov byte gs:[ebx + 1], al
    mov al, byte [esp]
    mov byte gs:[ebx + 2], al
    mov byte gs:[ebx + 4], al
    mov byte gs:[ebx + 6], al
    mov byte gs:[ebx + 8], al
    lgs ebx, [_cmd]
    mov byte gs:[ebx], 0x1a
    lgs ebx, [_cmd]
    mov byte gs:[ebx + 2], 0xc
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov ebx, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], ebx
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 9
    call CallDevice_
    lgs ebx, [_cmd]
    xor eax, eax
    mov ax, word gs:[ebx + 3]
    add esp, 4
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
GetVolume_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    mov si, word [_selectorb]
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 9
    mov edx, esi
    xor edi, edi
    xor ebx, ebx
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov gs, esi
    mov byte gs:[ebx], 4
    lgs eax, [_cmd]
    mov byte gs:[eax], 0x1a
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs eax, [_cmd]
    mov byte gs:[eax + 1], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs eax, [_cmd]
    mov word gs:[eax + 0x12], strict word 9
    call CallDevice_
    mov gs, esi
    xor eax, eax
    mov al, byte gs:[ebx + 2]
    jmp near cdaudio_at_0203
GetQChannelInfo_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, strict dword 0x1a
    mov dx, word [_cmd + 4]
    mov edi, dword [_cmd]
    xor al, al
    mov si, word [_selectorb]
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    mov ecx, strict dword 0xb
    mov edx, esi
    xor edi, edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    ; Prefix remains immediately adjacent to preserve REPNE before operand-size.
    repne
    stosw
    adc ecx, ecx
    repne stosb
    pop edi
    pop es
    lgs edi, [_cmd]
    mov byte gs:[edi], 0x1a
    lgs edi, [_cmd]
    mov byte gs:[edi + 1], al
    lgs eax, [_cmd]
    mov byte gs:[eax + 2], 3
    lgs edi, [_cmd]
    mov byte gs:[edi + 0xd], 0
    lgs eax, [_cmd]
    mov edi, dword [_dossegmentb]
    mov dword gs:[eax + 0xe], edi
    lgs edi, [_cmd]
    mov word gs:[edi + 0x12], strict word 0xb
    lgs edi, [_cmd]
    mov word gs:[edi + 0x14], strict word 0
    lgs edi, [_cmd]
    xor ebx, ebx
    mov dword gs:[edi + 0x16], ebx
    mov gs, esi
    mov byte gs:[ebx], 0xc
    call CallDevice_
    lgs ebx, [_cmd]
    xor eax, eax
    mov ax, word gs:[ebx + 3]
    jmp near cdaudio_at_0203
location_str_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    mov ecx, eax
    mov ebx, strict dword 0x4b
    xor edx, edx
    div ebx
    mov esi, edx
    lea eax, [ecx + 0x96]
    xor edx, edx
    div ebx
    mov edx, eax
    mov edi, strict dword 0x3c
    sar edx, 0x1f
    mov ebx, eax
    idiv edi
    mov ebp, strict dword 0x3c
    mov edi, eax
    mov edx, ebx
    mov eax, ebx
    sar edx, 0x1f
    idiv ebp
    push esi
    push edx
    push edi
    push ecx
    push strict dword __nullarea + 13516
    push strict dword _cmd + 96
    call sprintf_
    mov eax, strict dword _cmd + 96
    add esp, 0x18
    pop ebp
    jmp near cdaudio_at_0203
initcdaudio_:
    push ebx
    push ecx
    push edx
    push edi
    push ebp
    sub esp, 0x1c
    call check_mscdex_
    test eax, eax
    jne cdaudio_at_0a3a
    mov ebx, strict dword 1
    mov eax, strict dword 3
    mov word [_CDstatus], bx
    int 0x10
    push strict dword __nullarea + 13552
    call printf_
    add esp, 4
    xor eax, eax
    call exit_
cdaudio_at_0a33:
    xor eax, eax
    jmp near cdaudio_at_0add
cdaudio_at_0a3a:
    mov edx, strict dword 0x100
    mov ebx, strict dword 2
    mov eax, strict dword 0x31
    mov dword [esp], edx
    mov dword [esp + 4], ebx
    mov ebx, esp
    mov edx, esp
    call int386_
    mov ecx, dword [esp + 0x18]
    test ecx, ecx
    jne cdaudio_at_0a33
    mov edi, strict dword 0x100
    mov ebp, strict dword 1
    xor eax, eax
    mov ebx, esp
    mov ax, word [esp + 0xc]
    mov edx, esp
    mov dword [_selector], eax
    mov eax, dword [esp]
    mov dword [_cmd], ecx
    mov dword [_dossegment], eax
    mov ax, word [_selector]
    mov dword [esp + 4], ebp
    mov word [_cmd + 4], ax
    mov eax, strict dword 0x31
    mov dword [esp], edi
    call int386_
    mov eax, dword [esp + 0x18]
    test eax, eax
    je cdaudio_at_0ab5
    mov eax, strict dword 0xffffffff
    jmp cdaudio_at_0add
cdaudio_at_0ab5:
    mov ax, word [esp + 0xc]
    mov dword [_selectorb], eax
    mov eax, dword [esp]
    xor edx, edx
    shl eax, 0x10
    mov word [_CDunit], dx
    mov dword [_dossegmentb], eax
    call CheckCD_
    mov eax, dword [_nCDHighestTrack]
cdaudio_at_0add:
    add esp, 0x1c
    pop ebp
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
DataTrackOnCD_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 8
    xor esi, esi
    xor ecx, ecx
    jmp cdaudio_at_0b11
cdaudio_at_0af3:
    lea ebx, [esp + 4]
    mov edx, esp
    mov eax, ecx
    call GetTrackInfo_
    mov dl, byte [esp + 4]
    and dl, 0x40
    and edx, strict dword 0xff
    je cdaudio_at_0b10
    inc esi
cdaudio_at_0b10:
    inc ecx
cdaudio_at_0b11:
    mov edx, dword [_nCDHighestTrack]
    inc edx
    cmp ecx, edx
    jl cdaudio_at_0af3
    mov eax, esi
    add esp, 8
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
CheckCD_:
    push ebx
    push ecx
    push edx
    push esi
    sub esp, 0xc
    xor ah, ah
    xor edx, edx
    mov byte [esp + 4], ah
    movsx eax, word [_CDstatus]
    mov word [_ErrorCount], dx
    cmp eax, 1
    jne cdaudio_at_0b4f
    xor eax, eax
    jmp near cdaudio_at_0c3c
cdaudio_at_0b4f:
    call check_mscdex_
    test eax, eax
    jne cdaudio_at_0b66
    mov word [_CDstatus], strict word 1
    jmp near cdaudio_at_0c3c
cdaudio_at_0b66:
    call GetQChannelInfo_
    xor al, al
    and ah, 0x80
    and eax, strict dword 0xffff
    je cdaudio_at_0b80
    mov word [_CDstatus], strict word 2
cdaudio_at_0b80:
    call GetDiskInfo_
    xor al, al
    and ah, 0x80
    and eax, strict dword 0xffff
    je cdaudio_at_0ba4
    mov ecx, strict dword 2
    xor eax, eax
    mov word [_CDstatus], cx
    jmp near cdaudio_at_0c3c
cdaudio_at_0ba4:
    mov ebx, strict dword 0x80
    mov edx, strict dword 0xff
    mov eax, strict dword _lTrackStart
    call memset_
    mov esi, dword [_nCDLowestTrack]
    mov ecx, esi
    shl ecx, 2
    jmp cdaudio_at_0c01
cdaudio_at_0bc5:
    lea ebx, [esp + 8]
    mov edx, esp
    mov eax, esi
    call GetTrackInfo_
    mov eax, dword [esp]
    mov dword [ecx + _lTrackStart], eax
    mov al, byte [esp + 8]
    and al, 0x40
    and eax, strict dword 0xff
    je cdaudio_at_0bfd
    mov dl, byte [esp + 4]
    mov ebx, strict dword 0xffffffff
    inc dl
    mov dword [ecx + _lTrackStart], ebx
    mov byte [esp + 4], dl
cdaudio_at_0bfd:
    add ecx, 4
    inc esi
cdaudio_at_0c01:
    mov edx, dword [_nCDHighestTrack]
    cmp esi, edx
    jle cdaudio_at_0bc5
    mov ebx, dword [_total_time]
    mov eax, edx
    mov dword [edx*4 + _lTrackStart + 4], ebx
    movsx edx, byte [esp + 4]
    cmp edx, eax
    jne cdaudio_at_0c2e
    mov word [_CDstatus], strict word 8
    jmp cdaudio_at_0c37
cdaudio_at_0c2e:
    mov word [_CDstatus], strict word 4
cdaudio_at_0c37:
    mov eax, strict dword 1
cdaudio_at_0c3c:
    add esp, 0xc
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
StartfadeCDaudio_:
    call CDplaying_
    test eax, eax
    je cdaudio_at_0c59
    mov ax, word [_gMusicVolume]
    mov word [_nLastVolumeSet], ax
cdaudio_at_0c59:
    ret
StepFadeCDaudio_:
    push ebx
    push edx
    push esi
    call CDplaying_
    test eax, eax
    jne cdaudio_at_0c6c
cdaudio_at_0c66:
    xor eax, eax
    pop esi
    pop edx
    pop ebx
    ret
cdaudio_at_0c6c:
    movsx eax, word [_CDstatus]
    cmp eax, 4
    jne cdaudio_at_0c66
    mov dx, word [_nLastVolumeSet]
    test dx, dx
    jle cdaudio_at_0c66
    mov ebx, edx
    sub ebx, 8
    mov word [_nLastVolumeSet], bx
    test bx, bx
    jg cdaudio_at_0c9e
    xor esi, esi
    mov word [_nLastVolumeSet], si
cdaudio_at_0c9e:
    movsx eax, word [_nLastVolumeSet]
    call SetVolume_
    cmp word [_nLastVolumeSet], 0
    jne cdaudio_at_0cc5
    call StopAudio_
    movsx eax, word [_nLastVolumeSet]
    call SetVolume_
cdaudio_at_0cc5:
    mov eax, strict dword 1
    pop esi
    pop edx
    pop ebx
    ret
fadecdaudio_:
    call StartfadeCDaudio_
cdaudio_at_0cd3:
    call StepFadeCDaudio_
    test ax, ax
    je cdaudio_at_0ce9
    mov eax, strict dword 1
    call WaitTicks_
    jmp cdaudio_at_0cd3
cdaudio_at_0ce9:
    mov eax, strict dword 1
    ret
playCDtrack_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    cmp word [_nLastVolumeSet + 2], 0
    je cdaudio_at_0d0a
    mov eax, strict dword 1
    jmp near cdaudio_at_0203
cdaudio_at_0d0a:
    movsx eax, word [_CDstatus]
    cmp eax, 4
    jne cdaudio_at_0d32
    mov edx, dword [_nCDHighestTrack]
    movsx ebx, cx
    cmp ebx, edx
    jle cdaudio_at_0d39
    push edx
    push ebx
    push strict dword __nullarea + 13581
cdaudio_at_0d2a:
    call MonoOut_
    add esp, 0xc
cdaudio_at_0d32:
    xor eax, eax
    jmp near cdaudio_at_0203
cdaudio_at_0d39:
    mov esi, dword [_nCDLowestTrack]
    cmp ebx, esi
    jge cdaudio_at_0d4c
    push esi
    push ebx
    push strict dword __nullarea + 13620
    jmp cdaudio_at_0d2a
cdaudio_at_0d4c:
    call GetQChannelInfo_
    mov eax, ebx
    shl eax, 2
    mov edi, dword [eax + _lTrackStart]
    cmp edi, -1
    jne cdaudio_at_0d94
    mov bx, word [_ErrorCount]
    inc ebx
    movsx eax, bx
    mov word [_ErrorCount], bx
    cmp eax, 0xa
    jne cdaudio_at_0d81
    mov word [_CDstatus], strict word 8
cdaudio_at_0d81:
    movsx eax, cx
    push eax
    push strict dword __nullarea + 13658
    call MonoOut_
    add esp, 8
    jmp cdaudio_at_0d32
cdaudio_at_0d94:
    mov edx, dword [eax + _lTrackStart + 4]
    mov esi, edx
    shr esi, 0x10
    and esi, strict dword 0xff
    mov eax, esi
    shl eax, 4
    sub eax, esi
    mov esi, eax
    mov eax, edx
    shr eax, 8
    shl esi, 2
    and eax, strict dword 0xff
    mov ebx, edi
    lea edi, [esi + eax]
    mov esi, ebx
    shr esi, 0x10
    and esi, strict dword 0xff
    mov eax, esi
    shl eax, 4
    sub eax, esi
    mov esi, eax
    mov eax, ebx
    shr eax, 8
    shl esi, 2
    and eax, strict dword 0xff
    add eax, esi
    lea esi, [edi + 1]
    mov edi, strict dword 1
    sub esi, eax
    movsx eax, word [_gMusicVolume]
    mov word [_nLastVolumeSet + 2], di
    call setCDaudiovolume_
    xor eax, eax
    push strict dword __nullarea + 13699
    mov word [_nLastVolumeSet + 2], ax
    call MonoOut_
    add esp, 4
    mov eax, edx
    call Red2Sierra_
    mov edx, eax
    mov eax, ebx
    call Red2Sierra_
    sub edx, eax
    mov eax, ebx
    call PlayAudio_
    xor al, al
    and ah, 0x80
    and eax, strict dword 0xffff
    je cdaudio_at_0e4d
    mov edx, strict dword 2
    xor eax, eax
    mov word [_CDstatus], dx
    jmp near cdaudio_at_0203
cdaudio_at_0e4d:
    add esi, edi
    mov word [_curtrack], cx
    mov word [_nCDTrackLength], si
    movsx eax, si
    jmp near cdaudio_at_0203
CDplaying_:
    push edx
    movsx eax, word [_CDstatus]
    cmp eax, 4
    je cdaudio_at_0e76
    xor eax, eax
    pop edx
    ret
cdaudio_at_0e76:
    call GetQChannelInfo_
    mov edx, eax
    xor al, al
    and ah, 0x80
    and eax, strict dword 0xffff
    je cdaudio_at_0e92
    mov word [_CDstatus], strict word 2
cdaudio_at_0e92:
    mov eax, edx
    xor al, dl
    and ah, 2
    and eax, strict dword 0xffff
    pop edx
    ret
StopCD_:
    movsx eax, word [_CDstatus]
    cmp eax, 4
    je cdaudio_at_0eaf
    xor eax, eax
    ret
cdaudio_at_0eaf:
    call StopAudio_
    call StopAudio_
    mov eax, strict dword 1
    ret
pauseCD_:
    movsx eax, word [_CDstatus]
    cmp eax, 4
    je cdaudio_at_0ece
    xor eax, eax
    ret
cdaudio_at_0ece:
    call CDplaying_
    test eax, eax
    je cdaudio_at_0edc
    call StopAudio_
cdaudio_at_0edc:
    mov eax, strict dword 1
    ret
setCDaudiovolume_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    movsx eax, word [_CDstatus]
    cmp eax, 1
    jne cdaudio_at_0ef9
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
cdaudio_at_0ef9:
    call CDplaying_
    call GetVolume_
    mov ebx, eax
    mov ecx, eax
    movsx eax, dx
    call SetVolume_
    test bx, bx
    je cdaudio_at_0f19
    test dx, dx
    jne cdaudio_at_0f23
cdaudio_at_0f19:
    call StopAudio_
    test dx, dx
    je cdaudio_at_0f39
cdaudio_at_0f23:
    test cx, cx
    jne cdaudio_at_0f39
    movsx eax, word [_lasttrack]
    cmp eax, -1
    jle cdaudio_at_0f39
    call playCDtrack_
cdaudio_at_0f39:
    mov eax, strict dword 1
    pop edx
    pop ecx
    pop ebx
    ret
