# Reconstructed chipbug module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
verify_pentium_fdiv_bug_:
    sub esp, 0x10
    {noimm8s} mov dword ptr [esp + 8], 0xc0000000
    {noimm8s} mov dword ptr [esp + 0xc], 0x4150017e
    {noimm8s} mov dword ptr [esp], 0x80000000
    {noimm8s} mov dword ptr [esp + 4], 0x4147ffff
    xor eax, eax
    mov al, byte ptr [__real87]
    cmp eax, 3
    jl chipbug_at_0051
    fld qword ptr [esp + 8]
    fld st(0)
    fld qword ptr [esp]
    fxch st(1)
    fdiv st(1)
    fmulp st(1)
    fsubp st(1)
    fcomp qword ptr [__nullarea + 24916]
    fnstsw ax
    sahf
    jbe chipbug_at_0051
    or byte ptr [___chipbug], 1
chipbug_at_0051:
    add esp, 0x10
    ret
ps_module_end:
