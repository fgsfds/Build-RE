# Reconstructed 386inite module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__init_387_emulator:
    {disp32} jmp __sys_init_387_emulator
__fini_387_emulator:
    {disp32} jmp __sys_fini_387_emulator
ps_module_end:
