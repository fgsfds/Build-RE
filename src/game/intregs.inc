; Load registers and return through the selected three-byte interrupt stub.
load_interrupt_registers:
    lea esi, [esi + esi*2]
    lea eax, [esi + interrupt_stubs]
    push eax
    mov es, [ebx]
    mov bp, word ptr [ebx + 6]
    mov eax, dword ptr [edi]
    mov ebx, dword ptr [edi + 4]
    mov ecx, dword ptr [edi + 8]
    mov edx, dword ptr [edi + 0ch]
    mov esi, dword ptr [edi + 10h]
    mov edi, dword ptr [edi + 14h]
    mov ds, bp
    ret
