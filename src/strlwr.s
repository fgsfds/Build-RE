# Reconstructed strlwr module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_strlwr_:
    push ebx
    push edx
    mov ebx, eax
strlwr_at_0004:
    mov dl, byte ptr [eax]
    test dl, dl
    je strlwr_at_001a
    sub dl, 0x41
    cmp dl, 0x19
    ja strlwr_at_0017
    add dl, 0x61
    mov byte ptr [eax], dl
strlwr_at_0017:
    inc eax
    jmp strlwr_at_0004
strlwr_at_001a:
    mov eax, ebx
    pop edx
    pop ebx
    ret
ps_module_end:
