; Spawn, roster, weapon, inventory and backdrop resets. Watcom puts
; the magazine table before resetplayerstats in retail and before
; resetweapons in the update. Include it at the original boundary.
bits 32
org START_ADDRESS

%define PART 1
%include "game_final_player_state.asm"
%define TABLE (GAME_UPDATE + 1)
%include "game_final_dispatch_tables.asm"
%include "game_final_player_updates.asm"
