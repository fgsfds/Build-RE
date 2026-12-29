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
    ret
_dosretax_:
    test edx, edx
    jne __set_errno_dos_
    ret
__set_errno_dos_:
    push ebx
    push edx
    mov edx, eax
    mov bl, al
    xor eax, eax
    mov al, dl
    call __set_doserrno_
    {noimm8s} cmp edx, 0x100
    jae dosret_at_005b
    cmp byte ptr [__osmajor], 3
    jb dosret_at_0045
    cmp dl, 0x50
    jne dosret_at_0035
    mov bl, 0xe
    jmp dosret_at_0045
dosret_at_0035:
    cmp dl, 0x22
    jb dosret_at_003e
    mov bl, 0x13
    jmp dosret_at_0045
dosret_at_003e:
    cmp dl, 0x20
    jb dosret_at_0045
    mov bl, 5
dosret_at_0045:
    cmp bl, 0x13
    jbe dosret_at_004c
    mov bl, 0x13
dosret_at_004c:
    xor edx, edx
    mov dl, bl
    mov eax, dword ptr [edx + ___abort + 1]
    sar eax, 0x18
    jmp dosret_at_0065
dosret_at_005b:
    mov eax, edx
    shr eax, 8
    {noimm8s} and eax, 0xff
dosret_at_0065:
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    pop edx
    pop ebx
    ret
ps_module_end:
