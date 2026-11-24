# PowerSlave-RE reconstruction of typed DOS DGROUP data.
# Reconstructed 2026-11-24. See docs/DOS-DGROUP.md and DOS-DGROUP-NOTICE.txt.
# Source-family license: licenses/SYBASE-OPEN-WATCOM.txt (Sybase Open Watcom Public License 1.0).
.code16
.text

.globl ps_module_start, ps_module_end
.set ps_module_start, dg_file_mode_start
.set ps_module_end, dg_file_mode_end

.equ dg_o_text, 0x0100

dg_file_mode_start:
    # Load offset 0x2957.

dg_file_translation_mode:
    .word dg_o_text

dg_file_mode_end:
