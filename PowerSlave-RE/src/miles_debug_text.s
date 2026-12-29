# Restored from original fprintf indentation/version and INI comparison paths.
.code32
.text
.globl ps_module_start, ps_module_end
.equ AIL_TRACE_INDENT_MARKER, 0xfa
ps_module_start:
.if MILES_DEBUG_TEXT_FIELD == 0
ail_trace_indentation:
    .byte AIL_TRACE_INDENT_MARKER
    .byte 0
.elseif MILES_DEBUG_TEXT_FIELD == 1
ail_reported_version:
    .asciz "3.02"
.elseif MILES_DEBUG_TEXT_FIELD == 2
ail_irq_configuration_key:
    .asciz "IRQ"
.else
    .error "Unknown Miles debug text field"
.endif
ps_module_end:
