; Execute an interrupt through input/output register records and capture carry and segment results.
lot7p_execute_interrupt_:
    push ebp
    push es
    push ebx
    push ds
    push edx
    call load_interrupt_registers
    push ds
    push edi
    db 08bh, 0ech ; mov ebp, esp (original register encoding)
    mov edi, dword ptr [ebp + 8]
    mov ds, [ebp + 0ch]
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [edi + 0ch], edx
    mov dword ptr [edi + 10h], esi
    pop dword ptr [edi + 14h]
    db 01bh, 0c0h ; sbb eax, eax (original register encoding)
    mov dword ptr [edi + 18h], eax
    pop eax
    pop ebx
    pop ebx
    pop ebx
    mov word ptr [ebx + 6], ax
    db 08ch, 03h ; mov [ebx], es (no operand-size prefix)
    pop es
    pop ebp
    ret
