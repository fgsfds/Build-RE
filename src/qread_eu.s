# Reconstructed qread module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__qread_:
    push ecx
    mov ecx, ebx
    mov ebx, eax
    mov ah, 0x3f
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    test eax, eax
    jge qread_at_001d
    xor eax, eax
    mov ax, dx
    call __set_errno_dos_
qread_at_001d:
    pop ecx
    ret
ps_module_end:
