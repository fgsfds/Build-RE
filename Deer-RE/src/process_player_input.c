/*
 * Adapted from NBlood/Redneck-Rampage-RE player4.c, reduced Deer player movement.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/player4.c
 */

#include "INPUT.H"

#define PHEIGHT (40 << 8)
#define CLIPMASK0 0x10001L

extern char pub, pus;
extern long gc, rdnkfriction;
extern const char input_player_label[], input_pointer_label[], input_sprite_label[],
    invalid_sector_label[], invalid_sector_again_label[];

#define OFFSETOF(type, field) ((unsigned)&(((type *)0)->field))
typedef char
    motorcycle_offset_check[(OFFSETOF(struct player_record, OnMotorcycle) == 0x5ad) ? 1 : -1];
typedef char
    not_on_water_offset_check[(OFFSETOF(struct player_record, NotOnWater) == 0x5d5) ? 1 : -1];
typedef char recoil_offset_check[(OFFSETOF(struct player_record, at59b) == 0x5a9) ? 1 : -1];

void log_number(const char *, long);
#pragma aux log_number modify exact [eax]
long getflorzofslope(long, long, long);
#pragma aux getflorzofslope modify exact [eax ebx edx]
long getceilzofslope(long, long, long);
#pragma aux getceilzofslope modify exact [eax ebx edx]
short badguy(struct sprite_record *);
#pragma aux badguy modify exact [eax]
long getangle(long, long);
#pragma aux getangle modify exact [eax edx]
long ksqrt(long);
#pragma aux ksqrt modify exact [eax]
void stop_all_sounds(void);
#pragma aux stop_all_sounds modify exact [eax]
void clear_sound_locks(void);
#pragma aux clear_sound_locks modify exact [eax]
void sound(short);
#pragma aux sound modify exact [eax]
void FTA(short, struct player_record *);
#pragma aux FTA modify exact [eax]
char doincrements(struct player_record *);
#pragma aux doincrements modify exact [eax]

void player_step_sound(short, int);
#pragma aux player_step_sound modify exact [eax edx]
void animal_call_sound(short, short);
#pragma aux animal_call_sound modify exact [eax edx]
void pickup_hunt_bait(short, short);
#pragma aux pickup_hunt_bait modify exact [eax edx]

void updatesector(long, long, short *);
#pragma aux updatesector modify exact [eax ebx edx]
int changespritesect(short, short);
#pragma aux changespritesect modify exact [eax edx]
int clipmove(long *, long *, long *, short *, long, long, long, long, long, unsigned long);
#pragma aux clipmove modify exact [eax ebx ecx edx]
int pushmove(long *, long *, long *, short *, long, long, long, unsigned long);
#pragma aux pushmove modify exact [eax ebx ecx edx]
int setsprite(short, long, long, long);
#pragma aux setsprite modify exact [eax ebx ecx edx]
short furthestangle(short, short);
#pragma aux furthestangle modify exact [eax edx]
void shoot(short);
#pragma aux shoot modify exact [eax]

long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];
long ksgn(signed char);
#pragma aux ksgn = "add ebx,ebx" "sbb eax,eax" "cmp eax,ebx" "adc al,0" parm nomemory [ebx] value [eax] modify exact [eax ebx];
long sgn(long);
#pragma aux sgn = "add ebx,ebx" "sbb eax,eax" "cmp eax,ebx" "adc eax,0" parm nomemory [ebx] value [eax] modify exact [eax ebx];
long mulscale(long, long, long);
#pragma aux mulscale = "imul edx" "shrd eax,edx,cl" parm nomemory [eax][edx][ecx] value [eax] modify exact [eax edx];
int abs(int);
#pragma intrinsic(abs)

/* The player pointer survives the three tracing calls. */
extern struct player_record *player_in_ecx(struct player_record *);
#pragma aux player_in_ecx = parm nomemory [ecx] value [ecx] modify exact nomemory [];
extern long target_z_in_eax(long);
#pragma aux target_z_in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];

void process_player_input(short snum)
{
    /* Keep all three clipmove pointers in the function frame. Watcom
       uses this declaration order for the landing and sector spills. */
    long *move_x;
    long j, i, k, tempang;
    short tempsect, pi;
    unsigned long sb_snum;
    long fz, cz, hz;
    long *move_z;
    short psectlotag, psect;
    long doubvel, standing_z;
    long lz;
    long *move_y;
    struct player_record *p;
    struct sprite_record *s;
    long x, truefdist;

    check_player(snum, input_player_label);
    p = player_in_ecx(&players[snum]);
    check_player_pointer(p, input_pointer_label);
    pi = p->i;
    check_sprite(pi, input_sprite_label);
    s = &sprites[pi];
    s->cstat = 0;
    if (p->cheat_phase <= 0)
        sb_snum = sync[snum].bits;
    else
        sb_snum = 0;

    psect = p->cursectnum;
    /* The first diagnostic exits via END. The second returns immediately. */
    if (psect < 0 || psect >= numsectors) {
        log_number(invalid_sector_label, psect);
        goto END;
    }
    if (psect < 0 || psect >= numsectors) {
        log_number(invalid_sector_again_label, psect);
        return;
    }

    psectlotag = sectors[psect].lotag;
    s->clipdist = 64;
    p->spritebridge = 0;
    getzrange(p->posx, p->posy, p->posz, psect, &cz, &hz, &fz, &lz, 163L, CLIPMASK0);
    j = getflorzofslope(psect, p->posx, p->posy);
    p->truefz = j;
    p->truecz = getceilzofslope(psect, p->posx, p->posy);
    truefdist = klabs(p->posz - j);
    if ((lz & 49152) == 16384 && psectlotag == 1 && truefdist > PHEIGHT + (16 << 8))
        psectlotag = 0;
    hittype[pi].floorz = fz;
    hittype[pi].ceilingz = cz;

    p->ohoriz = p->horiz;
    p->ohorizoff = p->horizoff;
    if (p->horizoff > 0)
        p->horizoff -= ((p->horizoff >> 3) + 1);
    else if (p->horizoff < 0)
        p->horizoff += (((-p->horizoff) >> 3) + 1);

    if (hz >= 0 && (hz & 49152) == 49152) {
        hz &= 4095;
        if (sprites[hz].statnum == 1 && sprites[hz].extra >= 0) {
            hz = 0;
            cz = p->truecz;
        }
    }

    if (lz >= 0 && (lz & 49152) == 49152) {
        j = lz & 4095;
        if ((sprites[j].cstat & 33) == 33) {
            psectlotag = 0;
            p->footprintcount = 0;
            p->spritebridge = 1;
        }
        if (badguy(&sprites[j]) && sprites[j].xrepeat > 24 &&
            klabs(s->z - sprites[j].z) < (84 << 8)) {
            j = getangle(sprites[j].x - p->posx, sprites[j].y - p->posy);
            /* Use the low 32 bits even for negative impulses. */
            p->posxv -= sintable[(j + 512) & 2047] * 16UL;
            p->posyv -= sintable[j & 2047] * 16UL;
        }
    }
    s->extra = 32;
    p->shield_amount = 0;
    p->last_extra = s->extra;
    if (p->loogcnt > 0)
        p->loogcnt--;
    else
        p->loogcnt = 0;
    if (p->timebeforeexit > 1 && p->last_extra > 0) {
        p->timebeforeexit--;
        if (p->timebeforeexit == 130) {
            stop_all_sounds();
            clear_sound_locks();
            if (p->customexitsound >= 0) {
                sound(p->customexitsound);
                FTA(102, p);
            }
        } else if (p->timebeforeexit == 1) {
            for (i = connecthead; i >= 0; i = connectpoint2[i])
                players[i].game_mode = 8;
            ud.level_number++;
            ud.m_level_number = ud.level_number;
            return;
        }
    }
    if (p->pals_time > 0)
        p->pals_time--;
    if (p->fta > 0) {
        p->fta--;
        if (p->fta == 0) {
            pub = 1;
            pus = 1;
            p->ftq = 0;
        }
    }
    if (p->newowner >= 0) {
        i = p->newowner;
        p->posx = sprites[i].x;
        p->posy = sprites[i].y;
        p->posz = sprites[i].z;
        p->ang = sprites[i].ang;
        p->posxv = p->posyv = s->xvel = 0;
        p->look_ang = 0;
        p->rotscrnang = 0;
        doincrements(p);
        return;
    }
    doubvel = 4;
    if (p->rotscrnang > 0)
        p->rotscrnang -= ((p->rotscrnang >> 1) + 1);
    else if (p->rotscrnang < 0)
        p->rotscrnang += (((-p->rotscrnang) >> 1) + 1);
    p->look_ang -= (p->look_ang >> 2);
    if ((sb_snum & 64) && !p->OnMotorcycle) {
        p->look_ang -= 152;
        p->rotscrnang += 24;
    }
    if ((sb_snum & 128) && !p->OnMotorcycle) {
        p->look_ang += 152;
        p->rotscrnang -= 24;
    }
    {
        signed char turn = sync[snum].avel;
        j = ksgn(turn);
    }
    if (s->xvel < 32 || p->on_ground == 0 || p->bobcounter == 1024) {
        if ((p->weapon_sway & 2047) > 1120)
            p->weapon_sway -= 96;
        else if ((p->weapon_sway & 2047) < 928)
            p->weapon_sway += 96;
        else
            p->weapon_sway = 1024;
    } else
        p->weapon_sway = p->bobcounter;
    {
        unsigned long dx = (unsigned long)p->posx - p->bobposx;
        unsigned long dy = (unsigned long)p->posy - p->bobposy;
        s->xvel = ksqrt(dx * dx + dy * dy);
    }
    if (p->on_ground)
        p->bobcounter += sprites[p->i].xvel >> 1;
    if (p->cursectnum < 0 || p->cursectnum >= 1024) {
        p->posx = p->oposx;
        p->posy = p->oposy;
    } else {
        p->oposx = p->posx;
        p->oposy = p->posy;
    }
    p->bobposx = p->posx;
    p->bobposy = p->posy;
    p->oposz = p->posz;
    p->opyoff = p->pyoff;
    p->oang = p->ang;
    if (p->one_eighty_count < 0) {
        p->one_eighty_count += 128;
        p->ang += 128;
    }
    i = 40;
    if (psectlotag != 2) {

        p->scuba_on = 0;
        standing_z = fz - PHEIGHT;
        if (p->posz < standing_z) {
            if ((sb_snum & 3) == 0 && p->on_ground && (sectors[psect].floorstat & 2) &&
                p->posz >= standing_z - 4096)
                p->posz = standing_z;
            else {
                p->on_ground = 0;
                p->poszv += gc + 80;
                if (p->poszv >= 6144)
                    p->poszv = 6144;
                if (p->poszv > 2400 && p->falling_counter < 255)
                    p->falling_counter++;
                if (p->posz + p->poszv >= fz - (i << 8))
                    player_step_sound(snum, 1);
            }
        } else {
            p->falling_counter = 0;
            if (psectlotag != 1 && psectlotag != 2 && p->on_ground == 0 && p->poszv > 3072)
                p->hard_landing = p->poszv >> 10;
            p->on_ground = 1;
            if (i == 40) {
                k = ((fz - (i << 8)) - p->posz) >> 1;
                if (klabs(k) < 256)
                    k = 0;
                p->posz += k;
                p->poszv -= 768;
                if (p->poszv < 0)
                    p->poszv = 0;
            } else if (p->jumping_counter == 0) {
                k = i << 7;
                k = fz - k;
                p->posz += (target_z_in_eax(k) - p->posz) >> 1;
                if (p->on_warping_sector == 0 && p->posz > fz - 4096) {
                    p->posz = fz - 4096;
                    p->poszv >>= 1;
                }
            }
            p->on_warping_sector = 0;
            if ((sb_snum & 2) && !p->OnMotorcycle) {
                p->crack_time = 777;
                p->posz += 2816;
            }
            if ((sb_snum & 1) == 0 && !p->OnMotorcycle && p->jumping_toggle == 1)
                p->jumping_toggle = 0;
            else if ((sb_snum & 1) && !p->OnMotorcycle && p->jumping_toggle == 0)
                if (p->jumping_counter == 0)
                    if (fz - cz > 14336) {
                        p->jumping_counter = 1;
                        p->jumping_toggle = 1;
                    }
        }
        if (p->jumping_counter) {
            if ((sb_snum & 1) == 0 && !p->OnMotorcycle && p->jumping_toggle == 1)
                p->jumping_toggle = 0;
            if (p->jumping_counter < 768) {
                if (psectlotag == 1 && p->jumping_counter > 768) {
                    p->jumping_counter = 0;
                    p->poszv = -512;
                } else {
                    p->poszv -= sintable[(1920 + p->jumping_counter) & 2047] / 12;
                    p->jumping_counter += 180;
                    p->on_ground = 0;
                }
            } else {
                p->jumping_counter = 0;
                p->poszv = 0;
            }
        }
        p->posz += p->poszv;
        if (p->posz < cz + 1024) {
            p->jumping_counter = 0;
            if (p->poszv < 0)
                p->posxv = p->posyv = 0;
            p->poszv = 128;
            p->posz = cz + 1024;
        }
    }
    if (p->fist_incs || p->transporter_hold > 2 || p->hard_landing || p->access_incs > 0 ||
        p->knee_incs > 0) {
        doubvel = 0;
        p->posxv = 0;
        p->posyv = 0;
    } else if (sync[snum].avel) {

        tempang = sync[snum].avel * 2;
        if (psectlotag == 2)
            p->angvel = (tempang - (tempang >> 3)) * sgn(doubvel);
        else
            p->angvel = tempang * sgn(doubvel);
        p->ang += p->angvel;
        p->ang &= 2047;
        p->crack_time = 777;
    }
    if (p->posxv || p->posyv || sync[snum].fvel || sync[snum].svel) {
        p->crack_time = 777;
        p->NotOnWater = 1;
        p->posxv += sync[snum].fvel * doubvel * 64UL;
        p->posyv += sync[snum].svel * doubvel * 64UL;
        p->posxv = mulscale(p->posxv, rdnkfriction, 16);
        p->posyv = mulscale(p->posyv, rdnkfriction, 16);
        if (abs(p->posxv) < 2048 && abs(p->posyv) < 2048)
            p->posxv = p->posyv = 0;
    }

    if (psectlotag == 1 || p->spritebridge == 1)
        i = 1024;
    else
        i = 5120;
    if (sectors[p->cursectnum].lotag == 2)
        k = 0;
    else
        k = 1;
    if (ud.clipping) {
        j = 0;
        p->posx += p->posxv >> 14;
        p->posy += p->posyv >> 14;
        updatesector(p->posx, p->posy, &p->cursectnum);
        changespritesect(pi, p->cursectnum);
    } else {
        tempsect = p->cursectnum;
        /* Reuse these three addresses if sector hitag 2002 forces a retry. */
        j = clipmove(move_x = &p->posx, move_y = &p->posy, move_z = &p->posz,
                     &p->cursectnum, p->posxv, p->posyv, 164, 1024, i, CLIPMASK0);
        if (p->cursectnum >= 0 && p->cursectnum < numsectors &&
            sectors[p->cursectnum].hitag == 2002) {
            FTA(152, &players[myconnectindex]);
            p->posx = p->oposx;
            p->posy = p->oposy;
            p->posz = p->oposz;
            p->cursectnum = tempsect;
            clipmove(move_x, move_y, move_z, &p->cursectnum, 0, 0, 164, 1024, i, CLIPMASK0);
        }
    }

    k = 0;
    if (sectors[p->cursectnum].hitag == 2003) {
        k = 1;
        p->posz += 2048;
    }

    /* The wall comparison survives even though only sprite hits are handled. */
    if ((j & 0xc000) == 0x8000) {
        x = j & 0xc000;
    }
    if ((j & 0xc000) == 0xc000) {
        x = j & 4095;
        animal_call_sound(x, snum);
        pickup_hunt_bait(x, snum);
    }

    if (p->jetpack_on == 0) {
        if (sync[snum].fvel && p->on_ground) {
            p->pycount += 64;
            p->pycount &= 2047;
            if (sync[snum].bits & 2) {
                p->pyoff = klabs(sintable[p->pycount] >> 6);
                player_step_sound(snum, 2);
            } else if (sync[snum].bits & 32) {
                p->pyoff = klabs(sintable[p->pycount] >> 5);
                p->pyoff += 256;
                if (k)
                    p->pyoff += 512;
                player_step_sound(snum, 1);
            } else {
                p->pyoff = klabs(sintable[p->pycount] >> 6);
                p->pyoff += 16;
                if (k)
                    p->pyoff += 512;
                player_step_sound(snum, 0);
            }
        } else
            p->pyoff = 0;
    }
    setsprite(pi, p->posx, p->posy, p->posz + 10240);
    if (p->cursectnum != s->sectnum)
        changespritesect(pi, p->cursectnum);

    if (ud.clipping == 0)
        k = pushmove(&p->posx, &p->posy, &p->posz, &p->cursectnum, 128, 1024, 1024, CLIPMASK0) <
                0 &&
            furthestangle(pi, 8) < 512;
    if ((sb_snum & (1 << 18)) || p->hard_landing)
        p->return_to_center = 9;
    if (sb_snum & (1 << 13)) {
        p->return_to_center = 9;
        if (sb_snum & 32)
            p->horiz += 12;
        p->horiz += 12;
    } else if (sb_snum & (1 << 14)) {
        p->return_to_center = 9;
        if (sb_snum & 32)
            p->horiz -= 12;
        p->horiz -= 12;
    } else if ((sb_snum & 8) && !p->OnMotorcycle) {
        if (sb_snum & 32)
            p->horiz += 6;
        p->horiz += 2;
    } else if ((sb_snum & 16) && !p->OnMotorcycle) {
        if (sb_snum & 32)
            p->horiz -= 6;
        p->horiz -= 2;
    }
    if (p->at59b && p->kickback_pic == 0) {
        short d = p->at59b >> 1;
        if (!d)
            d = 1;
        p->at59b -= d;
        p->horiz -= d;
    } else if (p->return_to_center > 0) {
        if ((sb_snum & (1 << 13)) == 0 && (sb_snum & (1 << 14)) == 0) {
            p->return_to_center--;
            p->horiz += 33 - (p->horiz / 3);
        }
    }
    if (p->hard_landing > 0) {
        p->hard_landing--;
        p->horiz -= p->hard_landing << 4;
    }
    if (p->aim_mode)
        p->horiz += sync[snum].horz >> 1;
    else if (!p->at59b) {
        if (p->horiz > 95 && p->horiz < 105)
            p->horiz = 100;
        if (p->horizoff > -5 && p->horizoff < 5)
            p->horizoff = 0;
    }
    if (p->horiz > 250)
        p->horiz = 250;
    else if (p->horiz < -90)
        p->horiz = -90;
    if (sb_snum & 4)
        shoot(snum);

END:
    return;
}
