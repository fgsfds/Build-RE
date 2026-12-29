# Reconstructed dosret module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_dosret0_:
    test edx, edx
    jne _dosretax_
    xor eax, eax
dosret_at_0006:
    ret
_dosretax_:
    test edx, edx
    je dosret_at_0006
__set_errno_dos_:
    push ebx
    push edx
    mov ebx, eax
    mov dl, al
    xor eax, eax
    mov al, bl
    call __set_doserrno_
    {noimm8s} cmp ebx, 0x100
    jae dosret_at_0065
    xor eax, eax
    mov al, byte ptr [__osmajor]
    cmp eax, 3
    jl dosret_at_004b
    xor ebx, ebx
    mov bl, dl
    cmp ebx, 0x50
    jne dosret_at_003b
    mov dl, 0xe
    jmp dosret_at_004b
dosret_at_003b:
    cmp ebx, 0x22
    jl dosret_at_0044
    mov dl, 0x13
    jmp dosret_at_004b
dosret_at_0044:
    cmp ebx, 0x20
    jl dosret_at_004b
    mov dl, 5
dosret_at_004b:
    xor eax, eax
    mov al, dl
    cmp eax, 0x13
    jle dosret_at_0056
    mov dl, 0x13
dosret_at_0056:
    xor ebx, ebx
    mov bl, dl
    mov eax, dword ptr [ebx + ___abort + 1]
    sar eax, 0x18
    jmp dosret_at_006f
dosret_at_0065:
    mov eax, ebx
    shr eax, 8
    {noimm8s} and eax, 0xff
dosret_at_006f:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ebx
    ret
ps_module_end:
