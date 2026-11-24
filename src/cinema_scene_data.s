# Reconstructed 2026-11-24 from the DOS cinematic scene selectors.
# CINEMA_SCENE_GROUP selects the before or after/failure contribution.
.code32
.text
.globl ps_module_start, ps_module_end

.equ NO_CINEMATIC, 0

ps_module_start:
.if CINEMA_SCENE_GROUP == 0
_nBeforeScene:
    .word NO_CINEMATIC  # Level 1
    .word NO_CINEMATIC  # Level 2
    .word NO_CINEMATIC  # Level 3
    .word NO_CINEMATIC  # Level 4
    .word 3  # Level 5
    .word NO_CINEMATIC  # Level 6
    .word NO_CINEMATIC  # Level 7
    .word NO_CINEMATIC  # Level 8
    .word NO_CINEMATIC  # Level 9
    .word NO_CINEMATIC  # Level 10
    .word 1  # Level 11
    .word NO_CINEMATIC  # Level 12
    .word NO_CINEMATIC  # Level 13
    .word NO_CINEMATIC  # Level 14
    .word NO_CINEMATIC  # Level 15
    .word NO_CINEMATIC  # Level 16
    .word NO_CINEMATIC  # Level 17
    .word NO_CINEMATIC  # Level 18
    .word NO_CINEMATIC  # Level 19
.endif
.if CINEMA_SCENE_GROUP == 1
_nAfterScene:
    .word NO_CINEMATIC  # Level 1
    .word NO_CINEMATIC  # Level 2
    .word NO_CINEMATIC  # Level 3
    .word NO_CINEMATIC  # Level 4
    .word NO_CINEMATIC  # Level 5
    .word NO_CINEMATIC  # Level 6
    .word NO_CINEMATIC  # Level 7
    .word NO_CINEMATIC  # Level 8
    .word NO_CINEMATIC  # Level 9
    .word 5  # Level 10
    .word NO_CINEMATIC  # Level 11
    .word NO_CINEMATIC  # Level 12
    .word NO_CINEMATIC  # Level 13
    .word NO_CINEMATIC  # Level 14
    .word 7  # Level 15
    .word NO_CINEMATIC  # Level 16
    .word NO_CINEMATIC  # Level 17
    .word NO_CINEMATIC  # Level 18
    .word NO_CINEMATIC  # Level 19
    .word 6  # Level 20
failed_final_scene:
    .word 4
.endif
ps_module_end:
