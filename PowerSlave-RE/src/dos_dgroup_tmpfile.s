# PowerSlave-RE reconstruction of typed DOS DGROUP data (2026-11-24).
# Open Watcom source comparisons are attributed in docs/DOS-DGROUP-NOTICE.txt.
# licenses/SYBASE-OPEN-WATCOM.txt contains the Sybase Open Watcom Public License 1.0.
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_tmpfile_start
.set ps_module_end, dg_tmpfile_end

dg_tmpfile_start:
    # Load offset 0x2956.

dg_tmpfnext:
    .byte 97

dg_tmpfile_end:
