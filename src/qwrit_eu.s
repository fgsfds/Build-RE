# Reconstructed qwrit module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__qwrite_:
    push ecx
    push esi
    push edi
    push ebp
    sub esp, 4
    mov esi, eax
    mov ebp, edx
    mov edi, ebx
    call __IOMode_
    test al, 0x80
    je qwrit_at_0045
    mov al, 2
    mov ebx, esi
    xor edx, edx
    mov ah, 0x42
    mov ecx, edx
    shr ecx, 0x10
    int 0x21
    rcl dx, 1
    ror dx, 1
    shl edx, 0x10
    mov dx, ax
    mov dword ptr [esp], edx
    test edx, edx
    jge qwrit_at_0045
qwrit_at_0038:
    xor eax, eax
    mov ax, word ptr [esp]
    call __set_errno_dos_
    jmp qwrit_at_006c
qwrit_at_0045:
    mov ecx, edi
    mov edx, ebp
    mov ebx, esi
    mov ah, 0x40
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov dword ptr [esp], eax
    mov edx, eax
    test eax, eax
    jl qwrit_at_0038
    cmp eax, edi
    je qwrit_at_006a
    {noimm8s} mov eax, 0xc
    call __set_errno_
qwrit_at_006a:
    mov eax, edx
qwrit_at_006c:
    add esp, 4
    pop ebp
    pop edi
    pop esi
    pop ecx
    ret
ps_module_end:
