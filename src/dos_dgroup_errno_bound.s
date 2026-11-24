# PowerSlave-RE reconstruction of typed DOS DGROUP data (2026-11-24).
# Open Watcom source comparisons are attributed in docs/DOS-DGROUP-NOTICE.txt.
# licenses/SYBASE-OPEN-WATCOM.txt contains the Sybase Open Watcom Public License 1.0.
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_errno_bound_start
.set ps_module_end, dg_errno_bound_end

dg_errno_bound_start:
    # Load offset 0x27e2.

dg_sys_nerr:
    .word 0xf

dg_errno_bound_end:
