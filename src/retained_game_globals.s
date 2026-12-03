# Named game and engine Object-3 DATA globals verified by Watcom debug symbols.
# RETAINED_GAME_GLOBAL selects one initialized scalar field.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if RETAINED_GAME_GLOBAL == 0
_debugfp:
    .long 0
.elseif RETAINED_GAME_GLOBAL == 1
_vcrfile:
    .long 0
.elseif RETAINED_GAME_GLOBAL == 2
_bSyncNet:
    .word 1
.elseif RETAINED_GAME_GLOBAL == 3
_ScorpSprite:
    .word -1
.elseif RETAINED_GAME_GLOBAL == 4
_nBeforeScene_tail:
    .word 0
.elseif RETAINED_GAME_GLOBAL == 5
_temp:
    .word 0
.elseif RETAINED_GAME_GLOBAL == 6
_socket:
    .long 0x4545
.elseif RETAINED_GAME_GLOBAL == 7
_Moves:
    .word 0
.elseif RETAINED_GAME_GLOBAL == 8
_tsengdriver:
    .byte 0
.else
    .error "Unknown retained game global"
.endif
ps_module_end:
