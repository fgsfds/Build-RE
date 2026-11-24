# Reconstructed 2026-11-24 from the named SoundFiles basenames.
# SOUND_TEXT_GROUP selects a proven contiguous ASCIIZ group.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if SOUND_TEXT_GROUP == 0
sound_file_res:
    .asciz "res"
sound_file_drum4:
    .asciz "drum4"
.endif

.if SOUND_TEXT_GROUP == 1
sound_file_ra_on:
    .asciz "ra_on"
.endif

.if SOUND_TEXT_GROUP == 2
sound_file_mana1:
    .asciz "mana1"
sound_file_mana2:
    .asciz "mana2"
sound_file_ammo:
    .asciz "ammo"
.endif

.if SOUND_TEXT_GROUP == 3
sound_file_alarm:
    .asciz "alarm"
sound_file_tick1:
    .asciz "tick1"
.endif

.if SOUND_TEXT_GROUP == 4
sound_file_dr_alin1:
    .asciz "dr_alin1"
.endif

ps_module_end:
