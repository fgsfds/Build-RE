; Watcom emits two dispatch tables in this object. Keep both tables
; and the alignment before their functions in their original order.
bits 32
org START_ADDRESS

%define PART 7
%include "game_final_player_updates.asm"

%define TABLE (GAME_UPDATE + 2)
%include "game_final_dispatch_tables.asm"
%define SECTOR_UNIT
%include "game_final_dispatch_handlers.asm"

%undef TABLE
%define TABLE (GAME_UPDATE + 3)
%include "game_final_dispatch_tables.asm"
%define OPERATOR_PART 1
%include "game_final_actor_handlers.asm"
