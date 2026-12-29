# Reconstructed intxa386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__int386x_:
    push ebp
    push es
    push ebx
    push ds
    push edx
    call intxa386_at_0038
    push ds
    push edi
    mov ebp, esp
    mov edi, dword ptr [ebp + 8]
    mov ds, word ptr [ebp + 0xc]
    mov dword ptr [edi], eax
    mov dword ptr [edi + 4], ebx
    mov dword ptr [edi + 8], ecx
    mov dword ptr [edi + 0xc], edx
    mov dword ptr [edi + 0x10], esi
    pop dword ptr [edi + 0x14]
    sbb eax, eax
    mov dword ptr [edi + 0x18], eax
    pop eax
    pop ebx
    pop ebx
    pop ebx
    mov word ptr [ebx + 6], ax
    data16 mov word ptr [ebx], es
    pop es
    pop ebp
    ret
intxa386_at_0038:
    lea esi, [esi + esi*2]
    lea eax, cs:[esi + interrupt_vectors]
    push eax
    mov es, word ptr [ebx]
    mov bp, word ptr [ebx + 6]
    mov eax, dword ptr [edi]
    mov ebx, dword ptr [edi + 4]
    mov ecx, dword ptr [edi + 8]
    mov edx, dword ptr [edi + 0xc]
    mov esi, dword ptr [edi + 0x10]
    mov edi, dword ptr [edi + 0x14]
    mov ds, ebp
    ret
_DoINTR_:
    pushad
    push gs
    push fs
    push es
    push ds
    push edx
    call intxa386_at_00aa
    push ebx
    push ds
    push ebp
    mov ebp, esp
    mov ebx, dword ptr [ebp + 0xc]
    mov ds, word ptr [ebp + 0x10]
    mov dword ptr [ebx], eax
    pushfd
    pop eax
    mov word ptr [ebx + 0x24], ax
    mov dword ptr [ebx + 8], ecx
    mov dword ptr [ebx + 0xc], edx
    mov dword ptr [ebx + 0x14], esi
    mov dword ptr [ebx + 0x18], edi
    pop dword ptr [ebx + 0x10]
    pop eax
    mov word ptr [ebx + 0x1c], ax
    pop dword ptr [ebx + 4]
    data16 mov word ptr [ebx + 0x1e], es
    data16 mov word ptr [ebx + 0x20], fs
    data16 mov word ptr [ebx + 0x22], gs
    add esp, 8
    pop es
    pop fs
    pop gs
    popad
    ret
intxa386_at_00aa:
    {noimm8s} and eax, 0xff
    lea eax, [eax + eax*2]
    lea eax, cs:[eax + interrupt_vectors]
    push eax
    mov ebx, edx
    push dword ptr [ebx + 0x1c]
    mov eax, dword ptr [ebx]
    mov ecx, dword ptr [ebx + 8]
    mov edx, dword ptr [ebx + 0xc]
    mov esi, dword ptr [ebx + 0x14]
    mov edi, dword ptr [ebx + 0x18]
    mov ebp, dword ptr [ebx + 0x10]
    mov es, word ptr [ebx + 0x1e]
    mov fs, word ptr [ebx + 0x20]
    mov gs, word ptr [ebx + 0x22]
    mov ebx, dword ptr [ebx + 4]
    pop ds
    ret
interrupt_vectors:
    # Fixed three-byte interrupt slots selected by vector * 3.
    .set intxa_vector_index, 0
    .rept 256
      .if intxa_vector_index == 3
        int3
        nop # Fills the short INT3 slot to retain the common return position.
      .else
        int intxa_vector_index
      .endif
      ret
      .set intxa_vector_index, intxa_vector_index + 1
    .endr
ps_module_end:
