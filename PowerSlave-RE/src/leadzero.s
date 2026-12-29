# Reconstructed leadzero module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__HasLeadingZero_:
    push edx
    sub esp, 8
    mov edx, dword ptr [eax]
    mov eax, dword ptr [eax + 4]
    mov dword ptr [esp], edx
    mov dword ptr [esp + 4], eax
    fld qword ptr [esp]
    fcomp qword ptr [__nullarea + 24924]
    fnstsw ax
    sahf
    jbe leadzero_at_0032
    fld1
    fcomp qword ptr [esp]
    fnstsw ax
    sahf
    jbe leadzero_at_0032
    {noimm8s} mov eax, 1
    add esp, 8
    pop edx
    ret
leadzero_at_0032:
    xor eax, eax
    add esp, 8
    pop edx
    ret
ps_module_end:
