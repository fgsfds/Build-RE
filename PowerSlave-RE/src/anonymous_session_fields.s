# Restored 2026-11-24 from complete typed original consumer operands.
# See docs/ANONYMOUS-SESSION-NOTICE.txt for the portable timing reference.
.code32
.text
.globl ps_module_start, ps_module_end

ps_module_start:
.if ANONYMOUS_SESSION_GROUP == 0
frame_statistics_tick:
    .short 0
.elseif ANONYMOUS_SESSION_GROUP == 1
head_sector_dim_countdown:
    .short 0
head_tile_variant_countdown:
    .short 0
head_tile_variant_bias:
    .short 0
head_tile_frame_countdown:
    .short 10
.elseif ANONYMOUS_SESSION_GROUP == 2
cd_playback_reentry_guard:
    .short 0
.elseif ANONYMOUS_SESSION_GROUP == 3
uart_modem_status_cache:
    .byte 0
.else
    .error "invalid anonymous session field group"
.endif
ps_module_end:
