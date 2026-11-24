# Reconstructed floor module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
floor_:
    push ebp
    mov ebp, esp
    push eax
    push ebx
    push edx
    sub esp, 8
    lea eax, [ebp - 0x14]
    push eax
    mov edx, dword ptr [ebp + 0xc]
    push edx
    mov ebx, dword ptr [ebp + 8]
    push ebx
    call modf_
    fldz
    fcompp
    fnstsw ax
    sahf
    jbe floor_at_002f
    fld qword ptr [ebp - 0x14]
    fadd qword ptr [__nullarea + 24940]
    fstp qword ptr [ebp - 0x14]
floor_at_002f:
    fld qword ptr [ebp - 0x14]
    lea esp, [ebp - 0xc]
    pop edx
    pop ebx
    pop eax
    pop ebp
    {noimm8s} ret 8
    # Regenerate zero-filled link alignment to the next 2-byte boundary.
    .zero (-(CODE_ORG + (. - ps_module_start))) & 1
ps_module_end:
