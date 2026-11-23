# Reconstructed serial.c module; original Watcom register calling convention.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
port_exist_:
    push edx
    {noimm8s} and eax, 0xffff
    mov edx, ds
    add eax, eax
    mov gs, edx
    {noimm8s} add eax, 0x3fe
    # Keep operand-size prefix before segment override; CPU operation: mov ax, word ptr gs:[eax]
    data16
    mov eax, dword ptr gs:[eax]
    pop edx
    ret
set_configuration_:
    push edx
    movsx edx, word ptr [_Open_Port]
    add edx, 3
    out dx, al
    pop edx
    ret
set_baud_:
    push ebx
    push ecx
    push edx
    mov ebx, eax
    test eax, eax
    jne serial_at_0034
    xor eax, eax
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_0034:
    {noimm8s} mov eax, 0x1c200
    mov edx, eax
    sar edx, 0x1f
    idiv ebx
    cli
    movsx edx, word ptr [_Open_Port]
    xor ecx, ecx
    add edx, 3
    mov cx, ax
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    mov ebx, eax
    or al, 0x80
    add edx, 3
    out dx, al
    mov eax, ecx
    movsx edx, word ptr [_Open_Port]
    {noimm8s} and eax, 0xff
    out dx, al
    mov eax, ecx
    movsx edx, word ptr [_Open_Port]
    sar eax, 8
    inc edx
    {noimm8s} and eax, 0xff
    out dx, al
    movsx edx, word ptr [_Open_Port]
    mov al, bl
    add edx, 3
    out dx, al
    sti
    cld
    {noimm8s} mov eax, 1
    pop edx
    pop ecx
    pop ebx
    ret
get_baud_:
    push ebx
    push ecx
    push edx
    cli
    movsx edx, word ptr [_Open_Port]
    add edx, 3
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    mov ebx, eax
    or al, 0x80
    add edx, 3
    out dx, al
    movsx edx, word ptr [_Open_Port]
    inc edx
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    mov ecx, eax
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    shl ecx, 8
    add edx, 3
    or ecx, eax
    mov al, bl
    out dx, al
    {noimm8s} mov eax, 0x1c200
    mov edx, eax
    sar edx, 0x1f
    sti
    cld
    idiv ecx
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_00f7:
    cmp al, 1
    jne serial_at_0117
    {noimm8s} mov ecx, 1
    jmp serial_at_0119
serial_at_0102:
    {noimm8s} mov ecx, 0x41
    jmp serial_at_0119
serial_at_0109:
    {noimm8s} mov ecx, 0x81
    jmp serial_at_0119
serial_at_0110:
    {noimm8s} mov ecx, 0xc1
    jmp serial_at_0119
serial_at_0117:
    xor ecx, ecx
serial_at_0119:
    movsx edx, word ptr [_Open_Port]
    mov al, 0xc1
    add edx, 2
    out dx, al
    movsx edx, word ptr [_Open_Port]
    add edx, 2
    sub eax, eax
    in al, dx
    xor ah, ah
    and al, 0xc0
    {noimm8s} and eax, 0xffff
    je serial_at_0153
    movsx edx, word ptr [_Open_Port]
    mov al, cl
    add edx, 2
    out dx, al
    xor ah, ah
    mov al, bl
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_0153:
    movsx edx, word ptr [_Open_Port]
    xor al, al
    add edx, 2
    out dx, al
    xor ah, ah
    pop edx
    pop ecx
    pop ebx
    ret
GetRegisters_:
    push edx
    movsx edx, word ptr [_Open_Port]
    add edx, 6
    sub eax, eax
    in al, dx
    {noimm8s} and eax, 0xff
    pop edx
    ret
DumpRegisters_:
    push ebx
    push edx
    movsx edx, word ptr [_Open_Port]
    add edx, 6
    sub eax, eax
    in al, dx
    mov dl, al
    cmp al, byte ptr [_bSlowPort + 2]
    je serial_at_01cf
    mov byte ptr [_bSlowPort + 2], al
    xor ebx, ebx
serial_at_019b:
    mov al, dl
    and al, 0x80
    {noimm8s} and eax, 0xff
    je serial_at_01ad
    {noimm8s} push OFFSET FLAT:__nullarea + 14092
    jmp serial_at_01b2
serial_at_01ad:
    {noimm8s} push OFFSET FLAT:__nullarea + 14094
serial_at_01b2:
    call DebugOut_
    add esp, 4
    inc ebx
    add dl, dl
    cmp ebx, 8
    jl serial_at_019b
    {noimm8s} push OFFSET FLAT:__nullarea + 14096
    call DebugOut_
    add esp, 4
serial_at_01cf:
    pop edx
    pop ebx
    ret
RaiseDTR_:
    push edx
    test ax, ax
    je serial_at_020a
    movsx edx, word ptr [_Open_Port]
    add edx, 4
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    or al, 1
    add edx, 4
    out dx, al
    movsx edx, word ptr [_Open_Port]
    add edx, 4
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    or al, 2
    jmp serial_at_023a
serial_at_020a:
    movsx edx, word ptr [_Open_Port]
    add edx, 4
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    and al, 0xfe
    add edx, 4
    out dx, al
    movsx edx, word ptr [_Open_Port]
    add edx, 4
    sub eax, eax
    in al, dx
    movsx edx, word ptr [_Open_Port]
    and al, 0xfd
serial_at_023a:
    add edx, 4
    out dx, al
    pop edx
    ret
CharsInBuffer_:
    push ebx
    push edx
    mov eax, dword ptr [_Prec_end]
    mov ax, word ptr [eax]
    movsx edx, word ptr [_ser_start]
    {noimm8s} and eax, 0xffff
    cmp eax, edx
    je serial_at_026d
    jge serial_at_0269
    {noimm8s} mov ebx, 0x400
    sub ebx, edx
    add eax, ebx
serial_at_0265:
    inc eax
    pop edx
    pop ebx
    ret
serial_at_0269:
    sub eax, edx
    jmp serial_at_0265
serial_at_026d:
    xor eax, edx
    pop edx
    pop ebx
    ret
Serial_Peek_:
    push edx
    mov eax, dword ptr [_Prec_lock]
serial_at_0278:
    cmp byte ptr [eax], 0
    jne serial_at_0278
    mov eax, dword ptr [_Prec_end]
    xor edx, edx
    mov dx, word ptr [eax]
    movsx eax, word ptr [_ser_start]
    cmp edx, eax
    je serial_at_02ae
    inc eax
    {noimm8s} cmp eax, 0x3ff
    jle serial_at_029c
    xor eax, eax
serial_at_029c:
    lgs edx, fword ptr [_Prec_buffer]
    mov al, byte ptr gs:[edx + eax]
    {noimm8s} and eax, 0xff
    pop edx
    ret
serial_at_02ae:
    xor eax, eax
    pop edx
    ret
Unread_Serial_:
    mov dword ptr [_chpush], eax
    ret
Serial_Read_:
    push ebx
    push ecx
    push edx
    push esi
    cmp dword ptr [_chpush], -1
    je serial_at_02df
    {noimm8s} mov ebx, 0xffffffff
    mov al, byte ptr [_chpush]
    mov dword ptr [_chpush], ebx
serial_at_02d5:
    {noimm8s} and eax, 0xff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_02df:
    mov eax, dword ptr [_Prec_lock]
serial_at_02e4:
    cmp byte ptr [eax], 0
    jne serial_at_02e4
    mov eax, dword ptr [_Prec_end]
    xor edx, edx
    mov dx, word ptr [eax]
    movsx eax, word ptr [_ser_start]
    cmp edx, eax
    je serial_at_034a
    mov dx, word ptr [_ser_start]
    inc edx
    movsx eax, dx
    mov word ptr [_ser_start], dx
    {noimm8s} cmp eax, 0x3ff
    jle serial_at_0320
    xor ebx, ebx
    mov word ptr [_ser_start], bx
serial_at_0320:
    movsx eax, word ptr [_ser_start]
    lgs edx, fword ptr [_Prec_buffer]
    mov cx, word ptr [_char_ready]
    mov al, byte ptr gs:[edx + eax]
    test cx, cx
    jle serial_at_02d5
    mov esi, ecx
    dec esi
    mov word ptr [_char_ready], si
    jmp serial_at_02d5
serial_at_034a:
    {noimm8s} mov eax, 0xffffffff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
SendBuff_:
    push edx
    mov eax, dword ptr [_Ptrx_lock]
    mov byte ptr [eax], 1
    movsx edx, word ptr [_Open_Port]
    mov al, 3
    inc edx
    out dx, al
    pop edx
    ret
CharToBuff_:
    push ebx
    push edx
    mov dl, al
    mov eax, dword ptr [_Ptrx_lock]
serial_at_0373:
    cmp byte ptr [eax], 0
    jne serial_at_0373
    mov eax, dword ptr [_Ptrx_size]
    mov ax, word ptr [eax]
    mov gs, word ptr [_Ptrx_buffer + 4]
    {noimm8s} and eax, 0xffff
    mov ebx, dword ptr [_Ptrx_buffer]
    mov byte ptr gs:[ebx + eax], dl
    mov eax, dword ptr [_Ptrx_size]
    inc word ptr [eax]
    mov eax, dword ptr [_Ptrx_size]
    mov ax, word ptr [eax]
    {noimm8s} and eax, 0xffff
    {noimm8s} cmp eax, 0x400
    jne serial_at_03b6
    call SendBuff_
serial_at_03b6:
    pop edx
    pop ebx
    ret
SendHack_:
    push ebx
    push edx
    mov eax, dword ptr [_Ptrx_lock]
serial_at_03c0:
    cmp byte ptr [eax], 0
    jne serial_at_03c0
    xor eax, eax
serial_at_03c7:
    cmp eax, 0x1b
    jne serial_at_03da
    lgs ebx, fword ptr [_Ptrx_buffer]
    mov byte ptr gs:[ebx + eax], 0x1c
    jmp serial_at_03e5
serial_at_03da:
    lgs edx, fword ptr [_Ptrx_buffer]
    mov byte ptr gs:[edx + eax], al
serial_at_03e5:
    inc eax
    {noimm8s} cmp eax, 0xfe
    jl serial_at_03c7
    mov eax, dword ptr [_Ptrx_size]
    {noimm8s} mov word ptr [eax], 0xfe
    mov eax, dword ptr [_Ptrx_lock]
    mov byte ptr [eax], 1
    movsx edx, word ptr [_Open_Port]
    mov al, 3
    inc edx
    out dx, al
    pop edx
    pop ebx
    ret
Serial_Write_:
    push ebx
    push edx
    mov bl, al
serial_at_0411:
    movsx edx, word ptr [_Open_Port]
    add edx, 5
    sub eax, eax
    in al, dx
    test al, 0x20
    je serial_at_0411
    cli
    movsx edx, word ptr [_Open_Port]
    mov al, bl
    out dx, al
    sti
    cld
    pop edx
    pop ebx
    ret
ClearSerialInbuf_:
    push edx
    xor edx, edx
serial_at_0435:
    call Serial_Read_
    cmp eax, -1
    jle serial_at_0445
    inc edx
    cmp edx, 0x14
    jle serial_at_0435
serial_at_0445:
    pop edx
    ret
Open_Serial_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 0x1c
    push eax
    push edx
    mov eax, dword ptr [esp + 4]
    lea ebx, [esp + 8]
    mov word ptr [_Open_Interrupt], dx
    {noimm8s} mov edx, 0x100
    mov word ptr [_Open_Port], ax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 0xc], edx
    lea edx, [esp + 8]
    call int386_
    cmp dword ptr [esp + 0x20], 0
    je serial_at_048f
serial_at_0488:
    xor eax, eax
    {disp32} jmp serial_at_0791
serial_at_048f:
    mov eax, dword ptr [esp + 0x14]
    mov edi, dword ptr [esp + 8]
    {noimm8s} mov ecx, 0x1000
    mov word ptr [_Prmhandler + 4], ds
    {noimm8s} mov esi, OFFSET FLAT:rmhandler_
    mov dx, word ptr [_Prmhandler + 4]
    mov word ptr [_lowmem_seg], ax
    {noimm8s} and edi, 0xffff
    mov ax, word ptr [_Open_Port]
    shl edi, 4
    mov word ptr [_com_port_low], ax
    xor al, al
    mov dword ptr [_Prmhandler], edi
    push es
    push edi
    mov es, edx
    mov ah, al
    shr ecx, 1
    repne
    stosw word ptr es:[edi], ax
    adc ecx, ecx
    repne stosb byte ptr es:[edi], al
    pop edi
    pop es
    {noimm8s} mov eax, 0x200
    mov dx, word ptr [_Prmhandler + 4]
    mov edi, dword ptr [_Prmhandler]
    mov ecx, cs
    {noimm8s} mov ebp, OFFSET FLAT:pmhandler_
    push ds
    push es
    push edi
    xchg ecx, eax
    mov ds, eax
    mov es, edx
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop eax
    pop es
    pop ds
    {noimm8s} mov esi, 0x204
    movsx ebx, word ptr [_REC_HEAD]
    mov eax, dword ptr [_Prmhandler]
    mov cl, byte ptr [esp]
    add ebx, eax
    mov dx, word ptr [_Prmhandler + 4]
    mov dword ptr [_Prec_end], ebx
    movsx ebx, word ptr [_REC_BUFFER]
    mov word ptr [_Prec_end + 4], ds
    lea edi, [eax + ebx]
    movsx ebx, word ptr [_REC_LOCK]
    mov word ptr [_Prec_lock + 4], ds
    add ebx, eax
    mov word ptr [_Ptrx_end + 4], ds
    mov dword ptr [_Prec_lock], ebx
    movsx ebx, word ptr [_TRX_HEAD]
    mov word ptr [_Ptrx_size + 4], ds
    add ebx, eax
    mov word ptr [_Ptrx_lock + 4], ds
    mov dword ptr [_Ptrx_end], ebx
    movsx ebx, word ptr [_TRX_TAIL]
    mov word ptr [_Prec_buffer + 4], dx
    add ebx, eax
    mov word ptr [_Ptrx_buffer + 4], dx
    mov dword ptr [_Ptrx_size], ebx
    movsx ebx, word ptr [_TRX_LOCK]
    add cl, 8
    add ebx, eax
    mov edx, dword ptr [esp + 4]
    mov dword ptr [_Ptrx_lock], ebx
    movsx ebx, word ptr [_TRX_BUFFER]
    add edx, 4
    add eax, ebx
    mov dword ptr [_Prec_buffer], edi
    mov dword ptr [_Ptrx_buffer], eax
    mov al, 8
    {noimm8s} mov edi, 0x205
    out dx, al
    mov edx, dword ptr [esp + 4]
    mov al, 1
    inc edx
    lea ebx, [esp + 8]
    out dx, al
    lea edx, [esp + 8]
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], esi
    mov byte ptr [esp + 0xc], cl
    call int386_
    mov eax, dword ptr [esp + 0x10]
    mov dword ptr [esp + 8], edi
    mov edx, cs
    movsx edi, word ptr [esp]
    mov word ptr [_Orig_pm_ISR_sel], ax
    mov eax, dword ptr [esp + 0x14]
    add edi, 8
    mov dword ptr [_Orig_pm_ISR_off], eax
    {noimm8s} mov eax, OFFSET FLAT:pmhandler_
    mov dword ptr [esp + 0xc], edi
    xor eax, eax
    lea ebx, [esp + 8]
    mov ax, dx
    lea edx, [esp + 8]
    mov dword ptr [esp + 0x10], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 0x14], ebp
    call int386_
    cmp dword ptr [esp + 0x20], 0
    je serial_at_066c
    {noimm8s} mov esi, 0x101
    xor eax, eax
    lea ebx, [esp + 8]
    mov ax, word ptr [_lowmem_seg]
    lea edx, [esp + 8]
    mov dword ptr [esp + 0x14], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], esi
    call int386_
    {disp32} jmp serial_at_0488
serial_at_066c:
    {noimm8s} mov edx, 0x600
    {noimm8s} mov eax, OFFSET FLAT:pmhandler_
    {noimm8s} mov esi, 0x100
    xor ebx, ebx
    mov dword ptr [esp + 8], edx
    shr eax, 0x10
    mov dword ptr [esp + 0x18], ebx
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, OFFSET FLAT:pmhandler_
    lea ebx, [esp + 8]
    {noimm8s} and eax, 0xffff
    lea edx, [esp + 8]
    mov dword ptr [esp + 0x10], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 0x1c], esi
    call int386_
    {noimm8s} mov eax, OFFSET FLAT:_Open_Port
    {noimm8s} mov ebp, 0x600
    shr eax, 0x10
    {noimm8s} mov edx, 2
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, OFFSET FLAT:_Open_Port
    lea ebx, [esp + 8]
    {noimm8s} and eax, 0xffff
    mov dword ptr [esp + 0x1c], edx
    mov dword ptr [esp + 0x10], eax
    xor eax, eax
    lea edx, [esp + 8]
    mov dword ptr [esp + 0x18], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], ebp
    call int386_
    {noimm8s} mov ebx, 0x200
    lea edx, [esp + 8]
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], ebx
    lea ebx, [esp + 8]
    mov byte ptr [esp + 0xc], cl
    call int386_
    mov eax, dword ptr [esp + 0x10]
    mov word ptr [_Orig_rm_ISR_seg], ax
    mov eax, dword ptr [esp + 0x14]
    {noimm8s} mov ecx, 0x201
    mov word ptr [_Orig_rm_ISR_off], ax
    mov eax, dword ptr [_Prmhandler]
    lea ebx, [esp + 8]
    mov edx, eax
    mov dword ptr [esp + 8], ecx
    shr edx, 4
    and eax, 0xf
    {noimm8s} and edx, 0xffff
    mov dword ptr [esp + 0x14], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 0x10], edx
    lea edx, [esp + 8]
    mov dword ptr [esp + 0xc], edi
    call int386_
    {noimm8s} mov edx, 0x21
    mov cl, byte ptr [esp]
    sub eax, eax
    in al, dx
    mov dl, 1
    shl dl, cl
    mov word ptr [_old_int_mask], ax
    not dl
    {noimm8s} and edx, 0xff
    cwde
    and eax, edx
    {noimm8s} mov edx, 0x21
    out dx, al
    call ClearSerialInbuf_
    {noimm8s} mov eax, 1
serial_at_0791:
    add esp, 0x24
    {disp32} jmp serial_at_0a45
Close_Serial_:
    push ebx
    push ecx
    push edx
    sub esp, 0x1c
    cmp word ptr [_bSerialPlay], 0
    je serial_at_07b0
    xor eax, eax
    call RaiseDTR_
serial_at_07b0:
    movsx edx, word ptr [_Open_Port]
    xor al, al
    add edx, 4
    out dx, al
    movsx edx, word ptr [_Open_Port]
    inc edx
    out dx, al
    {noimm8s} mov edx, 0x21
    mov al, byte ptr [_old_int_mask]
    out dx, al
    movsx eax, word ptr [_Open_Interrupt]
    add eax, 8
    mov ebx, esp
    mov dword ptr [esp + 4], eax
    xor eax, eax
    {noimm8s} mov edx, 0x205
    mov ax, word ptr [_Orig_pm_ISR_sel]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 8], eax
    mov eax, dword ptr [_Orig_pm_ISR_off]
    mov edx, esp
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, 0x31
    call int386_
    movsx eax, word ptr [_Open_Interrupt]
    add eax, 8
    mov dword ptr [esp + 4], eax
    xor eax, eax
    {noimm8s} mov ebx, 0x201
    mov ax, word ptr [_Orig_rm_ISR_seg]
    mov edx, esp
    mov dword ptr [esp + 8], eax
    xor eax, eax
    mov dword ptr [esp], ebx
    mov ax, word ptr [_Orig_rm_ISR_off]
    mov ebx, esp
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, 0x31
    {noimm8s} mov ecx, 0x101
    call int386_
    xor eax, eax
    mov ebx, esp
    mov ax, word ptr [_lowmem_seg]
    mov edx, esp
    mov dword ptr [esp + 0xc], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp], ecx
    call int386_
    add esp, 0x1c
    pop edx
    pop ecx
    pop ebx
HangUp_:
    ret
UnInitSerial_:
    call Close_Serial_
    xor eax, eax
set_fifo_:
    push ebx
    push ecx
    push edx
    mov bl, al
    cmp al, 4
    {disp32} jb serial_at_00f7
    {disp32} jbe serial_at_0102
    cmp al, 8
    {disp32} jb serial_at_0117
    {disp32} jbe serial_at_0109
    cmp al, 0xe
    {disp32} je serial_at_0110
    {disp32} jmp serial_at_0117
ModemStatusMessage_:
    push edx
    mov edx, eax
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    push edx
    push 0
    push 1
    call Query_
    add esp, 0xc
    pop edx
    ret
SendModemString_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov ebx, eax
    mov esi, edx
    mov ebp, edx
    mov edi, eax
    mov dword ptr [esp], eax
    sub ecx, ecx
    dec ecx
    xor eax, eax
    repne scasb al, byte ptr es:[edi]
    not ecx
    dec ecx
    mov edx, ecx
    jmp serial_at_08ee
serial_at_08e3:
    xor eax, eax
    mov al, byte ptr [ebx]
    dec edx
    call CharToBuff_
    inc ebx
serial_at_08ee:
    test edx, edx
    jg serial_at_08e3
    {noimm8s} mov eax, 0xd
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14098
    call CharToBuff_
    call SendBuff_
    mov eax, dword ptr [esp]
    call strcmp_
    test eax, eax
    jne serial_at_0923
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14105
    {noimm8s} mov ecx, 0xffffffff
    call ModemStatusMessage_
    jmp serial_at_0953
serial_at_0923:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14140
    mov eax, dword ptr [esp]
    call strncmp_
    test eax, eax
    jne serial_at_0947
    mov ecx, dword ptr [_totalclock]
    {noimm8s} add ecx, 0xe10
    jmp serial_at_0953
serial_at_0947:
    mov ecx, dword ptr [_totalclock]
    {noimm8s} add ecx, 0x4b0
serial_at_0953:
    mov byte ptr [esi], 0
serial_at_0956:
    cmp ecx, -1
    jle serial_at_0974
    cmp ecx, dword ptr [_totalclock]
    jge serial_at_0974
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14145
    call MessageBox_
    xor eax, eax
    {disp32} jmp serial_at_0a42
serial_at_0974:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_099e
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    call KB_FlushKeyboardQueue_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14168
    call MessageBox_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp serial_at_0a42
serial_at_099e:
    call Serial_Read_
    mov edx, eax
    cmp eax, -1
    jle serial_at_0956
    cmp eax, 0x20
    jge serial_at_09b4
    {noimm8s} mov eax, 0x2e
serial_at_09b4:
    push eax
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 14190
    call DebugOut_
    add esp, 0xc
    cmp edx, 0xa
    je serial_at_09d1
    cmp edx, 0xd
    {disp32} jne serial_at_0a4b
serial_at_09d1:
    cmp esi, ebp
    je serial_at_0956
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14214
    mov eax, ebp
    call strncmp_
    test eax, eax
    jne serial_at_09ff
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14217
serial_at_09f0:
    mov esi, ebp
    call DebugOut_
    add esp, 8
    {disp32} jmp serial_at_0956
serial_at_09ff:
    {noimm8s} mov eax, 0xf
    call WaitTicks_
    call ClearSerialInbuf_
    test ecx, ecx
    jge serial_at_0a2f
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14244
    mov eax, ebp
    call strncmp_
    test eax, eax
    je serial_at_0a2f
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14252
    jmp serial_at_09f0
serial_at_0a2f:
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14288
    call DebugOut_
    {noimm8s} mov eax, 1
    add esp, 8
serial_at_0a42:
    add esp, 4
serial_at_0a45:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
serial_at_0a4b:
    mov byte ptr [esi], dl
    inc esi
    {disp32} jmp serial_at_0953
InitSerial_:
    push ebx
    push ecx
    push edx
    push edi
    {noimm8s} sub esp, 0xc8
    movsx eax, word ptr [_nCommPort]
    mov ax, word ptr [eax*2 + _chpush + 2]
    {noimm8s} push OFFSET FLAT:__nullarea + 14314
    mov word ptr [_nCommPort], ax
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14314
    call MonoOut_
    movsx edx, word ptr [_nIRQ]
    movsx eax, word ptr [_nCommPort]
    call Open_Serial_
    test ax, ax
    jne serial_at_0aae
    {noimm8s} push OFFSET FLAT:__nullarea + 14338
    call bail2dos_
    add esp, 4
serial_at_0aae:
    movsx eax, word ptr [_nBaud]
    mov dword ptr [_baud_rate], eax
    call set_baud_
    {noimm8s} mov eax, 3
    call set_configuration_
    {noimm8s} mov eax, 0xe
    call set_fifo_
    test ax, ax
    jne serial_at_0b0c
    {noimm8s} cmp dword ptr [_baud_rate], 0x2580
    jle serial_at_0afa
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14363
    call MessageBox_
serial_at_0afa:
    {noimm8s} mov ebx, 0x2580
    mov eax, ebx
    mov dword ptr [_baud_rate], ebx
    call set_baud_
serial_at_0b0c:
    cmp word ptr [_bModemPlay], 0
    {disp32} jne serial_at_0b9c
    xor edi, edi
    {noimm8s} mov eax, 1
    mov dword ptr [_nLocalPlayer], edi
    call RaiseDTR_
    {noimm8s} mov eax, 0xa
    call WaitTicks_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14408
    call ModemStatusMessage_
    call GetRegisters_
    test al, 0x10
    je serial_at_0b58
    {noimm8s} mov dword ptr [_nLocalPlayer], 1
    {disp32} jmp serial_at_0cdf
serial_at_0b58:
    mov dword ptr [_nLocalPlayer], edi
serial_at_0b5e:
    call KB_KeyWaiting_
    test eax, eax
    je serial_at_0b8d
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    jne serial_at_0b8d
    {noimm8s} push OFFSET FLAT:__nullarea + 14442
    call DebugOut_
    add esp, 4
serial_at_0b81:
    call Close_Serial_
    xor eax, eax
    {disp32} jmp serial_at_0d47
serial_at_0b8d:
    call GetRegisters_
    test al, 0x10
    {disp32} jne serial_at_0cdf
    jmp serial_at_0b5e
serial_at_0b9c:
    {noimm8s} mov eax, 0x3c
    call WaitTicks_
    {noimm8s} mov eax, 1
    call RaiseDTR_
    {noimm8s} mov eax, 0x1e
    call WaitTicks_
    {noimm8s} mov eax, 0xd
    call Serial_Write_
    {noimm8s} mov eax, 0x1e
    call WaitTicks_
    call ClearSerialInbuf_
    {noimm8s} push OFFSET FLAT:__nullarea + 14478
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14501
    mov edx, esp
    call ModemStatusMessage_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14523
    xor ecx, ecx
    call SendModemString_
    test eax, eax
    jle serial_at_0b81
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14527
    mov eax, esp
    call strcmp_
    test eax, eax
    {disp32} jne serial_at_0b81
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    test eax, eax
    je serial_at_0c43
    cmp byte ptr [_init_string], 0
    je serial_at_0c43
    {noimm8s} push OFFSET FLAT:__nullarea + 14530
    call DebugOut_
    add esp, 4
    mov edx, esp
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    call SendModemString_
    test eax, eax
    {disp32} jle serial_at_0b81
serial_at_0c43:
    movsx eax, word ptr [_nConnectType]
    mov dword ptr [_nLocalPlayer], eax
    test eax, eax
    jne serial_at_0ccb
    {noimm8s} push OFFSET FLAT:_szPhoneNumber
    {noimm8s} push OFFSET FLAT:__nullarea + 14554
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    mov eax, esp
    call ModemStatusMessage_
    mov eax, esp
    push eax
    call DebugOut_
    add esp, 4
    {noimm8s} push OFFSET FLAT:_szPhoneNumber
    {noimm8s} push OFFSET FLAT:__nullarea + 14568
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    mov edx, esp
    mov eax, esp
    call SendModemString_
    test eax, eax
    {disp32} je serial_at_0b81
    {disp32} jl serial_at_0b81
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14244
    mov eax, esp
    call strncmp_
    test eax, eax
    je serial_at_0cdf
    mov eax, esp
    call MessageBox_
    {disp32} jmp serial_at_0b81
serial_at_0ccb:
    mov edx, esp
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14098
    call SendModemString_
    test eax, eax
    {disp32} jle serial_at_0b81
serial_at_0cdf:
    {noimm8s} mov eax, 0xa
    call WaitTicks_
    call Serial_Read_
    cmp eax, -1
    jle serial_at_0cfc
    call ClearSerialInbuf_
    xor ecx, ecx
    jmp serial_at_0cfd
serial_at_0cfc:
    inc ecx
serial_at_0cfd:
    cmp ecx, 5
    jl serial_at_0cdf
    {noimm8s} mov eax, 0x1e
    call WaitTicks_
    mov edx, dword ptr [_nLocalPlayer]
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 14575
    call DebugOut_
    add esp, 8
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14618
    mov edx, dword ptr [_nLocalPlayer]
    call MonoOut_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14661
    xor ebx, ebx
    call ModemStatusMessage_
    {noimm8s} mov eax, 1
    mov dword ptr [_nNetMoves], ebx
serial_at_0d47:
    {noimm8s} add esp, 0xc8
    pop edi
    pop edx
    pop ecx
    pop ebx
    ret
PopPacket_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    sub esp, 8
    mov bx, word ptr [_nPacketShift]
    xor bh, bh
    and bl, 7
    mov dword ptr [esp + 4], ebx
    {noimm8s} mov ebx, 8
    mov ecx, dword ptr [esp + 4]
    sub ebx, ecx
    mov dword ptr [esp], ebx
    mov ebx, dword ptr [_nPacketShift]
    {noimm8s} mov ecx, 9
    sar ebx, 3
    sub ecx, ebx
    xor esi, esi
    mov ebx, ecx
    mov ecx, dword ptr [_nPacketShift]
    xor edx, edx
    add ecx, eax
    movsx edi, word ptr [esp]
    mov dword ptr [_nPacketShift], ecx
    cmp eax, edi
    jl serial_at_0dc1
    mov edx, dword ptr [esp]
    movsx ecx, bx
    sub eax, edi
    dec ebx
    movzx esi, byte ptr [ecx + _packet]
    xor edi, edi
    movsx ecx, word ptr [esp + 4]
    mov dword ptr [esp + 4], edi
    sar esi, cl
serial_at_0dc1:
    cmp eax, 8
    jl serial_at_0de0
    movsx ecx, bx
    sub eax, 8
    movzx edi, byte ptr [ecx + _packet]
    movsx ecx, dx
    dec ebx
    shl edi, cl
    add edx, 8
    or esi, edi
    jmp serial_at_0dc1
serial_at_0de0:
    test eax, eax
    je serial_at_0e0d
    movsx ecx, bx
    xor ebx, ebx
    mov bl, byte ptr [ecx + _packet]
    movsx ecx, word ptr [esp + 4]
    {noimm8s} mov edi, 1
    sar ebx, cl
    mov cl, al
    shl edi, cl
    lea ecx, [edi - 1]
    and ebx, ecx
    movsx ecx, dx
    shl ebx, cl
    add edx, eax
    or esi, ebx
serial_at_0e0d:
    {noimm8s} mov ebx, 0x20
    movsx eax, dx
    sub ebx, eax
    mov cl, bl
    mov eax, esi
    shl eax, cl
    sar eax, cl
    add esp, 8
    {disp32} jmp serial_at_0f8d
PushPacket_:
    push ebx
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov bx, word ptr [_nPacketShift]
    xor bh, bh
    and bl, 7
    {noimm8s} mov edi, 8
    mov word ptr [esp], bx
    sub edi, ebx
    mov ebx, dword ptr [_nPacketShift]
    {noimm8s} mov ecx, 9
    sar ebx, 3
    sub ecx, ebx
    mov ebx, ecx
    mov ecx, dword ptr [_nPacketShift]
    add ecx, edx
    movsx ebp, di
    mov dword ptr [_nPacketShift], ecx
    cmp edx, ebp
    jl serial_at_0e8d
    mov cl, byte ptr [esp]
    mov ch, al
    shl ch, cl
    movsx esi, bx
    mov cl, ch
    or byte ptr [esi + _packet], cl
    movsx ecx, di
    sub edx, ebp
    sar eax, cl
    xor ecx, ecx
    dec ebx
    mov word ptr [esp], cx
serial_at_0e8d:
    cmp edx, 8
    jl serial_at_0ea4
    movsx esi, bx
    sub edx, 8
    dec ebx
    mov byte ptr [esi + _packet], al
    sar eax, 8
    jmp serial_at_0e8d
serial_at_0ea4:
    test edx, edx
    {disp32} je serial_at_0a42
    mov cl, byte ptr [esp]
    movsx esi, bx
    shl al, cl
    mov ah, byte ptr [esi + _packet]
    or ah, al
    add cl, dl
    mov al, 1
    shl al, cl
    dec al
    mov dl, ah
    and dl, al
    mov byte ptr [esi + _packet], dl
    {disp32} jmp serial_at_0a42
ResetPacket_:
    push ebx
    push edx
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov eax, OFFSET FLAT:_packet
    xor edx, edx
    call memset_
    xor edx, edx
    mov dword ptr [_nPacketShift], edx
    pop edx
    pop ebx
    ret
PacketTest_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 0x3c
    xor edi, edi
    xor ebp, ebp
serial_at_0efe:
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 14684
    {noimm8s} mov ecx, 1
    call printf_
    add esp, 8
    {noimm8s} mov ebx, 4
    inc edi
    call ResetPacket_
serial_at_0f1c:
    movsx eax, cx
    call RandomSize_
    mov dword ptr [esp + ebx], eax
    call RandomBit_
    test eax, eax
    je serial_at_0f38
    mov eax, dword ptr [esp + ebx]
    neg eax
    mov dword ptr [esp + ebx], eax
serial_at_0f38:
    lea esi, [ecx + 1]
    mov eax, dword ptr [esp + ebx]
    mov edx, esi
    add ebx, 4
    call PushPacket_
    mov ecx, esi
    cmp esi, 0xa
    jle serial_at_0f1c
    {noimm8s} mov ecx, 1
    {noimm8s} mov ebx, 4
    mov dword ptr [_nPacketShift], ebp
serial_at_0f5f:
    lea eax, [ecx + 1]
    call PopPacket_
    cmp eax, dword ptr [esp + ebx]
    je serial_at_0f73
    mov eax, ebp
    call exit_
serial_at_0f73:
    inc ecx
    add ebx, 4
    cmp ecx, 0xa
    jl serial_at_0f5f
    call kbhit_
    test eax, eax
    {disp32} je serial_at_0efe
    add esp, 0x3c
serial_at_0f8c:
    pop ebp
serial_at_0f8d:
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
TweakChecksum_:
    push edx
    xor edx, edx
    mov dl, al
    {noimm8s} cmp edx, 0xff
    jne serial_at_0fa4
    dec al
    pop edx
    ret
serial_at_0fa4:
    cmp edx, 2
    jge serial_at_0fab
    add al, 2
serial_at_0fab:
    pop edx
    ret
    {disp8} lea eax, [eax]
serial_dispatch_0fb0:
    .long serial_at_1036
serial_dispatch_0fb4:
    .long serial_at_0feb
serial_dispatch_0fb8:
    .long serial_at_11c3
serial_dispatch_0fbc:
    .long serial_at_11d4
SendSerialMove_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov edx, eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14701
    call DebugOut_
    add esp, 4
    cmp dx, 3
    {disp32} ja serial_at_11ef
    xor eax, eax
    mov ax, dx
    jmp dword ptr cs:[eax*4 + serial_dispatch_0fb0]
serial_at_0feb:
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 0xff
    {noimm8s} mov eax, OFFSET FLAT:_packet
    call memset_
    mov dx, word ptr [_nComPorts + 8]
    inc edx
    movsx eax, dx
    mov word ptr [_nComPorts + 8], dx
    cmp eax, 0x32
    {disp32} jle serial_at_11ef
    cmp dword ptr [_nLocalPlayer], 0
    sete al
    xor ah, ah
    cwde
    call LogoffPlayer_
    call AbortNetworkPlay_
    {disp32} jmp serial_at_11ef
serial_at_1036:
    xor ebx, ebx
    mov word ptr [_nComPorts + 8], bx
    call ResetPacket_
    cmp dword ptr [_nNetMoves], 0
    jne serial_at_1092
    mov ecx, dword ptr [_nNetTime]
    push ecx
    movsx eax, word ptr [_levelnew]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14728
    {noimm8s} mov edx, 9
    call DebugOut_
    add esp, 0xc
    movsx eax, word ptr [_levelnew]
    call PushPacket_
    mov eax, dword ptr [_nNetTime]
    mov edx, eax
    {noimm8s} mov ebx, 0x708
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edx, 9
    jmp serial_at_10c3
serial_at_1092:
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov eax, dword ptr [eax + _sPlayerInput]
    {noimm8s} mov edx, 9
    sar eax, 0xe
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov eax, dword ptr [eax + _sPlayerInput + 4]
    {noimm8s} mov edx, 9
    sar eax, 0xe
serial_at_10c3:
    call PushPacket_
    mov eax, dword ptr [_nNetMoves]
    {noimm8s} mov edx, 2
    and eax, 3
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    {noimm8s} mov edx, 5
    movsx eax, word ptr [eax + _sPlayerInput + 8]
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov ax, word ptr [eax + _sPlayerInput + 10]
    {noimm8s} mov edx, 0x10
    {noimm8s} and eax, 0xffff
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    {noimm8s} mov edx, 0xc
    movsx eax, word ptr [eax + _sPlayerInput + 12]
    call PushPacket_
    mov edx, dword ptr [_nLocalPlayer]
    shl edx, 5
    mov dl, byte ptr [edx + _sPlayerInput + 14]
    {noimm8s} and edx, 0xff
    mov eax, edx
    sar edx, 0x1f
    shl edx, 2
    {load} sbb eax, edx
    sar eax, 2
    {noimm8s} mov edx, 6
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    movsx eax, byte ptr [eax + _sPlayerInput + 15]
    {noimm8s} mov edx, 3
    inc eax
    call PushPacket_
    xor eax, eax
    {noimm8s} mov edx, 8
    mov al, byte ptr [_randval]
    call PushPacket_
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, OFFSET FLAT:_packet + 1
    call GetChecksum_
    xor ah, ah
    {noimm8s} mov ecx, 0xa
    mov edx, eax
    xor eax, eax
    {noimm8s} mov esi, OFFSET FLAT:_packet
    mov al, dl
    {noimm8s} mov edi, OFFSET FLAT:_lastpacket
    call TweakChecksum_
    mov byte ptr [_packet], al
serial_at_11b1:
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    jmp serial_at_11ef
serial_at_11c3:
    {noimm8s} mov ecx, 0xa
    {noimm8s} mov esi, OFFSET FLAT:_lastpacket
    {noimm8s} mov edi, OFFSET FLAT:_packet
    jmp serial_at_11b1
serial_at_11d4:
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 0xfe
    {noimm8s} mov eax, OFFSET FLAT:_packet
    call memset_
    mov byte ptr [_packet], 0xff
serial_at_11ef:
    {noimm8s} mov edx, OFFSET FLAT:_packet
    xor ebx, ebx
serial_at_11f6:
    xor eax, eax
    mov al, byte ptr [edx]
    inc ebx
    call CharToBuff_
    inc edx
    cmp ebx, 0xa
    jb serial_at_11f6
    call SendBuff_
    mov eax, dword ptr [_totalclock]
    push eax
    mov esi, dword ptr [_nNetMoves]
    push esi
    {noimm8s} push OFFSET FLAT:__nullarea + 14765
    call DebugOut_
    add esp, 0xc
    {noimm8s} mov edx, 0xa
    {noimm8s} mov eax, OFFSET FLAT:_packet
    call DumpHexData_
    {noimm8s} mov eax, 4
    {disp32} jmp serial_at_0f8d
GetSerialMove_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14785
    call DebugOut_
    mov edx, dword ptr [_nLocalPlayer]
    add esp, 4
    test edx, edx
    sete al
    {noimm8s} and eax, 0xff
    {noimm8s} mov ebx, 0x20
    shl eax, 5
    xor edx, edx
    {noimm8s} add eax, OFFSET FLAT:_sPlayerInput
    xor ecx, ecx
    call memset_
    {noimm8s} mov ebx, OFFSET FLAT:_packet
    call ResetPacket_
    mov esi, dword ptr [_totalclock]
    add esi, 0x3c
serial_at_128a:
    cmp byte ptr [_KB_KeyDown + 44], 0
    je serial_at_12b1
    cmp byte ptr [_KB_KeyDown + 56], 0
    je serial_at_12b1
    xor dh, dh
    {noimm8s} push OFFSET FLAT:__nullarea + 14805
    mov byte ptr [_KB_KeyDown + 44], dh
    call bail2dos_
    add esp, 4
serial_at_12b1:
    call Serial_Read_
    mov edx, eax
    cmp eax, -1
    {disp32} jne serial_at_1333
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_1307
    cmp dword ptr [_nNetMoves], 0
    je serial_at_12df
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_1307
serial_at_12df:
    movsx eax, dl
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14815
    call DebugOut_
    add esp, 8
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    call AbortNetworkPlay_
    {noimm8s} mov ebx, 0xffffffff
    {disp32} jmp serial_at_16e3
serial_at_1307:
    cmp esi, dword ptr [_totalclock]
    {disp32} jge serial_at_128a
    movsx eax, dl
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14842
    call DebugOut_
    add esp, 8
    {noimm8s} mov ebx, 1
    call DoTimeoutQuery_
    {disp32} jmp serial_at_16e3
serial_at_1333:
    cmp byte ptr [_KB_KeyDown + 45], 0
    je serial_at_1359
    cmp byte ptr [_KB_KeyDown + 56], 0
    je serial_at_1359
    xor al, al
    {noimm8s} push OFFSET FLAT:__nullarea + 14866
    mov byte ptr [_KB_KeyDown + 45], al
    call bail2dos_
    add esp, 4
serial_at_1359:
    mov esi, dword ptr [_totalclock]
    add esi, 0x3c
    test ecx, ecx
    jne serial_at_1377
    test edx, edx
    {disp32} je serial_at_128a
    cmp edx, 1
    {disp32} je serial_at_128a
serial_at_1377:
    inc ecx
    mov byte ptr [ebx], dl
    inc ebx
    cmp ecx, 0xa
    {disp32} jb serial_at_128a
    mov al, byte ptr [_packet]
    movzx si, al
    {noimm8s} mov eax, 9
    call PopPacket_
    mov edx, eax
    mov ebx, dword ptr [_nLocalPlayer]
    shl edx, 0xe
    test ebx, ebx
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput], edx
    {noimm8s} mov eax, 9
    call PopPacket_
    mov edx, eax
    mov ecx, dword ptr [_nLocalPlayer]
    shl edx, 0xe
    test ecx, ecx
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput + 4], edx
    {noimm8s} mov eax, 2
    call PopPacket_
    mov edx, eax
    mov edi, dword ptr [_nLocalPlayer]
    and edx, 3
    test edi, edi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput + 16], edx
    {noimm8s} mov eax, 5
    call PopPacket_
    mov ebp, dword ptr [_nLocalPlayer]
    mov edx, eax
    test ebp, ebp
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov word ptr [eax + _sPlayerInput + 8], dx
    {noimm8s} mov eax, 0x10
    call PopPacket_
    mov ebx, dword ptr [_nLocalPlayer]
    mov edx, eax
    test ebx, ebx
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov word ptr [eax + _sPlayerInput + 10], dx
    {noimm8s} mov eax, 0xc
    call PopPacket_
    cmp dword ptr [_nLocalPlayer], 0
    sete dl
    {noimm8s} and edx, 0xff
    shl edx, 5
    mov word ptr [edx + _sPlayerInput + 12], ax
    {noimm8s} mov eax, 6
    call PopPacket_
    mov dl, al
    mov edi, dword ptr [_nLocalPlayer]
    shl dl, 2
    test edi, edi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 14], dl
    {noimm8s} mov eax, 3
    call PopPacket_
    mov dl, al
    mov ebp, dword ptr [_nLocalPlayer]
    dec dl
    test ebp, ebp
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 15], dl
    {noimm8s} mov eax, 8
    call PopPacket_
    mov ecx, eax
    mov eax, dword ptr [_totalclock]
    push eax
    mov eax, dword ptr [_nNetMoves]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14874
    {noimm8s} mov edx, 0xa
    xor edi, edi
    call DebugOut_
    add esp, 0xc
    {noimm8s} mov eax, OFFSET FLAT:_packet
    mov di, si
    call DumpHexData_
    {noimm8s} cmp edi, 0xff
    {disp32} jne serial_at_1598
    {noimm8s} mov edx, OFFSET FLAT:_packet
    xor ecx, ecx
    xor esi, esi
    xor ebx, ebx
serial_at_1514:
    xor eax, eax
    mov al, byte ptr [edx]
    {noimm8s} cmp eax, 0xff
    jne serial_at_1522
    inc ecx
    jmp serial_at_152a
serial_at_1522:
    {noimm8s} cmp eax, 0xfe
    jne serial_at_152a
    inc esi
serial_at_152a:
    inc ebx
    inc edx
    cmp ebx, 0xa
    jb serial_at_1514
    movsx eax, cx
    cmp eax, 5
    jbe serial_at_1540
    xor ebx, ebx
    {disp32} jmp serial_at_16e3
serial_at_1540:
    movsx eax, si
    cmp eax, 5
    jbe serial_at_1572
    {noimm8s} push OFFSET FLAT:__nullarea + 14894
    call DebugOut_
    mov edx, dword ptr [_nLocalPlayer]
    add esp, 4
    test edx, edx
    sete al
    xor ah, ah
    cwde
    {noimm8s} mov ebx, 0xffffffff
    call LogoffPlayer_
    {disp32} jmp serial_at_16e3
serial_at_1572:
    {noimm8s} push OFFSET FLAT:__nullarea + 14908
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, 4
serial_at_1584:
    {noimm8s} mov ebx, 2
    call WaitTicks_
    call ClearSerialInbuf_
    {disp32} jmp serial_at_16e3
serial_at_1598:
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, OFFSET FLAT:_packet + 1
    call GetChecksum_
    xor ah, ah
    mov ebx, eax
    xor eax, eax
    mov al, bl
    call TweakChecksum_
    mov bl, al
    cmp bx, si
    je serial_at_15d6
    xor eax, eax
    mov ax, bx
    push eax
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 14932
    call DebugOut_
    add esp, 0xc
    {noimm8s} mov eax, 3
    jmp serial_at_1584
serial_at_15d6:
    cmp dword ptr [_nLocalPlayer], 0
    sete al
    xor edx, edx
    mov dl, al
    mov eax, dword ptr [_nNetMoves]
    shl edx, 5
    and eax, 3
    cmp eax, dword ptr [edx + _sPlayerInput + 16]
    je serial_at_1629
    cmp dword ptr [_nLocalPlayer], 0
    sete dl
    {noimm8s} and edx, 0xff
    shl edx, 5
    mov esi, dword ptr [edx + _sPlayerInput + 16]
    push esi
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 14984
    {noimm8s} mov ebx, 3
    call DebugOut_
    add esp, 0xc
    {disp32} jmp serial_at_16e3
serial_at_1629:
    cmp cl, byte ptr [_randval]
    je serial_at_164b
    xor eax, eax
    mov al, cl
    push eax
    xor eax, eax
    mov al, byte ptr [_randval]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15021
    call bail2dos_
    add esp, 0xc
serial_at_164b:
    {noimm8s} push OFFSET FLAT:__nullarea + 15085
    call DebugOut_
    mov ecx, dword ptr [_nNetMoves]
    add esp, 4
    test ecx, ecx
    {disp32} jne serial_at_16de
    mov esi, dword ptr [_nLocalPlayer]
    test esi, esi
    je serial_at_16de
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov eax, dword ptr [eax + _sPlayerInput]
    sar eax, 0xe
    mov word ptr [_levelnew], ax
    test esi, esi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov edx, dword ptr [eax + _sPlayerInput + 4]
    sar edx, 0xe
    mov eax, edx
    shl eax, 3
    sub eax, edx
    shl eax, 5
    add eax, edx
    shl eax, 3
    mov dword ptr [_nNetTime], eax
    test eax, eax
    jne serial_at_16c2
    {noimm8s} mov dword ptr [_nNetTime], 0xffffffff
serial_at_16c2:
    mov ebx, dword ptr [_nNetTime]
    push ebx
    movsx eax, word ptr [_levelnew]
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15092
    call DebugOut_
    add esp, 0xc
serial_at_16de:
    {noimm8s} mov ebx, 4
serial_at_16e3:
    mov eax, ebx
    {disp32} jmp serial_at_0f8c
IncreaseFeebCount_:
    push edx
    mov dx, word ptr [_feebpackets]
    inc edx
    movsx eax, dx
    mov word ptr [_feebpackets], dx
    cmp eax, 5
    jne serial_at_1707
    call DoTimeoutQuery_
serial_at_1707:
    pop edx
    ret
UpdateSerialInputs_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je serial_at_0f8d
    xor edx, edx
    {noimm8s} mov esi, 0x78
    mov word ptr [_feebpackets], dx
    call RandomByte_
    mov byte ptr [_randval], al
    {noimm8s} and eax, 0xff
    push eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15132
    call DebugOut_
    add esp, 8
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_1776
    cmp dword ptr [_nNetMoves], 0
    je serial_at_1764
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_1776
serial_at_1764:
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
serial_at_176c:
    call AbortNetworkPlay_
    {disp32} jmp serial_at_0f8d
serial_at_1776:
    mov ecx, dword ptr [_totalclock]
    mov edi, dword ptr [_nLocalPlayer]
    add ecx, esi
    test edi, edi
    {disp32} je serial_at_1879
serial_at_178c:
    call Serial_Read_
    mov edx, eax
    cmp eax, -1
    jne serial_at_17f2
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_17c0
    cmp dword ptr [_nNetMoves], 0
    je serial_at_17b6
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_17c0
serial_at_17b6:
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    jmp serial_at_176c
serial_at_17c0:
    cmp ecx, dword ptr [_totalclock]
    jge serial_at_17f2
    mov ecx, dword ptr [_totalclock]
    inc word ptr [_feebpackets]
    mov edi, dword ptr [_nNetMoves]
    add ecx, esi
    test edi, edi
    je serial_at_17ed
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jne serial_at_17f2
serial_at_17ed:
    call DoTimeoutQuery_
serial_at_17f2:
    cmp edx, -1
    je serial_at_178c
    mov eax, dword ptr [_nNetMoves]
    and edx, 1
    and eax, 1
    cmp edx, eax
    je serial_at_1827
    {noimm8s} push OFFSET FLAT:__nullarea + 15180
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, 2
    call SendSerialMove_
    call IncreaseFeebCount_
    {disp32} jmp serial_at_178c
serial_at_1827:
    xor eax, eax
    call SendSerialMove_
    cmp ebx, -1
    jne serial_at_183d
serial_at_1833:
    {noimm8s} push OFFSET FLAT:__nullarea + 15226
    {disp32} jmp serial_at_1966
serial_at_183d:
    call GetSerialMove_
    {noimm8s} push OFFSET FLAT:__nullarea + 15241
    mov edx, eax
    mov ebx, eax
    call DebugOut_
    add esp, 4
    test edx, edx
    jl serial_at_1833
    cmp edx, 4
    je serial_at_1866
    {noimm8s} mov eax, 1
    call SendSerialMove_
serial_at_1866:
    call IncreaseFeebCount_
    cmp ebx, 4
    {disp32} jne serial_at_178c
    {disp32} jmp serial_at_1956
serial_at_1879:
    mov eax, dword ptr [_nNetMoves]
    and eax, 1
    call CharToBuff_
    call SendBuff_
    call Serial_Read_
    mov edx, eax
    cmp eax, -1
    je serial_at_189e
    call Unread_Serial_
    jmp serial_at_18ed
serial_at_189e:
    cmp ecx, dword ptr [_totalclock]
    jge serial_at_18c6
    mov ax, word ptr [_feebpackets]
    inc eax
    mov word ptr [_feebpackets], ax
    cwde
    cmp eax, 2
    jne serial_at_18be
    call DoTimeoutQuery_
serial_at_18be:
    mov ecx, dword ptr [_totalclock]
    add ecx, esi
serial_at_18c6:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_18e8
    movsx eax, word ptr [_feebpackets]
    cmp eax, 2
    jl serial_at_18e8
    xor bh, bh
    mov byte ptr [_KB_KeyDown + 1], bh
    {disp32} jmp serial_at_176c
serial_at_18e8:
    cmp edx, -1
    je serial_at_1879
serial_at_18ed:
    xor eax, eax
    call SendSerialMove_
    call GetSerialMove_
    {noimm8s} push OFFSET FLAT:__nullarea + 15241
    mov ebx, eax
    mov edx, eax
    call DebugOut_
    add esp, 4
    cmp ebx, -1
    {disp32} je serial_at_1833
    mov bx, word ptr [_feebpackets]
    inc ebx
    movsx eax, bx
    mov word ptr [_feebpackets], bx
    cmp eax, 3
    jne serial_at_192f
    call DoTimeoutQuery_
serial_at_192f:
    cmp edx, 1
    {disp32} je serial_at_1879
    test edx, edx
    jne serial_at_1948
    {noimm8s} mov eax, 2
    call SendSerialMove_
    jmp serial_at_1951
serial_at_1948:
    cmp edx, 4
    {disp32} jne serial_at_1879
serial_at_1951:
    cmp edx, 4
    jne serial_at_18ed
serial_at_1956:
    mov eax, dword ptr [_nNetMoves]
    inc eax
    {noimm8s} push OFFSET FLAT:__nullarea + 15265
    mov dword ptr [_nNetMoves], eax
serial_at_1966:
    call DebugOut_
    add esp, 4
    {disp32} jmp serial_at_0f8d
WriteSerialSettings_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    {noimm8s} mov ebx, 0x19
    {noimm8s} mov edx, 1
    mov ecx, eax
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    call fwrite_
    {noimm8s} mov ebx, 0x19
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_szPhoneNumber
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_Open_Port
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_Open_Interrupt
    mov ecx, esi
    call fwrite_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_bSlowPort
    mov ecx, esi
    call fread_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
InitSerialSettings_:
    push ebx
    push ecx
    push edx
    {noimm8s} mov ebx, 0x19
    {noimm8s} mov eax, OFFSET FLAT:_szPhoneNumber
    xor edx, edx
    call memset_
    {noimm8s} mov ebx, 0x19
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    xor edx, edx
    {noimm8s} mov ecx, 1
    call memset_
    {noimm8s} mov edx, 0x2f8
    {noimm8s} mov ebx, 3
    mov word ptr [_bSlowPort], cx
    mov word ptr [_Open_Port], dx
    mov word ptr [_Open_Interrupt], bx
    pop edx
    pop ecx
    pop ebx
    ret
ReadSerialSettings_:
    push ebx
    push ecx
    push edx
    push esi
    mov esi, eax
    call InitSerialSettings_
    {noimm8s} mov ebx, 0x19
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    mov ecx, esi
    call fread_
    cmp eax, 0x19
    je serial_at_1a6c
    xor ah, ah
    mov byte ptr [_init_string], ah
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_1a6c:
    {noimm8s} mov edx, 1
    mov ecx, esi
    mov ebx, eax
    {noimm8s} mov eax, OFFSET FLAT:_szPhoneNumber
    call fread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_Open_Port
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_Open_Interrupt
    mov ecx, esi
    call fread_
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, 1
    {noimm8s} mov eax, OFFSET FLAT:_bSlowPort
    mov ecx, esi
    call fread_
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
