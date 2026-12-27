; Execute an interrupt through the extended register record, saving flags and segment results.
lot7p_execute_extended_interrupt_:
    pushad
    push gs
    push fs
    push es
    push ds
    push edx
    call load_extended_interrupt_registers
    push ebx
    push ds
    push ebp
    db 08bh, 0ech ; mov ebp, esp (original register encoding)
    mov ebx, dword ptr [ebp + 0ch]
    mov ds, [ebp + 10h]
    mov dword ptr [ebx], eax
    pushfd
    pop eax
    mov word ptr [ebx + 24h], ax
    mov dword ptr [ebx + 8], ecx
    mov dword ptr [ebx + 0ch], edx
    mov dword ptr [ebx + 14h], esi
    mov dword ptr [ebx + 18h], edi
    pop dword ptr [ebx + 10h]
    pop eax
    mov word ptr [ebx + 1ch], ax
    pop dword ptr [ebx + 4]
    db 08ch, 043h, 01eh ; mov [ebx + 1eh], es
    db 08ch, 063h, 020h ; mov [ebx + 20h], fs
    db 08ch, 06bh, 022h ; mov [ebx + 22h], gs
    add esp, 8
    pop es
    pop fs
    pop gs
    popad
    ret
