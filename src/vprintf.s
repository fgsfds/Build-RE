# Reconstructed vprintf module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
vprintf_:
    push ebx
    push ecx
    mov ebx, eax
    mov ecx, edx
    {noimm8s} mov eax, OFFSET FLAT:___iob + 26
    mov edx, ebx
    mov ebx, ecx
    call __fprtf_
    pop ecx
    pop ebx
    ret
ps_module_end:
