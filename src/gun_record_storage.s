# Restored 2026-11-24 from the proved DOS gun record-slot bounds.
# Each assembly instance fills the stored bytes after one typed prefix.
.code32
.text
.globl ps_module_start, ps_module_end

.equ bulletinfo_slot_size, 1 << 5
.equ bulletinfo_prefix_size, 20
.equ weaponinfo_slot_size, 1 << 6
.equ weaponinfo_prefix_size, 34

ps_module_start:
.if GUN_STORAGE_CLASS == 0
bulletinfo_initialized_slot_remainder:
    .zero bulletinfo_slot_size - bulletinfo_prefix_size
.elseif GUN_STORAGE_CLASS == 1
weaponinfo_initialized_slot_remainder:
    .zero weaponinfo_slot_size - weaponinfo_prefix_size
.else
    .error "invalid gun record storage class"
.endif
ps_module_end:
