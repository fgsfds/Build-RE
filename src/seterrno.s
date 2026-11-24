# Reconstructed seterrno module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__set_EDOM_:
    {noimm8s} mov eax, 0xd
__set_errno_:
    push edx
    mov edx, eax
    call __get_errno_ptr_
    mov dword ptr [eax], edx
    pop edx
    ret
__set_ERANGE_:
    {noimm8s} mov eax, 0xe
    jmp __set_errno_
__set_EINVAL_:
    {noimm8s} mov eax, 9
    call __set_errno_
    {noimm8s} mov eax, 0xffffffff
    ret
__set_doserrno_:
    push edx
    mov edx, eax
    call __get_doserrno_ptr_
    mov dword ptr [eax], edx
    pop edx
    ret
__FPE_exception_:
    call dword ptr [__FPE_handler]
    ret
ps_module_end:
