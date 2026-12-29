#ifndef RDH_LEVEL_H
#define RDH_LEVEL_H

/* Each compiled level name occupies 32 characters and a terminator. */
extern char level_names[44][33], board_filename[128];
extern short which_palookup, lastlevel;
extern char user_map_text[], last_level_text[], last_level_name[], entering_text[];
extern char loading_text[], endgame_map[], map_error[], abort_text[];

#endif
