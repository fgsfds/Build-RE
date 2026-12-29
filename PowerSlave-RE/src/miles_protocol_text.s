# Restored 2026-11-24 from the pinned original Miles DOS operands.
# Each assembly instance emits one complete consumer-proved field.
# See docs/MILES-PROTOCOL-DATA.md for caller and attribution details.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if MILES_PROTOCOL_TEXT_FIELD == 0
dig_driver_allocation_failed:
    .asciz "Could not allocate memory for driver\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 1
dig_driver_type_required:
    .asciz ".DIG driver required\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 2
dig_hardware_missing:
    .asciz "Digital sound hardware not found\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 3
dig_dma_allocation_failed:
    .asciz "Could not allocate DMA buffers\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 4
dig_sample_allocation_failed:
    .asciz "Could not allocate SAMPLE structures\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 5
dig_timer_handles_exhausted:
    .asciz "Out of timer handles\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 6
dig_driver_file_missing:
    .asciz "Driver file not found\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 7
dig_ini_path:
    .asciz "DIG.INI"
.elseif MILES_PROTOCOL_TEXT_FIELD == 8
dig_sample_handles_exhausted:
    .asciz "Out of sample handles\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 9
xmi_catalog_group_tag:
    .ascii "CAT "
.elseif MILES_PROTOCOL_TEXT_FIELD == 10
xmi_group_type:
    .ascii "XMID"
.elseif MILES_PROTOCOL_TEXT_FIELD == 11
xmi_note_queue_overflow:
    .asciz "Internal note queue overflow\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 12
xmi_driver_allocation_failed:
    .asciz "Could not allocate memory for driver\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 13
xmi_driver_type_required:
    .asciz ".MDI driver required\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 14
xmi_hardware_missing:
    .asciz "XMIDI sound hardware not found\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 15
xmi_sequence_allocation_failed:
    .asciz "Could not allocate SEQUENCE structures\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 16
xmi_driver_file_missing:
    .asciz "Driver file not found\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 17
xmi_ini_path:
    .asciz "MDI.INI"
.elseif MILES_PROTOCOL_TEXT_FIELD == 18
xmi_sequence_handles_exhausted:
    .asciz "Out of sequence handles\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 19
xmi_sequence_invalid:
    .asciz "Invalid XMIDI sequence\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 20
xmi_branch_chunk_tag:
    .ascii "RBRN"
.elseif MILES_PROTOCOL_TEXT_FIELD == 21
xmi_event_chunk_tag:
    .ascii "EVNT"
.elseif MILES_PROTOCOL_TEXT_FIELD == 22
xmi_timbre_list_unavailable:
    .asciz "No timbres loaded\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 23
xmi_init_timbre_install_failed:
    .asciz "Driver could not install timbre bank %u, patch %u\n"
.elseif MILES_PROTOCOL_TEXT_FIELD == 24
xmi_api_timbre_install_failed:
    .asciz "Driver could not install timbre bank %u, patch %u\n"
.else
    .error "invalid Miles protocol text field"
.endif
ps_module_end:
