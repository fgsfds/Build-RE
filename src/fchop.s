# Reconstructed fchop module; preserves original register and stack calling sequences.
.intel_syntax noprefix
.intel_mnemonic
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
__CHP:
    push eax
    wait
    fnstcw word ptr [esp]
    wait
    push dword ptr [esp]
    mov byte ptr [esp + 1], 0x1f
    fldcw word ptr [esp]
    frndint
    fldcw word ptr [esp + 4]
    wait
    lea esp, [esp + 8]
    ret
ps_module_end:
