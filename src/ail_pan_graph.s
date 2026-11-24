# Reconstructed 2026-11-24 from AILSS mixer and lock/unlock consumers.
.code32
.text
.globl ps_module_start, ps_module_end

.equ pan_position_count, 128
.equ pan_full_gain, 128
.equ pan_center, (pan_position_count - 1) / 2

ps_module_start:
_pan_graph:
    .set pan_position, 0
    .rept pan_position_count
        .if pan_position < pan_center
            .byte 2 * pan_position
        .else
            .byte pan_full_gain
        .endif
        .set pan_position, pan_position + 1
    .endr
ps_module_end:
