#include "maptypes.h"
#include "sprlist.h"
#include "proplay.h"

extern short lot7p_player_sector[2], lot7p_player_sprite[2];
extern short lot7p_player_view_width[2], lot7p_spatial_sound_enabled;

/* Keep the right edge in ESI while the height uses signed division. */
extern long right_edge(long);
#pragma aux right_edge = parm nomemory [esi] value [esi] modify exact nomemory []
extern int lot7p_link_sprite(short, short);
#pragma aux lot7p_link_sprite parm [eax] [edx] modify exact [eax edx]
extern void lot7p_return_player(void);
#pragma aux lot7p_return_player aborts modify exact []
extern void lot7p_setup_display(void);
#pragma aux lot7p_setup_display modify exact [eax]
extern void lot7p_set_view_window(long, long, long, long);
#pragma aux lot7p_set_view_window modify exact [eax ebx ecx edx]
extern void lot7p_draw_clipped_tile(long, long, int, int, long, long, long, long);
#pragma aux lot7p_draw_clipped_tile modify exact [eax ebx ecx edx]
extern unsigned long lot7p_random_next(void);
#pragma aux lot7p_random_next modify exact [eax]
extern int lot7p_point_in_sector(long, long, int);
#pragma aux lot7p_point_in_sector modify exact [eax edx ebx]
extern int lot7p_vector_angle(int, int);
#pragma aux lot7p_vector_angle modify exact [eax edx]
extern void lot7p_play_sound(int, int, int);
#pragma aux lot7p_play_sound parm [eax] [edx] [ebx] modify exact [eax ebx edx]

/* Player sprites use owner indices above the ordinary sprite range. */
void lot7p_initialize_player_sprites(void)
{
    short player, slot;
    int index;
    player = lot7p_first_player;
    for (;;) {
        index = player;
        if (index == -1)
            lot7p_return_player();
        slot = lot7p_link_sprite(lot7p_player_sector[index], 0);
        lot7p_player_sprite[index] = slot;
        lot7p_sprites[slot].x = lot7p_player_x[index];
        lot7p_sprites[slot].y = lot7p_player_y[index];
        lot7p_sprites[slot].z = lot7p_player_z[index] + 8192UL;
        lot7p_sprites[slot].flags = 1;
        lot7p_sprites[slot].tile = 50;
        lot7p_sprites[slot].shade = 0;
        lot7p_sprites[slot].x_repeat = 64;
        lot7p_sprites[slot].y_repeat = 64;
        lot7p_sprites[slot].angle = lot7p_player_angle[index];
        lot7p_sprites[slot].x_velocity = 0;
        lot7p_sprites[slot].y_velocity = 0;
        lot7p_sprites[slot].z_velocity = 0;
        lot7p_sprites[slot].owner = player + MAX_SPRITES;
        lot7p_sprites[slot].tags = 0;
        player = lot7p_next_player[index];
    }
}

void lot7p_initialize_player_view(void)
{
    long left, top, right, bottom, width, height;
    lot7p_setup_display();
    if (lot7p_player_view_width[lot7p_local_player] > 320) {
        left = 0;
        top = 0;
        right = 319;
        bottom = 199;
    } else {
        width = lot7p_player_view_width[lot7p_local_player];
        left = 160 - (width >> 1);
        right = left + width - 1;
        height = width * 200 / 320;
        top = 100 - (height >> 1);
        bottom = top + height - 1;
    }
    lot7p_set_view_window(left, top, right_edge(right), bottom);
    if (lot7p_player_view_width[lot7p_local_player] < 320)
        lot7p_draw_clipped_tile(0, 0, 611, 0, 0, 0, 319, 199);
}

/* Reject closed sectors before charging the pick against the retry limit.
   A concave sector may exclude the mean of its wall vertices. */
void lot7p_choose_sector_position(long *x, long *y, short *sector)
{
    int s;
    short i, first, last;
    long sx, sy;
    int tries;
    tries = 256;
    goto pick;
    for (;;) {
        if (--tries <= 0)
            return;
pick:
        do {
            s = (long)lot7p_random_next() % lot7p_sector_count;
        } while (lot7p_sectors[s].ceiling >= lot7p_sectors[s].floor);
        first = lot7p_sectors[s].first_wall;
        last = first + lot7p_sectors[s].wall_count - 1;
        if (last <= first)
            continue;
        sx = 0;
        sy = 0;
        for (i = first; i <= last; ++i) {
            sx += (unsigned long)lot7p_walls[i].x;
            sy += (unsigned long)lot7p_walls[i].y;
        }
        sx /= last - first + 1;
        sy /= last - first + 1;
        if (lot7p_point_in_sector(sx, sy, s) == 1) {
            *x = sx;
            *y = sy;
            *sector = s;
            return;
        }
    }
}

/* Keep the source in EBX and attenuation in EDX across the two ranges. */
extern long attenuation(long);
#pragma aux attenuation = parm nomemory [edx] value [edx] modify exact nomemory []
extern int source_sprite(int);
#pragma aux source_sprite = parm nomemory [ebx] value [ebx] modify exact nomemory []
void lot7p_play_sprite_sound(int sound, int slot)
{
    long angle, direction, distance;
    unsigned long dx, dy;
    slot = source_sprite(slot);
    if (!lot7p_spatial_sound_enabled)
        return;
    angle = lot7p_player_angle[lot7p_local_player];
    direction = lot7p_vector_angle((unsigned long)lot7p_sprites[slot].x - lot7p_player_x[lot7p_local_player],
                                   (unsigned long)lot7p_sprites[slot].y - lot7p_player_y[lot7p_local_player]);
    direction = (direction + 2048 - angle) & 2047;
    dx = (unsigned long)lot7p_player_x[lot7p_local_player] - lot7p_sprites[slot].x;
    dx *= dx;
    dy = (unsigned long)lot7p_player_y[lot7p_local_player] - lot7p_sprites[slot].y;
    distance = dy * dy + dx;
    distance = attenuation(distance);
    if (distance > 0xc80000)
        distance = (distance >> 19) + 100;
    else
        distance >>= 17;
    lot7p_play_sound(sound, direction >> 6, distance >> 1);
}
