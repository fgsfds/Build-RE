# DOS null-function trap and retained BEGTEXT marker.
# Reconstructed 2026-11-24; source-family cstrt086.asm attribution and original
# notices: docs/DOS-DGROUP-NOTICE.txt; license: licenses/SYBASE-OPEN-WATCOM.txt.
# See docs/DOS-STUB-SOURCE.md. No instruction bytes are emitted as data.
.code16
.text
.globl ps_module_start, ps_module_end
.set ps_module_start, dos_null_function_trap

dos_null_function_trap:
    int3
    jmp dos_null_function_trap

# The four NOPs retain a public marker at CS:3 and make BEGTEXT at least four
# bytes long, as declared by the Watcom startup source. Startup references it.
dos_begtext_anchor:
    nop
    nop
    nop
    nop
    .balign 2, 0
ps_module_end:
