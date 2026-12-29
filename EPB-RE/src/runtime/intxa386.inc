; ESI = vector, EDI = input, EDX = output, EBX = segment frame.
__int386x_:
    push ebp
    push es
    push ebx
    push ds
    push edx
    call load_interrupt_registers
    push ds
    push edi
    mov ebp, esp
    mov edi, [ebp + 8]
    mov ds, [ebp + 12]
    mov [edi], eax
    mov [edi + 4], ebx
    mov [edi + 8], ecx
    mov [edi + 12], edx
    mov [edi + 16], esi
    pop dword ptr [edi + 20]
    sbb eax, eax
    mov [edi + 24], eax
    pop eax
    pop ebx
    pop ebx
    pop ebx
    mov [ebx + 6], ax
    store_segment 0, es
    pop es
    pop ebp
    ret

load_interrupt_registers:
    lea esi, [esi + esi*2]
    vector_address esi
    push eax
    mov es, [ebx]
    mov bp, [ebx + 6]
    mov eax, [edi]
    mov ebx, [edi + 4]
    mov ecx, [edi + 8]
    mov edx, [edi + 12]
    mov esi, [edi + 16]
    mov edi, [edi + 20]
    mov ds, bp
    ret

; EAX = vector, EDX = extended register frame.
_DoINTR_:
    pushad
    push gs
    push fs
    push es
    push ds
    push edx
    call load_interrupt_extended
    push ebx
    push ds
    push ebp
    mov ebp, esp
    mov ebx, [ebp + 12]
    mov ds, [ebp + 16]
    mov [ebx], eax
    pushfd
    pop eax
    mov [ebx + 36], ax
    mov [ebx + 8], ecx
    mov [ebx + 12], edx
    mov [ebx + 20], esi
    mov [ebx + 24], edi
    pop dword ptr [ebx + 16]
    pop eax
    mov [ebx + 28], ax
    pop dword ptr [ebx + 4]
    store_segment 30, es
    store_segment 32, fs
    store_segment 34, gs
    add esp, 8
    pop es
    pop fs
    pop gs
    popad
    ret

load_interrupt_extended:
    and eax, 0ffh
    lea eax, [eax + eax*2]
    vector_address eax
    push eax
    mov ebx, edx
    push dword ptr [ebx + 28]
    mov eax, [ebx]
    mov ecx, [ebx + 8]
    mov edx, [ebx + 12]
    mov esi, [ebx + 20]
    mov edi, [ebx + 24]
    mov ebp, [ebx + 16]
    mov es, [ebx + 30]
    mov fs, [ebx + 32]
    mov gs, [ebx + 34]
    mov ebx, [ebx + 4]
    pop ds
    ret

; Both dispatchers select a three-byte slot. INT3 needs a one-byte pad.
interrupt_vectors:
    vector_row 0
    vector_row 16
    vector_row 32
    vector_row 48
    vector_row 64
    vector_row 80
    vector_row 96
    vector_row 112
    vector_row 128
    vector_row 144
    vector_row 160
    vector_row 176
    vector_row 192
    vector_row 208
    vector_row 224
    vector_row 240
