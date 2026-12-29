# Restored 2026-11-24 from the original September sector-switch status path.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
switch_missing_door_key_message:
    .asciz "You do not have the key for this door"
ps_module_end:
