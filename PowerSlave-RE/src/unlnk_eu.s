# Reconstructed unlnk module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
unlink_:
    push edx
    mov edx, eax
    mov ah, 0x41
    int 0x21
    rcl eax, 1
    ror eax, 1
    mov edx, eax
    test eax, eax
    jge unlnk_at_001d
    xor eax, eax
    mov ax, dx
    call __set_errno_dos_
    pop edx
    ret
unlnk_at_001d:
    xor eax, eax
    pop edx
    ret
ps_module_end:
