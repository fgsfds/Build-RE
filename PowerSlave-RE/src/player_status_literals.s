# Restored 2026-11-24 from the original player status and deity-mode paths.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if PLAYER_STATUS_FIELD == 0
weapon_power_expiry_notice:
    .asciz "Weapon power is about to expire"
.elseif PLAYER_STATUS_FIELD == 1
invisibility_expiry_notice:
    .asciz "Invisibility is about to expire"
.elseif PLAYER_STATUS_FIELD == 2
invincibility_expiry_notice:
    .asciz "Invincibility is about to expire"
.elseif PLAYER_STATUS_FIELD == 3
mask_expiry_notice:
    .asciz "Mask is about to expire"
.elseif PLAYER_STATUS_FIELD == 4
deity_mode_off:
    .asciz "OFF"
.elseif PLAYER_STATUS_FIELD == 5
deity_mode_on:
    .asciz "ON"
.else
    .error "Unknown player status literal"
.endif
ps_module_end:
