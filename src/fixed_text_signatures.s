# Reconstructed 2026-11-24 from the complete historical string operands.
# SIGNATURE_FIELD selects one four-character comparison field.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SIGNATURE_FIELD == 0
wad_iwad_header:
    .ascii "IWAD"
.endif

.if SIGNATURE_FIELD == 1
wave_format_chunk:
    .ascii "fmt "
.endif

.if SIGNATURE_FIELD == 2
wave_data_chunk:
    .ascii "data"
.endif

.if SIGNATURE_FIELD == 3
wave_container_type:
    .ascii "WAVE"
.endif

.if SIGNATURE_FIELD == 4
xmi_form_group:
    .ascii "FORM"
.endif

.if SIGNATURE_FIELD == 5
xmi_timbre_chunk:
    .ascii "TIMB"
.endif

ps_module_end:
