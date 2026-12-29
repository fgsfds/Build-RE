# Restored stack_selector runtime contribution; original Watcom register/stack ABI.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
initialize_stack_selector:
    data16
    mov word ptr [SAVED_STACK_SELECTOR], ss
    ret
ps_module_end:
