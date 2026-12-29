# Reconstructed error386 module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__doserror_:
    jae error386_at_0010
    {noimm8s} and eax, 0xffff
    push eax
    call __set_errno_dos_
    pop eax
    jmp error386_at_0012
error386_at_0010:
    sub eax, eax
error386_at_0012:
    ret
ps_module_end:
