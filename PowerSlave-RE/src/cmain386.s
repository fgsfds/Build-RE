# Reconstructed cmain386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CMain:
    push edx
    push ebp
    mov ebp, esp
    mov edx, dword ptr [__ASTACKSIZ]
    add edx, 3
    and dl, 0xfc
    call stackavail_
    cmp edx, eax
    jae cmain386_at_0021
    mov eax, edx
    sub esp, eax
    mov eax, esp
    jmp cmain386_at_0023
cmain386_at_0021:
    xor eax, eax
cmain386_at_0023:
    mov edx, dword ptr [__ASTACKSIZ]
    add eax, edx
    mov dword ptr [__ASTACKPTR], eax
    call __CommonInit_
    mov edx, dword ptr [____Argv]
    mov eax, dword ptr [____Argc]
    call main_
    call exit_
    mov esp, ebp
    pop ebp
    pop edx
    ret
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
