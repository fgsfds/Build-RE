# Reconstructed chktty module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__chktty_:
    push ebx
    push ecx
    push edx
    mov edx, eax
    test byte ptr [eax + 0xd], 0x20
    jne chktty_at_002d
    mov eax, dword ptr [edx + 0x10]
    call isatty_
    test eax, eax
    je chktty_at_002d
    mov bl, byte ptr [edx + 0xd]
    or bl, 0x20
    mov byte ptr [edx + 0xd], bl
    test bl, 7
    jne chktty_at_002d
    mov cl, bl
    or cl, 2
    mov byte ptr [edx + 0xd], cl
chktty_at_002d:
    pop edx
    pop ecx
    pop ebx
    ret
ps_module_end:
