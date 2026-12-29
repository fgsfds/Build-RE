# Restored 2026-11-24 from the exact original control diagnostic operands.
# The related MACT386 object corroborates each complete literal and receiver.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if CONTROL_DIAGNOSTIC_FIELD == 0
control_button_out_of_range:
    .asciz "CONTROL_MapButton : button %d out of valid range for %d buttons."
.elseif CONTROL_DIAGNOSTIC_FIELD == 1
control_mouse_present:
    .asciz "CONTROL_Startup: Mouse Present\n"
.else
    .error "invalid control diagnostic field"
.endif
ps_module_end:
