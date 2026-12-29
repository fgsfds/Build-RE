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
set_fifo_:
    push ebx
    push ecx
    push edx
    mov bl, al
    cmp al, 4
    jb serial_at_010e
    jbe serial_at_0119
    cmp al, 8
    jb serial_at_012e
    jbe serial_at_0120
    cmp al, 0xe
    je serial_at_0127
    jmp serial_at_012e
serial_at_010e:
    cmp al, 1
    jne serial_at_012e
    {noimm8s} mov ecx, 1
    jmp serial_at_0130
serial_at_0119:
    {noimm8s} mov ecx, 0x41
    jmp serial_at_0130
serial_at_0120:
    {noimm8s} mov ecx, 0x81
    jmp serial_at_0130
serial_at_0127:
    {noimm8s} mov ecx, 0xc1
    jmp serial_at_0130
serial_at_012e:
    xor ecx, ecx
serial_at_0130:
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
    je serial_at_016a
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
serial_at_016a:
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
    cmp al, byte ptr [_bSendBye + 2]
    je serial_at_01e6
    mov byte ptr [_bSendBye + 2], al
    xor ebx, ebx
serial_at_01b2:
    mov al, dl
    and al, 0x80
    {noimm8s} and eax, 0xff
    je serial_at_01c4
    {noimm8s} push OFFSET FLAT:__nullarea + 14216
    jmp serial_at_01c9
serial_at_01c4:
    {noimm8s} push OFFSET FLAT:__nullarea + 14218
serial_at_01c9:
    call DebugOut_
    add esp, 4
    inc ebx
    add dl, dl
    cmp ebx, 8
    jl serial_at_01b2
    {noimm8s} push OFFSET FLAT:__nullarea + 14220
    call DebugOut_
    add esp, 4
serial_at_01e6:
    pop edx
    pop ebx
    ret
serial_at_01e9:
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
serial_at_0219:
    add edx, 4
    out dx, al
serial_at_021d:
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
    je serial_at_024c
    jge serial_at_0248
    {noimm8s} mov ebx, 0x400
    sub ebx, edx
    add eax, ebx
serial_at_0244:
    inc eax
    pop edx
    pop ebx
    ret
serial_at_0248:
    sub eax, edx
    jmp serial_at_0244
serial_at_024c:
    xor eax, edx
    pop edx
    pop ebx
    ret
Serial_Peek_:
    push edx
    mov eax, dword ptr [_Prec_lock]
serial_at_0257:
    cmp byte ptr [eax], 0
    jne serial_at_0257
    mov eax, dword ptr [_Prec_end]
    xor edx, edx
    mov dx, word ptr [eax]
    movsx eax, word ptr [_ser_start]
    cmp edx, eax
    je serial_at_028d
    inc eax
    {noimm8s} cmp eax, 0x3ff
    jle serial_at_027b
    xor eax, eax
serial_at_027b:
    lgs edx, fword ptr [_Prec_buffer]
    mov al, byte ptr gs:[edx + eax]
    {noimm8s} and eax, 0xff
    pop edx
    ret
serial_at_028d:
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
    je serial_at_02be
    {noimm8s} mov ebx, 0xffffffff
    mov al, byte ptr [_chpush]
    mov dword ptr [_chpush], ebx
serial_at_02b4:
    {noimm8s} and eax, 0xff
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_02be:
    mov eax, dword ptr [_Prec_lock]
serial_at_02c3:
    cmp byte ptr [eax], 0
    jne serial_at_02c3
    mov eax, dword ptr [_Prec_end]
    xor edx, edx
    mov dx, word ptr [eax]
    movsx eax, word ptr [_ser_start]
    cmp edx, eax
    je serial_at_0329
    mov dx, word ptr [_ser_start]
    inc edx
    movsx eax, dx
    mov word ptr [_ser_start], dx
    {noimm8s} cmp eax, 0x3ff
    jle serial_at_02ff
    xor ebx, ebx
    mov word ptr [_ser_start], bx
serial_at_02ff:
    movsx eax, word ptr [_ser_start]
    lgs edx, fword ptr [_Prec_buffer]
    mov cx, word ptr [_char_ready]
    mov al, byte ptr gs:[edx + eax]
    test cx, cx
    jle serial_at_02b4
    mov esi, ecx
    dec esi
    mov word ptr [_char_ready], si
    jmp serial_at_02b4
serial_at_0329:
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
ChartoBuff_:
    push ebx
    push edx
    mov dl, al
    mov eax, dword ptr [_Ptrx_lock]
serial_at_0352:
    cmp byte ptr [eax], 0
    jne serial_at_0352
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
    jne serial_at_0395
    call SendBuff_
serial_at_0395:
    pop edx
    pop ebx
    ret
SendHack_:
    push ebx
    push edx
    mov eax, dword ptr [_Ptrx_lock]
serial_at_039f:
    cmp byte ptr [eax], 0
    jne serial_at_039f
    xor eax, eax
serial_at_03a6:
    cmp eax, 0x1b
    jne serial_at_03b9
    lgs ebx, fword ptr [_Ptrx_buffer]
    mov byte ptr gs:[ebx + eax], 0x1c
    jmp serial_at_03c4
serial_at_03b9:
    lgs edx, fword ptr [_Ptrx_buffer]
    mov byte ptr gs:[edx + eax], al
serial_at_03c4:
    inc eax
    {noimm8s} cmp eax, 0xfe
    jl serial_at_03a6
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
serial_at_03f0:
    movsx edx, word ptr [_Open_Port]
    add edx, 5
    sub eax, eax
    in al, dx
    test al, 0x20
    je serial_at_03f0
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
serial_at_0414:
    call Serial_Read_
    cmp eax, -1
    jle serial_at_0424
    inc edx
    cmp edx, 0x64
    jle serial_at_0414
serial_at_0424:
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
    cmp word ptr [_bPortOpened], 0
    je serial_at_0444
    {noimm8s} mov eax, 1
    {disp32} jmp serial_at_078f
serial_at_0444:
    mov eax, dword ptr [esp + 4]
    {noimm8s} mov edx, 0x100
    lea ebx, [esp + 8]
    mov word ptr [_Open_Port], ax
    mov dword ptr [esp + 8], edx
    mov dword ptr [esp + 0xc], edx
    mov eax, dword ptr [esp]
    lea edx, [esp + 8]
    mov word ptr [_Open_Interrupt], ax
    {noimm8s} mov eax, 0x31
    call int386_
    cmp dword ptr [esp + 0x20], 0
    je serial_at_0484
serial_at_047d:
    xor eax, eax
    {disp32} jmp serial_at_078f
serial_at_0484:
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
    je serial_at_0661
    {noimm8s} mov esi, 0x101
    xor eax, eax
    lea ebx, [esp + 8]
    mov ax, word ptr [_lowmem_seg]
    lea edx, [esp + 8]
    mov dword ptr [esp + 0x14], eax
    {noimm8s} mov eax, 0x31
    mov dword ptr [esp + 8], esi
    call int386_
    {disp32} jmp serial_at_047d
serial_at_0661:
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
    {noimm8s} mov ebx, 1
    out dx, al
    call ClearSerialInbuf_
    mov word ptr [_bPortOpened], bx
    mov eax, ebx
serial_at_078f:
    add esp, 0x24
    {disp32} jmp serial_at_0a89
Close_Serial_:
    push ebx
    push ecx
    push edx
    sub esp, 0x1c
    cmp word ptr [_bSerialPlay], 0
    je serial_at_07ae
    xor eax, eax
    call RaiseDTR_
serial_at_07ae:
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
serial_at_086c:
    ret
HangUp_:
    cmp word ptr [_bPortOpened], 0
    je serial_at_086c
    xor eax, eax
RaiseDTR_:
    push edx
    cmp word ptr [_bPortOpened], 0
    {disp32} je serial_at_021d
    test ax, ax
    {disp32} je serial_at_01e9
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
    {disp32} jmp serial_at_0219
UnInitSerial_:
    push ebx
    cmp word ptr [_bPortOpened], 0
    je serial_at_08e6
    call Close_Serial_
    xor eax, eax
    xor ebx, ebx
    call set_fifo_
    mov word ptr [_bPortOpened], bx
serial_at_08e6:
    pop ebx
    ret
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
    jmp serial_at_0932
serial_at_0927:
    xor eax, eax
    mov al, byte ptr [ebx]
    dec edx
    call ChartoBuff_
    inc ebx
serial_at_0932:
    test edx, edx
    jg serial_at_0927
    {noimm8s} mov eax, 0xd
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14222
    call ChartoBuff_
    call SendBuff_
    mov eax, dword ptr [esp]
    call strcmp_
    test eax, eax
    jne serial_at_0967
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14229
    {noimm8s} mov ecx, 0xffffffff
    call ModemStatusMessage_
    jmp serial_at_0997
serial_at_0967:
    {noimm8s} mov ebx, 4
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14264
    mov eax, dword ptr [esp]
    call strncmp_
    test eax, eax
    jne serial_at_098b
    mov ecx, dword ptr [_totalclock]
    {noimm8s} add ecx, 0xe10
    jmp serial_at_0997
serial_at_098b:
    mov ecx, dword ptr [_totalclock]
    {noimm8s} add ecx, 0x4b0
serial_at_0997:
    mov byte ptr [esi], 0
serial_at_099a:
    cmp ecx, -1
    jle serial_at_09b8
    cmp ecx, dword ptr [_totalclock]
    jge serial_at_09b8
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14269
    call MessageBox_
    xor eax, eax
    {disp32} jmp serial_at_0a86
serial_at_09b8:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_09e2
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    call KB_FlushKeyboardQueue_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14292
    call MessageBox_
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp serial_at_0a86
serial_at_09e2:
    call Serial_Read_
    mov edx, eax
    cmp eax, -1
    jle serial_at_099a
    cmp eax, 0x20
    jge serial_at_09f8
    {noimm8s} mov eax, 0x2e
serial_at_09f8:
    push eax
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 14314
    call DebugOut_
    add esp, 0xc
    cmp edx, 0xa
    je serial_at_0a15
    cmp edx, 0xd
    {disp32} jne serial_at_0a8f
serial_at_0a15:
    cmp esi, ebp
    je serial_at_099a
    {noimm8s} mov ebx, 2
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14338
    mov eax, ebp
    call strncmp_
    test eax, eax
    jne serial_at_0a43
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14341
serial_at_0a34:
    mov esi, ebp
    call DebugOut_
    add esp, 8
    {disp32} jmp serial_at_099a
serial_at_0a43:
    {noimm8s} mov eax, 0xf
    call WaitTicks_
    call ClearSerialInbuf_
    test ecx, ecx
    jge serial_at_0a73
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14368
    mov eax, ebp
    call strncmp_
    test eax, eax
    je serial_at_0a73
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14376
    jmp serial_at_0a34
serial_at_0a73:
    push ebp
    {noimm8s} push OFFSET FLAT:__nullarea + 14412
    call DebugOut_
    {noimm8s} mov eax, 1
    add esp, 8
serial_at_0a86:
    add esp, 4
serial_at_0a89:
    pop ebp
    pop edi
    pop esi
    pop ecx
    pop ebx
    ret
serial_at_0a8f:
    mov byte ptr [esi], dl
    inc esi
    {disp32} jmp serial_at_0997
InitSerial_:
    push ebx
    push ecx
    push edx
    push edi
    {noimm8s} sub esp, 0xc8
    movsx eax, word ptr [_nCommPort]
    mov ax, word ptr [eax*2 + _chpush + 2]
    movsx edx, word ptr [_nIRQ]
    mov word ptr [_nCommPort], ax
    cwde
    call Open_Serial_
    test ax, ax
    jne serial_at_0ad5
    {noimm8s} push OFFSET FLAT:__nullarea + 14438
    call bail2dos_
    add esp, 4
serial_at_0ad5:
    mov eax, dword ptr [_nBaud]
    mov dword ptr [_baud_rate], eax
    call set_baud_
    {noimm8s} mov eax, 3
    call set_configuration_
    {noimm8s} mov eax, 0xe
    call set_fifo_
    test ax, ax
    jne serial_at_0b31
    {noimm8s} cmp dword ptr [_baud_rate], 0x2580
    jle serial_at_0b1f
    movsx eax, word ptr [_overscanindex]
    call EraseScreen_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14463
    call MessageBox_
serial_at_0b1f:
    {noimm8s} mov ebx, 0x2580
    mov eax, ebx
    mov dword ptr [_baud_rate], ebx
    call set_baud_
serial_at_0b31:
    cmp word ptr [_bModemPlay], 0
    {disp32} jne serial_at_0bb4
    xor edi, edi
    {noimm8s} mov eax, 1
    mov dword ptr [_nLocalPlayer], edi
    call RaiseDTR_
    {noimm8s} mov eax, 0xa
    call WaitTicks_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14508
    call ModemStatusMessage_
    call GetRegisters_
    test al, 0x10
    je serial_at_0b7d
    {noimm8s} mov dword ptr [_nLocalPlayer], 1
    {disp32} jmp serial_at_0cf7
serial_at_0b7d:
    mov dword ptr [_nLocalPlayer], edi
serial_at_0b83:
    call KB_KeyWaiting_
    test eax, eax
    je serial_at_0ba5
    call KB_Getch_
    movsx eax, al
    cmp eax, 0x1b
    jne serial_at_0ba5
serial_at_0b99:
    call Close_Serial_
    xor eax, eax
    {disp32} jmp serial_at_0d44
serial_at_0ba5:
    call GetRegisters_
    test al, 0x10
    {disp32} jne serial_at_0cf7
    jmp serial_at_0b83
serial_at_0bb4:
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
    {noimm8s} push OFFSET FLAT:__nullarea + 14542
    call DebugOut_
    add esp, 4
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14565
    mov edx, esp
    call ModemStatusMessage_
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14587
    xor ecx, ecx
    call SendModemString_
    test eax, eax
    jle serial_at_0b99
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14591
    mov eax, esp
    call strcmp_
    test eax, eax
    {disp32} jne serial_at_0b99
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    test eax, eax
    je serial_at_0c5b
    cmp byte ptr [_init_string], 0
    je serial_at_0c5b
    {noimm8s} push OFFSET FLAT:__nullarea + 14594
    call DebugOut_
    add esp, 4
    mov edx, esp
    {noimm8s} mov eax, OFFSET FLAT:_init_string
    call SendModemString_
    test eax, eax
    {disp32} jle serial_at_0b99
serial_at_0c5b:
    movsx eax, word ptr [_nConnectType]
    mov dword ptr [_nLocalPlayer], eax
    test eax, eax
    jne serial_at_0ce3
    {noimm8s} push OFFSET FLAT:_szPhoneNumber
    {noimm8s} push OFFSET FLAT:__nullarea + 14618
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
    {noimm8s} push OFFSET FLAT:__nullarea + 14632
    lea eax, [esp + 8]
    push eax
    call sprintf_
    add esp, 0xc
    mov edx, esp
    mov eax, esp
    call SendModemString_
    test eax, eax
    {disp32} je serial_at_0b99
    {disp32} jl serial_at_0b99
    {noimm8s} mov ebx, 7
    {noimm8s} mov edx, OFFSET FLAT:__nullarea + 14368
    mov eax, esp
    call strncmp_
    test eax, eax
    je serial_at_0cf7
    mov eax, esp
    call MessageBox_
    {disp32} jmp serial_at_0b99
serial_at_0ce3:
    mov edx, esp
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14222
    call SendModemString_
    test eax, eax
    {disp32} jle serial_at_0b99
serial_at_0cf7:
    {noimm8s} mov eax, 0xa
    call WaitTicks_
    call Serial_Read_
    cmp eax, -1
    jle serial_at_0d14
    call ClearSerialInbuf_
    xor ecx, ecx
    jmp serial_at_0d15
serial_at_0d14:
    inc ecx
serial_at_0d15:
    cmp ecx, 5
    jl serial_at_0cf7
    {noimm8s} mov eax, 0x1e
    call WaitTicks_
    xor edx, edx
    {noimm8s} mov eax, OFFSET FLAT:__nullarea + 14639
    xor ebx, ebx
    call ModemStatusMessage_
    {noimm8s} mov eax, 1
    mov dword ptr [_nNetMoves], edx
    mov word ptr [_nHostNode], bx
serial_at_0d44:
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
    jl serial_at_0dbe
    mov edx, dword ptr [esp]
    movsx ecx, bx
    sub eax, edi
    dec ebx
    movzx esi, byte ptr [ecx + _packet]
    xor edi, edi
    movsx ecx, word ptr [esp + 4]
    mov dword ptr [esp + 4], edi
    sar esi, cl
serial_at_0dbe:
    cmp eax, 8
    jl serial_at_0ddd
    movsx ecx, bx
    sub eax, 8
    movzx edi, byte ptr [ecx + _packet]
    movsx ecx, dx
    dec ebx
    shl edi, cl
    add edx, 8
    or esi, edi
    jmp serial_at_0dbe
serial_at_0ddd:
    test eax, eax
    je serial_at_0e0a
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
serial_at_0e0a:
    {noimm8s} mov ebx, 0x20
    movsx eax, dx
    sub ebx, eax
    mov cl, bl
    mov eax, esi
    shl eax, cl
    sar eax, cl
    add esp, 8
    {disp32} jmp serial_at_0f8a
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
    jl serial_at_0e8a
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
serial_at_0e8a:
    cmp edx, 8
    jl serial_at_0ea1
    movsx esi, bx
    sub edx, 8
    dec ebx
    mov byte ptr [esi + _packet], al
    sar eax, 8
    jmp serial_at_0e8a
serial_at_0ea1:
    test edx, edx
    {disp32} je serial_at_0a86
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
    {disp32} jmp serial_at_0a86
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
serial_at_0efb:
    push edi
    {noimm8s} push OFFSET FLAT:__nullarea + 14662
    {noimm8s} mov ecx, 1
    call printf_
    add esp, 8
    {noimm8s} mov ebx, 4
    inc edi
    call ResetPacket_
serial_at_0f19:
    movsx eax, cx
    call RandomSize_
    mov dword ptr [esp + ebx], eax
    call RandomBit_
    test eax, eax
    je serial_at_0f35
    mov eax, dword ptr [esp + ebx]
    neg eax
    mov dword ptr [esp + ebx], eax
serial_at_0f35:
    lea esi, [ecx + 1]
    mov eax, dword ptr [esp + ebx]
    mov edx, esi
    add ebx, 4
    call PushPacket_
    mov ecx, esi
    cmp esi, 0xa
    jle serial_at_0f19
    {noimm8s} mov ecx, 1
    {noimm8s} mov ebx, 4
    mov dword ptr [_nPacketShift], ebp
serial_at_0f5c:
    lea eax, [ecx + 1]
    call PopPacket_
    cmp eax, dword ptr [esp + ebx]
    je serial_at_0f70
    mov eax, ebp
    call exit_
serial_at_0f70:
    inc ecx
    add ebx, 4
    cmp ecx, 0xa
    jl serial_at_0f5c
    call kbhit_
    test eax, eax
    {disp32} je serial_at_0efb
    add esp, 0x3c
serial_at_0f89:
    pop ebp
serial_at_0f8a:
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
    jne serial_at_0fa1
    dec al
    pop edx
    ret
serial_at_0fa1:
    cmp edx, 2
    jge serial_at_0fa8
    add al, 2
serial_at_0fa8:
    pop edx
    ret
ClearBlock_:
    call Serial_Read_
    test eax, eax
    jne ClearBlock_
    ret
SendSerialMove_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp word ptr [_bSendBye], 0
    je serial_at_0fc8
    {noimm8s} mov eax, 3
serial_at_0fc8:
    {noimm8s} cmp ax, 2
    jb serial_at_0fe3
    {disp32} jbe serial_at_11a8
    {noimm8s} cmp ax, 3
    {disp32} je serial_at_11b9
    {disp32} jmp serial_at_11d4
serial_at_0fe3:
    test ax, ax
    {disp32} jne serial_at_11d4
    mov word ptr [_nComPorts + 8], ax
    call ResetPacket_
    cmp dword ptr [_nNetMoves], 0
    jne serial_at_102e
    {noimm8s} mov edx, 9
    movsx eax, word ptr [_levelnew]
    call PushPacket_
    mov eax, dword ptr [_nNetTime]
    mov edx, eax
    {noimm8s} mov ebx, 0x708
    sar edx, 0x1f
    idiv ebx
    {noimm8s} mov edx, 9
    call PushPacket_
    jmp serial_at_10a0
serial_at_102e:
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
    call PushPacket_
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov ebx, dword ptr [eax + _sPlayerInput]
    mov esi, dword ptr [eax + _sPlayerInput + 4]
    sar ebx, 0xe
    sar esi, 0xe
    mov ecx, ebx
    mov dword ptr [eax + _sPlayerInput], ebx
    mov edi, esi
    mov dword ptr [eax + _sPlayerInput + 4], esi
    shl ecx, 0xe
    shl edi, 0xe
    mov dword ptr [eax + _sPlayerInput], ecx
    mov dword ptr [eax + _sPlayerInput + 4], edi
serial_at_10a0:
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
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov al, byte ptr [eax + _sPlayerInput + 20]
    {noimm8s} and eax, 0xff
    {noimm8s} mov edx, 3
    dec eax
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
serial_at_1196:
    push edi
    mov eax, ecx
    shr ecx, 2
    repne movsd
    {load} mov cl, al
    and cl, 3
    repne movsb
    pop edi
    jmp serial_at_11d4
serial_at_11a8:
    {noimm8s} mov ecx, 0xa
    {noimm8s} mov esi, OFFSET FLAT:_lastpacket
    {noimm8s} mov edi, OFFSET FLAT:_packet
    jmp serial_at_1196
serial_at_11b9:
    {noimm8s} mov ebx, 0xa
    {noimm8s} mov edx, 0xfe
    {noimm8s} mov eax, OFFSET FLAT:_packet
    call memset_
    mov byte ptr [_packet], 0xff
serial_at_11d4:
    {noimm8s} mov edx, OFFSET FLAT:_packet
    xor ebx, ebx
serial_at_11db:
    xor eax, eax
    mov al, byte ptr [edx]
    inc ebx
    call ChartoBuff_
    inc edx
    cmp ebx, 0xa
    jb serial_at_11db
    call SendBuff_
    {noimm8s} mov eax, 4
    {disp32} jmp serial_at_0f8a
WaitForACK_:
    push edx
    mov edx, dword ptr [_totalclock]
    add edx, 0x3c
serial_at_1204:
    call Serial_Read_
    cmp eax, -1
    jne serial_at_121d
    cmp edx, dword ptr [_totalclock]
    jge serial_at_1204
    {noimm8s} mov eax, 1
    pop edx
    ret
serial_at_121d:
    {noimm8s} cmp eax, 0x8f
    jne serial_at_1204
    {noimm8s} mov eax, 4
    pop edx
    ret
GetSerialMove_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    push ebp
    sub esp, 4
    cmp dword ptr [_nLocalPlayer], 0
    sete al
    {noimm8s} and eax, 0xff
    {noimm8s} mov ebx, 0x20
    shl eax, 5
    xor edx, edx
    {noimm8s} add eax, OFFSET FLAT:_sPlayerInput
    call memset_
    {noimm8s} mov ebx, OFFSET FLAT:_packet
    xor edx, edx
    call ResetPacket_
    mov ecx, dword ptr [_totalclock]
    add ecx, 0x3c
serial_at_126c:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_12a1
    cmp dword ptr [_nNetMoves], 0
    je serial_at_128a
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_12a1
serial_at_128a:
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    call AbortNetworkPlay_
serial_at_1297:
    {noimm8s} mov eax, 0xffffffff
    {disp32} jmp serial_at_15af
serial_at_12a1:
    call Serial_Read_
    mov dword ptr [esp], eax
    cmp eax, -1
    jne serial_at_12e0
    cmp ecx, dword ptr [_totalclock]
    jge serial_at_126c
    mov bx, word ptr [_feebpackets]
    inc ebx
    movsx eax, bx
    mov word ptr [_feebpackets], bx
    cmp eax, 5
    jl serial_at_12d6
    call DoTimeoutQuery_
    test eax, eax
    je serial_at_1297
serial_at_12d6:
    {noimm8s} mov eax, 1
    {disp32} jmp serial_at_15af
serial_at_12e0:
    test edx, edx
    jne serial_at_12e8
    test eax, eax
    je serial_at_126c
serial_at_12e8:
    mov ecx, dword ptr [_totalclock]
    mov al, byte ptr [esp]
    add ecx, 0x3c
    inc edx
    mov byte ptr [ebx], al
    inc ebx
    cmp edx, 0xa
    {disp32} jb serial_at_126c
    {noimm8s} mov eax, 9
    mov bl, byte ptr [_packet]
    call PopPacket_
    mov edi, dword ptr [_nLocalPlayer]
    mov edx, eax
    xor bh, bh
    shl edx, 0xe
    test edi, edi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput], edx
    {noimm8s} mov eax, 9
    call PopPacket_
    mov edx, eax
    mov ebp, dword ptr [_nLocalPlayer]
    shl edx, 0xe
    test ebp, ebp
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput + 4], edx
    {noimm8s} mov eax, 2
    call PopPacket_
    mov edx, eax
    mov ecx, dword ptr [_nLocalPlayer]
    and edx, 3
    test ecx, ecx
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov dword ptr [eax + _sPlayerInput + 16], edx
    {noimm8s} mov eax, 5
    call PopPacket_
    cmp dword ptr [_nLocalPlayer], 0
    sete dl
    {noimm8s} and edx, 0xff
    shl edx, 5
    mov word ptr [edx + _sPlayerInput + 8], ax
    {noimm8s} mov eax, 0x10
    call PopPacket_
    mov edi, dword ptr [_nLocalPlayer]
    mov edx, eax
    test edi, edi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov word ptr [eax + _sPlayerInput + 10], dx
    {noimm8s} mov eax, 0xc
    call PopPacket_
    mov ebp, dword ptr [_nLocalPlayer]
    mov edx, eax
    test ebp, ebp
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov word ptr [eax + _sPlayerInput + 12], dx
    {noimm8s} mov eax, 6
    call PopPacket_
    mov dl, al
    mov ecx, dword ptr [_nLocalPlayer]
    shl dl, 2
    test ecx, ecx
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 14], dl
    {noimm8s} mov eax, 3
    call PopPacket_
    mov dl, al
    mov esi, dword ptr [_nLocalPlayer]
    dec dl
    test esi, esi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 15], dl
    {noimm8s} mov eax, 3
    call PopPacket_
    mov dl, al
    mov edi, dword ptr [_nLocalPlayer]
    inc dl
    test edi, edi
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 20], dl
    cmp word ptr [_bSendBye], 0
    {disp32} jne serial_at_15aa
    xor eax, eax
    mov ax, bx
    {noimm8s} cmp eax, 0xff
    {disp32} jne serial_at_14f6
    {noimm8s} mov eax, OFFSET FLAT:_packet
    xor esi, esi
    xor ecx, ecx
    xor edx, edx
serial_at_1490:
    xor ebx, ebx
    mov bl, byte ptr [eax]
    {noimm8s} cmp ebx, 0xff
    jne serial_at_149f
    inc esi
    jmp serial_at_14a8
serial_at_149f:
    {noimm8s} cmp ebx, 0xfe
    jne serial_at_14a8
    inc ecx
serial_at_14a8:
    inc edx
    inc eax
    cmp edx, 0xa
    jb serial_at_1490
    movsx eax, si
    cmp eax, 5
    jbe serial_at_14be
    xor eax, eax
    {disp32} jmp serial_at_15af
serial_at_14be:
    movsx eax, cx
    cmp eax, 5
    jbe serial_at_14dd
    cmp dword ptr [_nLocalPlayer], 0
    sete al
    xor ah, ah
    cwde
    call LogoffPlayer_
    {disp32} jmp serial_at_1297
serial_at_14dd:
    {noimm8s} mov eax, 4
serial_at_14e2:
    call WaitTicks_
    call ClearSerialInbuf_
    {noimm8s} mov eax, 2
    {disp32} jmp serial_at_15af
serial_at_14f6:
    {noimm8s} mov edx, 9
    {noimm8s} mov eax, OFFSET FLAT:_packet + 1
    call GetChecksum_
    xor ah, ah
    mov edx, eax
    xor eax, eax
    mov al, dl
    call TweakChecksum_
    mov dl, al
    cmp dx, bx
    je serial_at_1520
    {noimm8s} mov eax, 3
    jmp serial_at_14e2
serial_at_1520:
    mov ebp, dword ptr [_nLocalPlayer]
    test ebp, ebp
    sete al
    {noimm8s} and eax, 0xff
    mov edx, dword ptr [_nNetMoves]
    shl eax, 5
    and edx, 3
    cmp edx, dword ptr [eax + _sPlayerInput + 16]
    je serial_at_154b
    {noimm8s} mov eax, 3
    jmp serial_at_15af
serial_at_154b:
    cmp dword ptr [_nNetMoves], 0
    jne serial_at_15aa
    test ebp, ebp
    je serial_at_15aa
    sete al
    {noimm8s} and eax, 0xff
    shl eax, 5
    mov eax, dword ptr [eax + _sPlayerInput]
    sar eax, 0xe
    mov word ptr [_levelnew], ax
    test ebp, ebp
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
    jne serial_at_15aa
    {noimm8s} mov dword ptr [_nNetTime], 0xffffffff
serial_at_15aa:
    {noimm8s} mov eax, 4
serial_at_15af:
    add esp, 4
    {disp32} jmp serial_at_0f89
UpdateSerialInputs_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    cmp dword ptr [_nNetPlayerCount], 0
    {disp32} je serial_at_0f8a
    call ResetCommTimeout_
    movsx eax, word ptr [_nNetMoveFrames]
    cmp eax, 4
    jle serial_at_15df
    {noimm8s} mov eax, 4
serial_at_15df:
    mov dl, al
    mov eax, dword ptr [_nLocalPlayer]
    shl eax, 5
    mov byte ptr [eax + _sPlayerInput + 20], dl
    xor edx, edx
    {noimm8s} mov ebx, 0x1e
    mov word ptr [_feebpackets], dx
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_161c
    cmp dword ptr [_nNetMoves], 0
    jne serial_at_161c
    xor dl, dl
    mov byte ptr [_KB_KeyDown + 1], dl
    {disp32} jmp serial_at_16d3
serial_at_161c:
    xor esi, esi
serial_at_161e:
    mov edx, dword ptr [_totalclock]
    movsx eax, word ptr [_nHostNode]
    mov edi, dword ptr [_nLocalPlayer]
    add edx, ebx
    cmp eax, edi
    {disp32} jne serial_at_17d0
    cmp si, word ptr [_feebpackets]
    je serial_at_1649
    call ClearSerialInbuf_
serial_at_1649:
    call Serial_Read_
    mov ecx, eax
    cmp eax, -1
    {disp32} jne serial_at_16dd
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_168b
    cmp word ptr [_feebpackets], 0
    je serial_at_1675
    cmp dword ptr [_nNetMoves], 0
    je serial_at_1681
serial_at_1675:
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_168b
serial_at_1681:
    xor ah, ah
    mov byte ptr [_KB_KeyDown + 1], ah
    jmp serial_at_16d3
serial_at_168b:
    cmp edx, dword ptr [_totalclock]
    jge serial_at_16dd
    mov edx, dword ptr [_totalclock]
    mov ax, word ptr [_feebpackets]
    mov edi, dword ptr [_nNetMoves]
    inc eax
    add edx, ebx
    mov word ptr [_feebpackets], ax
    test edi, edi
    je serial_at_16b8
    cwde
    cmp eax, 5
    jl serial_at_16dd
serial_at_16b8:
    call DoTimeoutQuery_
    test eax, eax
    jne serial_at_16dd
serial_at_16c1:
    cmp dword ptr [_nLocalPlayer], 0
    sete al
    xor ah, ah
    cwde
    call LogoffPlayer_
serial_at_16d3:
    call AbortNetworkPlay_
    {disp32} jmp serial_at_0f8a
serial_at_16dd:
    test ecx, ecx
    {disp32} jne serial_at_1649
    mov eax, esi
    call Serial_Write_
    mov eax, esi
    call Serial_Write_
    mov eax, esi
    call Serial_Write_
    call GetSerialMove_
    mov edx, eax
    cmp eax, 4
    je serial_at_1731
    mov cx, word ptr [_feebpackets]
    inc ecx
    movsx eax, cx
    mov word ptr [_feebpackets], cx
    cmp eax, 5
    jl serial_at_1726
    call DoTimeoutQuery_
    test eax, eax
    je serial_at_16c1
serial_at_1726:
    cmp edx, -1
    {disp32} jne serial_at_161e
    jmp serial_at_16c1
serial_at_1731:
    xor ebx, ebx
serial_at_1733:
    mov eax, ebx
    call SendSerialMove_
    cmp eax, -1
    jne serial_at_1751
serial_at_173f:
    {noimm8s} push OFFSET FLAT:__nullarea + 14679
    call DebugOut_
    add esp, 4
    {disp32} jmp serial_at_0f8a
serial_at_1751:
    cmp bx, word ptr [_bSendBye]
    {disp32} jne serial_at_0f8a
    call WaitForACK_
    mov edx, eax
    cmp eax, 4
    je serial_at_17c2
    mov di, word ptr [_feebpackets]
    inc edi
    movsx eax, di
    mov word ptr [_feebpackets], di
    cmp eax, 5
    jl serial_at_178e
    call DoTimeoutQuery_
    test eax, eax
    {disp32} je serial_at_16c1
serial_at_178e:
    cmp bl, byte ptr [_KB_KeyDown + 1]
    je serial_at_17af
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    jl serial_at_17af
    xor ch, ch
    mov byte ptr [_KB_KeyDown + 1], ch
    {disp32} jmp serial_at_16d3
serial_at_17af:
    cmp edx, 3
    jne serial_at_17c2
    mov eax, ebx
    call Serial_Write_
    mov eax, ebx
    call Serial_Write_
serial_at_17c2:
    cmp edx, 4
    {disp32} jne serial_at_1733
    {disp32} jmp serial_at_18a1
serial_at_17d0:
    xor eax, eax
    call Serial_Write_
    call Serial_Read_
    mov ecx, eax
    test eax, eax
    jne serial_at_17e9
    call Unread_Serial_
    jmp serial_at_1836
serial_at_17e9:
    cmp edx, dword ptr [_totalclock]
    jge serial_at_1819
    mov ax, word ptr [_feebpackets]
    inc eax
    mov word ptr [_feebpackets], ax
    cwde
    cmp eax, 5
    jl serial_at_1811
    call DoTimeoutQuery_
    test eax, eax
    {disp32} je serial_at_16c1
serial_at_1811:
    mov edx, dword ptr [_totalclock]
    add edx, ebx
serial_at_1819:
    cmp byte ptr [_KB_KeyDown + 1], 0
    je serial_at_1832
    movsx eax, word ptr [_feebpackets]
    cmp eax, 5
    {disp32} jge serial_at_1681
serial_at_1832:
    test ecx, ecx
    jne serial_at_17d0
serial_at_1836:
    xor eax, eax
    call SendSerialMove_
    cmp word ptr [_bSendBye], 0
    {disp32} jne serial_at_0f8a
    call GetSerialMove_
    mov ecx, eax
    cmp eax, -1
    {disp32} je serial_at_173f
    cmp eax, 1
    {disp32} je serial_at_17d0
    cmp eax, 4
    je serial_at_186e
    cmp eax, 3
    jne serial_at_1878
serial_at_186e:
    {noimm8s} mov eax, 0xffffff8f
    call Serial_Write_
serial_at_1878:
    mov si, word ptr [_feebpackets]
    inc esi
    movsx eax, si
    mov word ptr [_feebpackets], si
    cmp eax, 5
    jl serial_at_189c
    call DoTimeoutQuery_
    test eax, eax
    {disp32} je serial_at_16c1
serial_at_189c:
    cmp ecx, 4
    jne serial_at_1836
serial_at_18a1:
    movsx eax, word ptr [_nHostNode]
    shl eax, 5
    mov al, byte ptr [eax + _sPlayerInput + 20]
    xor ah, ah
    mov word ptr [_nNetMoveFrames], ax
    {disp32} jmp serial_at_0f8a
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
    je serial_at_19b7
    xor ah, ah
    mov byte ptr [_init_string], ah
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
serial_at_19b7:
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
