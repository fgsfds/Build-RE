# Reconstructed 2026-11-24 from AILA consumers and independently archived OMF allocation records.
# AILA_DATA_GROUP selects an independently proved data extent.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if AILA_DATA_GROUP == 0
aila_timer_callbacks:
    .fill 15, 4, 0
.endif

.if AILA_DATA_GROUP == 1
aila_timer_status:
    .fill 16, 4, 0
aila_timer_elapsed:
    .fill 16, 4, 0
aila_timer_period:
    .fill 16, 4, 0
aila_timer_pending:
    .fill 16, 4, 0
aila_timer_user_values:
    .fill 15, 4, 0
.endif

.if AILA_DATA_GROUP == 2
aila_saved_irq8_offset:
    .long 0
aila_saved_irq8_selector:
    .word 0
aila_saved_real_irq8_vector:
    .word 0, 0  # Far offset and segment.
aila_pit_divisor:
    .long 0
aila_pit_period:
    .long 0
aila_timer_active_depth:
    .long 0
aila_api_lock_depth:
    .long 0
aila_data_selector:
    .word 0
aila_thunk_irq_number:
    .long 0
aila_thunk_saved_vector_selector:
    .long 0
aila_thunk_saved_vector_offset:
    .long 0
.endif

.if AILA_DATA_GROUP == 3
aila_use16_thunk_stack:
    .fill 512, 1, 0
aila_use16_thunk_stack_top:
.endif

.if AILA_DATA_GROUP == 4
aila_timer_irq_stack_top:
aila_saved_timer_stack_selector:
    .word 0
.endif

.if AILA_DATA_GROUP == 5
aila_saved_timer_stack_pointer:
    .long 0
.endif

# The original sixteen-dword banks include these two reserved entries.
.if AILA_DATA_GROUP == 6
aila_reserved_callback_slot:
    .long 0
.endif

.if AILA_DATA_GROUP == 7
aila_reserved_callback_user_value:
    .long 0
.endif

# These allocations have no original OMF data record. Reproduce linker fill,
# without claiming a recovered SDK declaration or a USE32 stack lower bound.
.if AILA_DATA_GROUP == 8
aila_private_uninitialized_timer_reserve:
    .space 2048, 0
aila_private_uninitialized_timer_reserve_end:
.endif

.if AILA_DATA_GROUP == 9
aila_saved_timer_stack_alignment:
    .space 2, 0
.endif

ps_module_end:
