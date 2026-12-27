#ifndef LOT7P_PROPLAY_H
#define LOT7P_PROPLAY_H

/* The prologue keeps two slots. The linked list ends at player -1. */
extern short lot7p_first_player, lot7p_local_player, lot7p_next_player[2];
extern long lot7p_player_x[2], lot7p_player_y[2], lot7p_player_z[2];
extern long lot7p_old_player_x[2], lot7p_old_player_y[2], lot7p_old_player_z[2];
extern long lot7p_view_pitch[2], lot7p_old_view_pitch[2];
extern long lot7p_map_zoom[2], lot7p_old_map_zoom[2];
extern short lot7p_player_angle[2], lot7p_old_player_angle[2];

void lot7p_show_prologue_screens(void);
void lot7p_update_prologue_tick(void);
int lot7p_prologue_sound_volume(long, long);
void lot7p_draw_prologue_view(short, long);

#endif
