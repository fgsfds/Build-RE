# Restored 2026-11-24 from named stored net.c and serial.c scalars.
# Each assembly instance corresponds to one proved original field.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if NETWORK_SCALAR_FIELD == 0
_bDone:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 1
_nNodes:
    .short 2
.elseif NETWORK_SCALAR_FIELD == 2
_bNetInitted:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 3
_nHostNode:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 4
_nNetMoveFrames:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 5
_bFirstNetMove:
    .short 1
.elseif NETWORK_SCALAR_FIELD == 6
_nLastNode:
    .short -1
.elseif NETWORK_SCALAR_FIELD == 7
_nPacketProbs:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 8
_ser_start:
    .short -1
.elseif NETWORK_SCALAR_FIELD == 9
_char_ready:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 10
_bPortOpened:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 11
_lowmem_seg:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 12
_bSlowPort:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 13
_bSendBye:
    .short 0
.elseif NETWORK_SCALAR_FIELD == 14
_chpush:
    .long -1
.else
    .error "invalid network scalar field"
.endif
ps_module_end:
