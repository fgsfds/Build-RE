# Reconstructed d_getvec module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
_dos_getvect_:
    push ebx
    push ecx
    mov ebx, eax
    mov ah, byte ptr [__Extender]
    cmp ah, 2
    jb d_getvec_at_001d
    cmp ah, 8
    ja d_getvec_at_001d
    {noimm8s} mov eax, 0x2502
    mov cl, bl
    jmp d_getvec_at_0029
d_getvec_at_001d:
    mov eax, ebx
    {noimm8s} and eax, 0xff
    xor cl, cl
    or ah, 0x35
d_getvec_at_0029:
    push es
    int 0x21
    mov edx, es
    pop es
    mov eax, ebx
    pop ecx
    pop ebx
    ret
ps_module_end:
