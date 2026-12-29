# Named DOS input state, reconstructed from debug symbols and full-width consumers.
.code32
.text
.globl ps_module_start, ps_module_end
ps_module_start:
.if INPUT_STATE_FIELD == 0
_nLocalPlayer:
    .long 0
.elseif INPUT_STATE_FIELD == 1
_nNetPlayerCount:
    .long 0
.elseif INPUT_STATE_FIELD == 2
_nNetMoves:
    .long 0
.elseif INPUT_STATE_FIELD == 3
_lLocalButtons:
    .long 0
.elseif INPUT_STATE_FIELD == 4
_lLocalCodes:
    .long 0
.elseif INPUT_STATE_FIELD == 5
_nInputStack:
    .word 0
.elseif INPUT_STATE_FIELD == 6
_lStartupTime:
    .long 0
.else
    .error "invalid input state field"
.endif
ps_module_end:
