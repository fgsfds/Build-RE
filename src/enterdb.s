# Restored enterdb runtime contribution; original Watcom register/stack ABI.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__EnterWVIDEO_:
    cmp byte ptr [WVIDEO_INSTALLED], 0
    je debugger_not_present
    and edx, 0xffff
    push edx
    push eax
    int3
    jmp debugger_return
# The debugger consumes this identifier after INT3; execution jumps past it.
wvideo_signature:
    .ascii "WVIDEO"
debugger_return:
    mov eax, 1
    add esp, 8
    ret
debugger_not_present:
    xor eax, eax
    ret
ps_module_end:
