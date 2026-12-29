#include "maptypes.h"
#include "proplay.h"

extern unsigned char lot7p_view_mode[2];
extern short lot7p_player_sector[2], lot7p_overlay_gate[2];
extern short lot7p_overlay_started;
extern unsigned long lot7p_game_clock, lot7p_overlay_start;
extern volatile long lot7p_overlay_elapsed;
extern unsigned short lot7p_interface_state, lot7p_interface_mode;
extern short lot7p_tag_81_count, lot7p_tag_82_count;

extern void lot7p_draw_rooms(long, long, long, short, long, short *);
#pragma aux lot7p_draw_rooms modify exact [eax ebx ecx edx]
extern void lot7p_draw_masks(void);
#pragma aux lot7p_draw_masks modify exact [eax]
extern void lot7p_draw_scaled_overlay(long, long, long, long, short);
#pragma aux lot7p_draw_scaled_overlay modify exact [eax ebx ecx edx]
extern void lot7p_draw_automap(long, long, short, long, short);
#pragma aux lot7p_draw_automap modify exact [eax ebx ecx edx]
extern void lot7p_draw_interface_one(void);
extern void lot7p_draw_interface_four(void);
extern void lot7p_draw_interface_menu(void);
extern void lot7p_present_frame(void);

/* Interpolate with a fixed-point fraction of one tick. */
#define INTERPOLATE(now, old) \
    ((unsigned long)(old)[i] + ((long)(((unsigned long)(now)[i] - (old)[i]) * fraction) >> 8))

/* These empty 386 contracts keep the interpolated coordinates in ECX
   and the camera pitch and angle in ESI. They emit no instructions. */
extern long projected(long);
#pragma aux projected = parm [ecx] value [ecx] modify exact []

extern long camera(long);
#pragma aux camera = parm [esi] value [esi] modify exact []

void lot7p_draw_prologue_view(short player, long fraction)
{
    long i;
    short sector, angle[2];
    long y[2], pitch[2], zoom[2], z[2], x[2];

    if (fraction < 0)
        fraction = 0;
    else if (fraction > 256)
        fraction = 256;
    i = lot7p_first_player;
    for (;;) {
        if (i == -1)
            break;
        x[i] = INTERPOLATE(lot7p_player_x, lot7p_old_player_x);
        y[i] = projected(INTERPOLATE(lot7p_player_y, lot7p_old_player_y));
        z[i] = projected(INTERPOLATE(lot7p_player_z, lot7p_old_player_z));
        pitch[i] = camera((unsigned long)camera(lot7p_old_view_pitch[i])
                 + ((long)(((unsigned long)lot7p_view_pitch[i] - lot7p_old_view_pitch[i]) * fraction) >> 8));
        /* Fold the change into the shortest signed arc of a 2048-unit turn. */
        angle[i] = camera(lot7p_old_player_angle[i]
                 + (((((lot7p_player_angle[i] + 1024 - lot7p_old_player_angle[i]) & 2047) - 1024) * fraction) >> 8));
        zoom[i] = INTERPOLATE(lot7p_map_zoom, lot7p_old_map_zoom);
        i = lot7p_next_player[i];
    }

    if (lot7p_view_mode[player] == 3) {
        sector = lot7p_player_sector[player];
        lot7p_draw_rooms(x[player], y[player], z[player], angle[player], pitch[player], &sector);
        lot7p_draw_masks();
        if (lot7p_overlay_gate[lot7p_local_player] <= 0) {
            if (lot7p_view_pitch[player] < 300)
                lot7p_view_pitch[player] += 4;
            if ((long)(lot7p_sectors[lot7p_player_sector[player]].floor - 1024UL) > lot7p_player_z[player])
                lot7p_player_z[player] += 256;
            if (lot7p_view_pitch[player] >= 200 && !lot7p_overlay_started) {
                lot7p_overlay_start = lot7p_game_clock;
                lot7p_overlay_started = 1;
                lot7p_overlay_elapsed = 0;
            } else if (lot7p_overlay_elapsed >= 384)
                goto interface;
            lot7p_overlay_elapsed = lot7p_game_clock - lot7p_overlay_start;
            /* Grow, hold and shrink the overlay for 128 ticks each. */
            if (lot7p_overlay_elapsed < 128)
                lot7p_draw_scaled_overlay(160L << 16, 100L << 16,
                                          lot7p_overlay_elapsed * 512UL, lot7p_overlay_elapsed * 16UL, 610);
            else if (lot7p_overlay_elapsed < 256)
                lot7p_draw_scaled_overlay(160L << 16, 100L << 16,
                                          65536, 0, 610);
            else
                lot7p_draw_scaled_overlay(160L << 16, 100L << 16,
                                          (384UL - lot7p_overlay_elapsed) * 512, lot7p_overlay_elapsed * 16UL, 610);
        }
    } else if (lot7p_view_mode[player] == 2)
        lot7p_draw_automap(x[player], y[player], angle[player], zoom[player], 0);
interface:
    switch (lot7p_interface_state) {
    case 1:
        lot7p_draw_interface_one();
        break;
    case 4:
        lot7p_draw_interface_four();
        break;
    case 8:
        if (lot7p_interface_mode == 2)
            lot7p_draw_interface_four();
        lot7p_draw_interface_menu();
        break;
    }
    if (lot7p_tag_81_count == 1) {
        ++lot7p_tag_81_count;
        lot7p_show_prologue_screens();
    } else if (lot7p_tag_82_count == 1) {
        lot7p_interface_mode = 2;
        lot7p_interface_state = 4;
        ++lot7p_tag_82_count;
    }
    lot7p_present_frame();
}
