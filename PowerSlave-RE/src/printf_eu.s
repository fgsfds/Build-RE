# Reconstructed printf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
printf_:
    push ebx
    push edx
    sub esp, 4
    lea eax, [esp + 0x14]
    mov ebx, esp
    mov edx, dword ptr [esp + 0x10]
    mov dword ptr [esp], eax
    {noimm8s} mov eax, OFFSET FLAT:___iob + 26
    call __fprtf_
    add esp, 4
    pop edx
    pop ebx
    ret
ps_module_end:
