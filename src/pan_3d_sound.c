/*
 * Adapted from NBlood/Redneck-Rampage-RE SOUNDS.C, pan3dsound; PRAGMAS.H, divscale14.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle, Ken Silverman.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/4109fb04260eaaddf9ccfcd5ef42bcd355b5f353/SOUNDS.C
 */
#include "SOUNDTBL.H"
#include "WEAPONS.H"
#include "USERDEFS.H"

extern int environmental_sounds;
extern short view_player;
int get_angle(int, int);
#pragma aux get_angle parm [eax] [edx] modify exact [eax edx]
int distance_3d(int, int, int);
#pragma aux distance_3d parm [eax] [edx] [ebx] modify exact [eax ebx edx]
int can_see(int, int, int, short, int, int, int, short);
#pragma aux can_see parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]
char load_sound(unsigned short);
#pragma aux load_sound parm [eax] value [al] modify exact [eax]
void stop_sound(short);
#pragma aux stop_sound parm [eax] modify exact [eax]
void pan_voice(int, int, int);
#pragma aux pan_voice parm [eax] [edx] [ebx] modify exact [eax ebx edx]
/* Watcom 10.5 has no 64-bit C integer type for this intermediate. */
int scale_distance(int, int);
#pragma aux scale_distance = "mov edx,eax" "sar edx,18" "shl eax,14" "idiv ebx" parm nomemory [eax] [ebx] value [eax] modify exact [eax edx];

void pan_3d_sound(void)
{
    int distance, sx, sy, sz, cx, cy, cz;
    short angle, camera_angle, j, k, i, cs;
    environmental_sounds = 0;
    if (ud.camerasprite == -1) {
        cx = players[view_player].oposx;
        cy = players[view_player].oposy;
        cz = players[view_player].oposz;
        cs = players[view_player].cursectnum;
        camera_angle = players[view_player].ang + players[view_player].look_ang;
    } else {
        cx = sprites[ud.camerasprite].x;
        cy = sprites[ud.camerasprite].y;
        cz = sprites[ud.camerasprite].z;
        cs = sprites[ud.camerasprite].sectnum;
        camera_angle = sprites[ud.camerasprite].ang;
    }
    for (j = 0; j < SOUND_COUNT; j++)
        for (k = 0; k < sounds[j].count; k++) {
            i = owners[j][k].index;
            sx = sprites[i].x;
            sy = sprites[i].y;
            sz = sprites[i].z;
            if (sprites[i].picnum == 3845 && sprites[i].yvel == view_player) {
                angle = 0;
                distance = 0;
            } else {
                angle = 2048 + camera_angle - get_angle(cx - sx, cy - sy);
                angle &= 2047;
                distance = distance_3d(cx - sx, cy - sy, (cz - sz) >> 4);
                if (i >= 0 && (sound_flags[j] & 16) == 0 && sprites[i].picnum == 5 &&
                    sprites[i].lotag < 999 && (sectors[sprites[i].sectnum].lotag & 255) < 9)
                    distance = scale_distance(distance, sprites[i].hitag + 1);
            }
            distance += sound_distance[j];
            if (distance && sprites[i].picnum != 5 &&
                !can_see(cx, cy, cz - 6144, cs, sx, sy, sz - 6144, sprites[i].sectnum))
                distance += distance >> 2;
            if (sprites[i].picnum == 5 && sprites[i].lotag < 999)
                environmental_sounds++;
            if (distance > 31444 && sprites[i].picnum != 5) {
                stop_sound(j);
                continue;
            }
            if (sounds[j].pointer == 0 && load_sound(j) == 0)
                continue;
            if (sound_flags[j] & 16)
                distance = 0;
            if (distance < 6720)
                distance = 6720;
            pan_voice(owners[j][k].voice, angle >> 6, distance >> 6);
        }
}
