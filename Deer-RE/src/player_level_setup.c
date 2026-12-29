/*
 * Adapted from NBlood/Redneck-Rampage-RE premap.c and DUKE3D.H, player and level helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/premap.c
 */
#include "WEAPONS.H"
#include "WALL.H"
#include "BUFCLEAR.H"

struct animwall { short wallnum; int tag; };
extern struct animwall animwalls[512];
extern int packed_camera,packed_anim;
extern char mirror_sector_bytes[];
extern char show2dsector[128],show2dwall[1024],show2dsprite[512],shadedsector[1024];
extern short geosectorwarp[64],geosectorwarp2[64],ambienthitag[64],ambientlotag[64],ambientsprite[64];
extern short word_119BDA,word_119BDC,word_119BE2,word_119BD8,BellTime,word_119BE0;
extern short lightnincnt,torchcnt,geocnt,jaildoorcnt,minecartcnt,ambientfx,thunderon,chickenplant;
extern int crashcnt,WindTime,WindDir;
extern short numwalls,numanimwalls,mirrorcnt;
extern char byte_21805c;
extern const char animwall_error[];
extern int brightness,visibility;
extern char palette[768];
extern short tile_widths[9216],tile_heights[9216];
void set_fog(short);
#pragma aux set_fog parm [eax] modify exact [eax]
void reset_pre_stats(short,char);
#pragma aux reset_pre_stats parm [eax] [edx] modify exact [eax edx]
void delete_sprite(short);
#pragma aux delete_sprite parm [eax] modify exact [eax]
void change_sprite_stat(short,short);
#pragma aux change_sprite_stat parm [eax] [edx] modify exact [eax]
int spawn(short,short);
#pragma aux spawn parm [eax] [edx] modify exact [eax]
void game_exit(const char *);
#pragma aux game_exit parm [eax] modify exact [eax]
void set_brightness(char,char *);
#pragma aux set_brightness parm [eax] [edx] modify exact [eax]
void initialize_hunt_sprites(void);
#pragma aux initialize_hunt_sprites modify exact [eax]

/* Empty identity: use ESI for the signed player index, with no instructions. */
int keep_esi(int);
#pragma aux keep_esi = parm nomemory [esi] value [esi] modify exact [];

void player_level_setup(char g)
{
    short i, j, startwall, endwall;

    struct player_record *p;
    p = &players[keep_esi(packed_camera >> 16)];
    set_fog(0);
    p->fogtype = 0;
    p->raat5dd = 0;
    p->raat5fd = 0;
    p->raat601 = 0;
    p->SlotWin = 0;
    p->raat607 = 0;
    p->level_exit_ticks = 0;
    word_119BDA = 15;
    word_119BDC = 0;
    word_119BE2 = 0;
    clearbufbyte(show2dsector, sizeof(show2dsector), 0);
    clearbufbyte(show2dwall, sizeof(show2dwall), 0);
    clearbufbyte(show2dsprite, sizeof(show2dsprite), 0);
    for (i = 0; i < 1024; i++)
        shadedsector[i] = 0;
    for (i = 0; i < 64; i++) {
        geosectorwarp[i] = -1;
        geosectorwarp2[i] = -1;
    }
    for (i = 0; i < 64; i++) {
        ambienthitag[i] = -1;
        ambientlotag[i] = -1;
        ambientsprite[i] = -1;
    }
    reset_pre_stats(0, g);
    lightnincnt = 0;
    torchcnt = 0;
    geocnt = 0;
    jaildoorcnt = 0;
    minecartcnt = 0;
    ambientfx = 0;
    crashcnt = 0;
    thunderon = 0;
    chickenplant = 0;
    WindTime = 0;
    WindDir = 0;
    word_119BD8 = 0;
    word_119BE2 = 0;
    word_119BDA = 15;
    BellTime = 0;
    word_119BE0 = 0;
    for (j = 0; j < 4096; j++) {
        if (sprites[j].pal == 100) {
            if (numplayers > 1)
                delete_sprite(j);
            else
                sprites[j].pal = 0;
        } else if (sprites[j].pal == 101) {
            sprites[j].extra = 0;
            sprites[j].hitag = 1;
            sprites[j].pal = 0;
            change_sprite_stat(j, 118);
        }
    }
    byte_21805c = 0;
    for (i = 0; i < 4096; i++)
        if (sprites[i].statnum < 1024)
            spawn(-1, i);
    mirrorcnt = 0;
    for (i = 0; i < numwalls; i++) {
        struct wall_record *wal;
        wal = &walls[i];
        if (numanimwalls >= 512)
            game_exit(animwall_error);
        animwalls[packed_anim >> 16].tag = 0;
        animwalls[packed_anim >> 16].wallnum = 0;
        wal->extra = -1;
    }
    for (i = 0; i < mirrorcnt; i++) {
        startwall = sectors[*(int *)(mirror_sector_bytes + i * 2) >> 16].wallptr;
        endwall = startwall + sectors[*(int *)(mirror_sector_bytes + i * 2) >> 16].wallnum;
        for (j = startwall; j < endwall; j++) {
            walls[j].picnum = 1089;
            walls[j].overpicnum = 1089;
        }
    }
    if (!thunderon) {
        set_brightness((char)(brightness >> 2), palette);
        visibility = p->visibility;
    }
    tile_widths[0] = tile_heights[0] = 0;
    initialize_hunt_sprites();
}
