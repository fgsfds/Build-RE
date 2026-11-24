# PowerSlave-RE reconstruction of typed DOS DGROUP data (2026-11-24).
# Open Watcom source comparisons are attributed in docs/DOS-DGROUP-NOTICE.txt.
# licenses/SYBASE-OPEN-WATCOM.txt contains the Sybase Open Watcom Public License 1.0.
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_stream_head_start
.set ps_module_end, dg_stream_head_end

dg_stream_head_start:
    # Load offset 0x2959.

dg_force_open_streams:
    .word ds_offset_active_stream_list

dg_iob_contribution_alignment:
    .zero 1

dg_stream_head_end:
