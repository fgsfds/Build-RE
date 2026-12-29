; Restored protected-mode serial handler; mixed 16/32-bit address forms.
bits 32
cpu 386
org CODE_ORG
pmhandler_:
    push ds
    push ebx
    ; The LE loader replaces this word with object 3's selector.
    mov bx, DATA_SELECTOR_INITIAL
    mov ds, ebx
    push eax
    push edx
    push es
    mov bx, word ds:[_lowmem_seg]
    mov es, ebx
handler_at_015:
    mov bx, word ds:[_Open_Port]
    lea dx, [bx + 2]
    in al, dx
    mov dx, bx
    test al, 1
    jne near handler_at_0be
    test al, 2
    je handler_at_088
    cmp byte es:[0x4ab], 1
    jne handler_at_015
    mov bx, word es:[0x4a7]
    ; Address override precedes ES; encode the byte move in its 16-bit address mode.
    a16
bits 16
    mov al, byte es:[bx + 0x4ac]
bits 32
    out dx, al
    inc bx
    cmp bx, word es:[0x4a9]
    jne handler_at_07e
    add dx, 1
    mov al, 1
    out dx, al
    mov word es:[0x4a7], 0
    mov word es:[0x4a9], 0
    mov word es:[0x4ab], 0
    jmp handler_at_015
handler_at_07e:
    mov word es:[0x4a7], bx
    jmp handler_at_015
handler_at_088:
    mov byte es:[0xa2], 0
    in al, dx
    mov ebx, dword es:[0x9e]
    inc ebx
    cmp ebx, strict dword 0x400
    jl handler_at_0a3
    sub ebx, ebx
handler_at_0a3:
    mov byte es:[ebx + 0xa3], al
    mov dword es:[0x9e], ebx
    mov byte es:[0xa2], 0
    jmp near handler_at_015
handler_at_0be:
    mov dx, 0x20
    mov al, dl
    out dx, al
    pop es
    pop edx
    pop eax
    pop ebx
    pop ds
    iretd
