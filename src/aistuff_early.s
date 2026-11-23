# Reconstructed aistuff.c module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
InitTimeSlot_:
    push ebx
    push edx
    xor eax, eax
    jmp aistuff_at_0010
aistuff_at_0006:
    xor ebx, ebx
    inc eax
    mov dword ptr [edx*4 + _TimeSlot], ebx
aistuff_at_0010:
    movsx edx, ax
    cmp edx, 0x10
    jl aistuff_at_0006
    pop edx
    pop ebx
    ret
GrabTimeSlot_:
    push ebx
    push ecx
    push edx
    push esi
    push edi
    mov ecx, eax
    {noimm8s} mov ebx, 0xffffffff
    xor eax, eax
    jmp aistuff_at_0063
aistuff_at_002b:
    test bx, bx
    jl aistuff_at_004a
    mov edi, dword ptr [_localclock]
    movsx edx, ax
    add edx, edi
    and edx, 0xf
    movsx edi, si
    cmp edi, dword ptr [edx*4 + _TimeSlot]
    jle aistuff_at_0062
aistuff_at_004a:
    mov ebx, dword ptr [_localclock]
    movsx edx, ax
    add edx, ebx
    and edx, 0xf
    mov ebx, eax
    mov si, word ptr [edx*4 + _TimeSlot]
aistuff_at_0062:
    inc eax
aistuff_at_0063:
    cmp ax, cx
    jl aistuff_at_002b
    mov esi, dword ptr [_localclock]
    mov edx, ebx
    jmp aistuff_at_0088
aistuff_at_0072:
    add eax, esi
    and eax, 0xf
    mov edi, dword ptr [eax*4 + _TimeSlot]
    inc edi
    add edx, ecx
    mov dword ptr [eax*4 + _TimeSlot], edi
aistuff_at_0088:
    movsx eax, dx
    cmp eax, 0x10
    jl aistuff_at_0072
    mov eax, ebx
    pop edi
    pop esi
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
