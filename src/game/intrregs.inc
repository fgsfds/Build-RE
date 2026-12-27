; Load extended registers and select the interrupt number modulo 256.
load_extended_interrupt_registers:
    and eax, 0ffh
    lea eax, [eax + eax*2]
    lea eax, [eax + interrupt_stubs]
    push eax
    db 08bh, 0dah ; mov ebx, edx (original register encoding)
    push dword ptr [ebx + 1ch]
    mov eax, dword ptr [ebx]
    mov ecx, dword ptr [ebx + 8]
    mov edx, dword ptr [ebx + 0ch]
    mov esi, dword ptr [ebx + 14h]
    mov edi, dword ptr [ebx + 18h]
    mov ebp, dword ptr [ebx + 10h]
    mov es, [ebx + 1eh]
    mov fs, [ebx + 20h]
    mov gs, [ebx + 22h]
    mov ebx, dword ptr [ebx + 4]
    pop ds
    ret
