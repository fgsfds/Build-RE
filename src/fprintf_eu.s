# Reconstructed fprintf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
fprintf_:
    push ebx
    push edx
    sub esp, 4
    lea eax, [esp + 0x18]
    mov ebx, esp
    mov edx, dword ptr [esp + 0x14]
    mov dword ptr [esp], eax
    mov eax, dword ptr [esp + 0x10]
    call __fprtf_
    add esp, 4
    pop edx
    pop ebx
    ret
ps_module_end:
