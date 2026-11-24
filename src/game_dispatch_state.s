# Named lighting, recording and dispatch state, reconstructed from original consumers.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if GAME_DISPATCH_STATE_FIELD == 0
_bDoFlicks:
    .long 0
.elseif GAME_DISPATCH_STATE_FIELD == 1
_bDoGlows:
    .long 0
.elseif GAME_DISPATCH_STATE_FIELD == 2
_bTorch:
    .word 0
.elseif GAME_DISPATCH_STATE_FIELD == 3
_nFirstFlash:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 4
_nLastFlash:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 5
_nFlashDepth:
    .word 2
.elseif GAME_DISPATCH_STATE_FIELD == 6
_record_mode:
    .word 0
.elseif GAME_DISPATCH_STATE_FIELD == 7
_record_limit:
    .long -1
.elseif GAME_DISPATCH_STATE_FIELD == 8
_record_index:
    .long 16384
.elseif GAME_DISPATCH_STATE_FIELD == 9
_RunCount:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 10
_nRadialSpr:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 11
_nStackCount:
    .word 0
.elseif GAME_DISPATCH_STATE_FIELD == 12
_ChannelList:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 13
_ChannelLast:
    .word -1
.elseif GAME_DISPATCH_STATE_FIELD == 14
signal_run_dispatch_active:
    .word 0
.else
    .error "invalid game dispatch state field"
.endif
ps_module_end:
