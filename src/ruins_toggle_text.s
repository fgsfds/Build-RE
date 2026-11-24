# Restored 2026-11-24 from the original slip-mode status formatting path.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if RUINS_TOGGLE_FIELD == 0
slip_mode_on_text:
    .asciz "ON"
.elseif RUINS_TOGGLE_FIELD == 1
slip_mode_off_text:
    .asciz "OFF"
.else
    .error "Unknown slip mode text field"
.endif
ps_module_end:
