# Reconstructed assert module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__assert_:
    test eax, eax
    jne assert_at_001e
    push ecx
    push ebx
    push edx
    {noimm8s} push OFFSET FLAT:__nullarea + 25472
    {noimm8s} push OFFSET FLAT:___iob + 52
    call fprintf_
    add esp, 0x14
    {disp32} jmp abort_
assert_at_001e:
    ret
ps_module_end:
