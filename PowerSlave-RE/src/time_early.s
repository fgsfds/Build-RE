# Reconstructed time module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
time_:
    push ebx
    push edx
    sub esp, 0x24
    mov edx, eax
    mov eax, esp
    call __getctime_
    {noimm8s} cmp eax, 0x1f4
    jl time_at_0018
    inc dword ptr [esp]
time_at_0018:
    mov eax, esp
    call mktime_
    mov ebx, eax
    test edx, edx
    je time_at_0027
    mov dword ptr [edx], eax
time_at_0027:
    add esp, 0x24
    pop edx
    pop ebx
    ret
    # Regenerate zero-filled link alignment to the next 4-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 3
ps_module_end:
