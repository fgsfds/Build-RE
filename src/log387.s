# GNU-safe aliases IF_AT_* retain the addresses of Watcom IF@* intrinsics.
# Reconstructed log387 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
IF_AT_DLOG:
    mov al, 0xa
log387_at_0002:
    ftst
    push ebp
    mov ebp, esp
    sub esp, 0x10
    wait
    fnstsw word ptr [ebp - 0x10]
    wait
    mov ah, byte ptr [ebp - 0xf]
    sahf
    ja log387_at_0027
    mov dword ptr [ebp - 8], eax
    fstp qword ptr [ebp - 0x10]
    mov dword ptr [ebp - 4], edx
    call __log87_err_
    mov al, 1
    jmp log387_at_003f
log387_at_0027:
    cmp al, 0xb
    jne log387_at_002f
    fldlg2
    jmp log387_at_0039
log387_at_002f:
    cmp al, 9
    jne log387_at_0037
    fld1
    jmp log387_at_0039
log387_at_0037:
    fldln2
log387_at_0039:
    fxch st(1)
    fyl2x
    mov al, 0
log387_at_003f:
    mov esp, ebp
    pop ebp
    ret
IF_AT_DLOG2:
    mov al, 9
    jmp log387_at_0002
IF_AT_DLOG10:
    mov al, 0xb
    jmp log387_at_0002
log_:
    fld qword ptr [esp + 4]
    call IF_AT_DLOG
    {noimm8s} ret 8
log10_:
    fld qword ptr [esp + 4]
    call IF_AT_DLOG10
    {noimm8s} ret 8
log2_:
    fld qword ptr [esp + 4]
    call IF_AT_DLOG2
    {noimm8s} ret 8
ps_module_end:
