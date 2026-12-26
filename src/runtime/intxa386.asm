; Adapted from Fate-RE 7ed10a02, src/runtime/dosframe.inc.
; The near interrupt wrappers use 32-bit registers and 16-bit selectors.
bits 32

segment _TEXT public use32 class=CODE align=2
global __int386x_, _DoINTR_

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
    mov edi, dword [ebp + 8]
    mov ds, [ebp + 12]
    mov dword [edi], eax
    mov dword [edi + 4], ebx
    mov dword [edi + 8], ecx
    mov dword [edi + 12], edx
    mov dword [edi + 16], esi
    pop dword [edi + 20]
    sbb eax, eax
    mov dword [edi + 24], eax
    pop eax
    pop ebx
    pop ebx
    pop ebx
    mov word [ebx + 6], ax
    o16 mov [ebx], es
    pop es
    pop ebp
    ret

load_interrupt_registers:
    lea esi, [esi + esi*2]
    lea eax, [cs:esi + interrupt_vectors]
    push eax
    mov es, [ebx]
    mov bp, word [ebx + 6]
    mov eax, dword [edi]
    mov ebx, dword [edi + 4]
    mov ecx, dword [edi + 8]
    mov edx, dword [edi + 12]
    mov esi, dword [edi + 16]
    mov edi, dword [edi + 20]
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
    mov ebx, dword [ebp + 12]
    mov ds, [ebp + 16]
    mov dword [ebx], eax
    pushfd
    pop eax
    mov word [ebx + 36], ax
    mov dword [ebx + 8], ecx
    mov dword [ebx + 12], edx
    mov dword [ebx + 20], esi
    mov dword [ebx + 24], edi
    pop dword [ebx + 16]
    pop eax
    mov word [ebx + 28], ax
    pop dword [ebx + 4]
    o16 mov [ebx + 30], es
    o16 mov [ebx + 32], fs
    o16 mov [ebx + 34], gs
    add esp, 8
    pop es
    pop fs
    pop gs
    popad
    ret

load_interrupt_extended:
    and eax, 0xff
    lea eax, [eax + eax*2]
    lea eax, [cs:eax + interrupt_vectors]
    push eax
    mov ebx, edx
    push dword [ebx + 28]
    mov eax, dword [ebx]
    mov ecx, dword [ebx + 8]
    mov edx, dword [ebx + 12]
    mov esi, dword [ebx + 20]
    mov edi, dword [ebx + 24]
    mov ebp, dword [ebx + 16]
    mov es, [ebx + 30]
    mov fs, [ebx + 32]
    mov gs, [ebx + 34]
    mov ebx, dword [ebx + 4]
    pop ds
    ret

; Both dispatchers select a three-byte slot. INT3 needs a one-byte pad.
interrupt_vectors:
%assign vector 0
%rep 256
%if vector = 3
    int3
    nop
%else
    int vector
%endif
    ret
%assign vector vector + 1
%endrep

segment _DATA public use32 class=DATA align=2
