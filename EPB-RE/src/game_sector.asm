; Sector helpers. Watcom places the 12-way under-operator table
; immediately after isadoorwall and before the alignment to 16 bytes.
bits 32
org START_ADDRESS

%define PART 7
%include "game_final_player_updates.asm"
%define TABLE (GAME_UPDATE + 2)
%include "game_final_dispatch_tables.asm"
%define SECTOR_PART 1
%include "game_final_dispatch_handlers.asm"
