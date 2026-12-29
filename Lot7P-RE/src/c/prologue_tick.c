#include "proplay.h"

extern unsigned long lot7p_animation_clock;
extern unsigned char lot7p_tick_step, lot7p_previous_tick_step;

extern void lot7p_update_prologue_player(short);
#pragma aux lot7p_update_prologue_player parm [eax] modify exact [eax]
extern void lot7p_animation_advance(int);
#pragma aux lot7p_animation_advance parm [eax] modify exact [eax]
extern void lot7p_update_prologue_sectors(void);
#pragma aux lot7p_update_prologue_sectors modify exact [eax]

/* Snapshot every view before advancing any player. */
void lot7p_update_prologue_tick(void)
{
    short i;
    i = lot7p_first_player;
    for (;;) {
        if (i == -1)
            break;
        lot7p_old_player_x[i] = lot7p_player_x[i];
        lot7p_old_player_y[i] = lot7p_player_y[i];
        lot7p_old_player_z[i] = lot7p_player_z[i];
        lot7p_old_view_pitch[i] = lot7p_view_pitch[i];
        lot7p_old_player_angle[i] = lot7p_player_angle[i];
        lot7p_old_map_zoom[i] = lot7p_map_zoom[i];
        i = lot7p_next_player[i];
    }
    lot7p_animation_clock += lot7p_tick_step;
    i = lot7p_first_player;
    for (;;) {
        if (i == -1)
            break;
        lot7p_update_prologue_player(i);
        i = lot7p_next_player[i];
    }
    lot7p_animation_advance(lot7p_tick_step);
    lot7p_update_prologue_sectors();
    lot7p_previous_tick_step = lot7p_tick_step;
    lot7p_tick_step = 0;
}

/* The original compares the wrapped squared distance as signed. */
int lot7p_prologue_sound_volume(long x, long y)
{
    unsigned long dx, dy;
    long distance;
    dx = (unsigned long)lot7p_player_x[lot7p_local_player] - x;
    dx *= dx;
    dy = (unsigned long)lot7p_player_y[lot7p_local_player] - y;
    distance = dx + dy * dy;
    if (distance < 0x200000)
        return 255;
    return 1023 / ((distance >> 21) + 4);
}
