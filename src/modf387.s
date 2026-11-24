# Reconstructed modf387 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
modf_:
    push eax
    fld qword ptr [esp + 8]
    fld st(0)
    call __CHP
    fsub st(1), st(0)
    mov eax, dword ptr [esp + 0x10]
    fstp qword ptr [eax]
    pop eax
    wait
    {noimm8s} ret 0xc
ps_module_end:
