# Reconstructed 2026-11-24 from the XMIDI chunk fields and DOS consumers.
# Format evidence and attribution: docs/XMIDI-TIMBRE-NOTICE.txt.
.code32
.text
.globl ps_module_start, ps_module_end

.equ TIMBRE_COUNT, 1
.equ TIMBRE_COUNT_SIZE, 2
.equ TIMBRE_ENTRY_SIZE, 2
.equ TIMBRE_PAYLOAD_SIZE, TIMBRE_COUNT_SIZE + TIMBRE_COUNT * TIMBRE_ENTRY_SIZE

ps_module_start:
timbre_chunk_tag:
    .ascii "TIMB"
timbre_payload_length:
    .byte (TIMBRE_PAYLOAD_SIZE >> 24) & 255
    .byte (TIMBRE_PAYLOAD_SIZE >> 16) & 255
    .byte (TIMBRE_PAYLOAD_SIZE >> 8) & 255
    .byte TIMBRE_PAYLOAD_SIZE & 255
timbre_count:
    .word TIMBRE_COUNT
timbre_patch:
    .byte 255  # Replaced by the caller's patch.
timbre_bank:
    .byte 255  # Replaced by the caller's bank.
ps_module_end:
