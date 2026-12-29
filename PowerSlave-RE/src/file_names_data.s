# Reconstructed 2026-11-24 from the bounded DOS file-handle pointer table.
.equ file_name_slot_count, 20
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
_FileNames:
    .fill file_name_slot_count, 4, 0  # Null ASCIIZ pointers.
ps_module_end:
