# Restored 2026-11-24 from DOS Paul module fields and consumers.
# PCExhumed menu.cpp corroborates the shared initializers and key names.
# See docs/PAUL-PRIVATE-NOTICE.txt for source attribution and licenses.
.code32
.text
.globl ps_module_start, ps_module_end

.equ sc_N, 0x31
.equ sc_L, 0x26
.equ sc_M, 0x32
.equ sc_V, 0x2f
.equ sc_Q, 0x10
.equ sc_None, 0x0

ps_module_start:
_SavePosition:
    .short -1
_lockbyte4092:
    .byte 0
_nRandom:
    .long 0x41c6167e
random_mix_countdown:
    .long 31
energy_update_countdown:
    .short 0
plasma_active_tile:
    .short 4092
plasma_sprite_frame:
    .long 0
_nMenuKeys:
    .short sc_N, sc_L, sc_M, sc_V, sc_Q, sc_None
ps_module_end:
