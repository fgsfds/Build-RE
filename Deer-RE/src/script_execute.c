/*
 * Adapted from NBlood/Redneck-Rampage-RE gamedef2.c, runtime script interpreter.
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
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/gamedef2.c
 */
#include "MOTION.H"
#include "SPAWN.H"
#include "PACKET.H"
#include "SOUNDTBL.H"
#include "USERDEFS.H"
#include "WALL.H"

#define MAXSECTORS 1024
#define MAXSPRITES 4096
#define MAXTILES 9216
#define MAXSTATUS 1024
#define MAXPLAYERS 16
#define CLIPMASK0 (((1L)<<16)+1L)
#define MAXSLEEPDIST  16384
#define SLEEPTIME 24*64
#define FOURSLEIGHT (1<<8)
#define NUM_SOUNDS 500
#define    PHEIGHT (40<<8)
#define MODE_MENU       1
#define MODE_RESTART    32
#define random_angle 8
#define TRAND krand()
#define MAX_WEAPONS  17
#define KNEE_WEAPON    0
#define rnd(X) ((TRAND>>8)>=(255-(X)))
#define ACTIVATOR 2
#define DESTRUCTO 36
#define RRTILE63 63
#define NAKED1 1115
#define STATUE 1168
#define BLOODPOOL 1303
#define JIBS6 1515
#define SCRAP1 1605
#define SHOTSPARK1 1764
#define APLAYER 3845
#define DRONE 4916
#define FEM10 5581
#define ATOMICHEALTH 5595
#define EMPTYBOAT 7233
#define RRTILE7768 7768
#define RRTILE7820 7820
#define TORNADO 1930
#define DOGRUN 4260
#define HEN 4861
#define MINION 5120
#define COW 5317
#define COOT 5376
#define BIKER 5995
#define MINIONBOAT 7192
#define HULKBOAT 7199
#define RABBIT 7280
#define ROCK 8035
#define ROCK2 8036
#define SQUISHED                        69
#define DUKE_GOTHEALTHATLOW            229

extern struct sprite_record *g_sp;
extern short g_i,g_p,otherp,word_119BD8,word_119BDA,word_119BDC;
extern long g_x,*g_t,*insptr;
extern char killit_flag;
extern short headspritesect[MAXSECTORS+1],nextspritesect[MAXSPRITES];
extern short headspritestat[MAXSTATUS+1],nextspritestat[MAXSPRITES];
char parse(void);
#pragma aux parse modify exact [eax]
long klabs(long);
#pragma aux klabs = "test eax,eax" "jns abs_done" "neg eax" "abs_done:" parm nomemory [eax] value [eax] modify exact [eax];
long ksgn(long);
#pragma aux ksgn = "add ebx,ebx" "sbb eax,eax" "cmp eax,ebx" "adc al,0" parm nomemory [ebx] value [eax] modify exact [eax ebx];
extern void FTA(short q,struct player_record *p);
#pragma aux FTA modify exact [eax]
extern short actorfella(struct sprite_record *s);
#pragma aux actorfella modify exact [eax]
extern void addammo(short weapon,struct player_record *p,short amount);
#pragma aux addammo modify exact [eax]
extern void addweapon(struct player_record *p,short weapon);
#pragma aux addweapon modify exact [eax]
extern short badguy(struct sprite_record *s);
#pragma aux badguy modify exact [eax]
extern int ceiling_space(short sectnum);
#pragma aux ceiling_space modify exact [eax]
/* This call uses default integer promotions for the sector index. */
int changespritesect();
#pragma aux changespritesect modify exact [eax edx]
extern void checkweapons(struct player_record *p);
#pragma aux checkweapons modify exact [eax]
extern void change_menu(short cm);
#pragma aux change_menu modify exact [eax]
int deletesprite(short spritenum);
#pragma aux deletesprite modify exact [eax]
extern char dodge(struct sprite_record *s);
#pragma aux dodge modify exact [eax]
extern int floor_space(short sectnum);
#pragma aux floor_space modify exact [eax]
extern void force_player_angle(struct player_record *p);
#pragma aux force_player_angle modify exact [eax]
extern short furthestcanseepoint(short i,struct sprite_record *ts,long *dax,long *day);
#pragma aux furthestcanseepoint modify exact [eax]
extern void get_global_z(short i);
#pragma aux get_global_z modify exact [eax]
extern short get_inc_angle(short a,short na);
#pragma aux get_inc_angle modify exact [eax edx]
extern void guts(struct sprite_record *s,short gtype,short n,short p);
#pragma aux guts modify exact [eax ebx ecx edx]
extern long hit_sprite_distance(short i,short *hitsp);
#pragma aux hit_sprite_distance modify exact [eax edx]
extern void actor_radius_notice(short i,long r,long hp1,long hp2,long hp3,long hp4);
#pragma aux actor_radius_notice modify exact [eax]
extern short ifhitbyweapon(short sn);
#pragma aux ifhitbyweapon modify exact [eax]
extern long ifsquished(short i,short p);
#pragma aux ifsquished modify exact [eax]
extern short inventory(struct sprite_record *s);
#pragma aux inventory modify exact [eax]
extern char isanearoperator(short lotag);
#pragma aux isanearoperator modify exact [eax]
extern void operateactivators(short low,short snum);
#pragma aux operateactivators modify exact [eax]
extern void operate_respawns(short low);
#pragma aux operate_respawns modify exact [eax]
extern void operatesectors(short sn,short ii);
#pragma aux operatesectors modify exact [eax]
extern void pick_random_spot(short snum);
#pragma aux pick_random_spot modify exact [eax]
#pragma aux printf modify exact [eax]
extern void reset_inventory(short snum);
#pragma aux reset_inventory modify exact [eax]
extern void reset_weapons(short snum);
#pragma aux reset_weapons modify exact [eax]
extern void set_player_palette(struct player_record *p);
#pragma aux set_player_palette modify exact [eax]
extern void shoot(short i,short atwith);
#pragma aux shoot modify exact [eax ebx ecx edx]
extern short spawn(short j,short pn);
#pragma aux spawn modify exact [eax edx]
extern void sprite_glass(short i,short n);
#pragma aux sprite_glass modify exact [eax]
extern int spritesound(unsigned short num,short i);
#pragma aux spritesound modify exact [eax edx]
extern void stopsound(short num);
#pragma aux stopsound modify exact [eax]
int __cdecl printf(const char *,...);
#pragma aux (__cdecl) printf modify exact [eax]

extern char earthquaketime;
extern short tilesizy[MAXTILES],ambientlotag[64],ambienthitag[64];
extern short screenpeek, lastsavedpos;
extern long gc,max_player_health,max_armour_amount,max_ammo_amount[MAX_WEAPONS];
extern short weaponsandammosprites[15];
extern short neartagsector,neartagwall,neartagsprite;
extern long neartaghitdist;
int cansee(long,long,long,short,long,long,long,short);
#pragma aux cansee modify exact [eax ebx ecx edx]
short getangle(long,long);
#pragma aux getangle modify exact [eax edx]
void neartag();
#pragma aux neartag modify exact [eax ebx ecx edx]
int pushmove(long *,long *,long *,long *,long,long,long,unsigned);
#pragma aux pushmove modify exact [eax ebx ecx edx]
int setsprite(short,long,long,long);
#pragma aux setsprite modify exact [eax ebx ecx edx]
void updatesector(long,long,short *);
#pragma aux updatesector modify exact [eax ebx edx]
extern volatile unsigned char space_pressed;
#define KB_ClearKeyDown(x) (space_pressed=0)
#define sc_Space 57
extern long cameradist,cameraclock;
extern struct input sync[MAXPLAYERS];

/* The original runtime inlines this conditional helper. Its unused standalone
 * body is omitted during placement. The six compiler tables remain.
 * Deer's hunting callbacks, sector tags and player extensions follow RDH.EXE.
 */
void parseifelse(long condition)
{
    if( condition )
    {
        insptr+=2;
        parse();
    }
    else
    {
        insptr = (long *) *(insptr+1);
        if(*insptr == 10)
        {
            insptr+=2;
            parse();
        }
    }
}

int has_trophy_hit(short);
#pragma aux has_trophy_hit modify exact [eax]
int get_hunt_pause(void);
#pragma aux get_hunt_pause modify exact [eax]
void aim_at_nearest_bait(short);
#pragma aux aim_at_nearest_bait modify exact [eax]
int find_new_spot(short);
#pragma aux find_new_spot modify exact [eax]
void leave_hunt_droppings(short);
#pragma aux leave_hunt_droppings modify exact [eax]
void leave_hunt_tracks(short);
#pragma aux leave_hunt_tracks modify exact [eax]
int is_upwind_of_player(short,short);
#pragma aux is_upwind_of_player modify exact [eax]
int player_touched_sprite(struct sprite_record *,short);
#pragma aux player_touched_sprite modify exact [eax]
int footstep_sound(struct sprite_record *,short);
#pragma aux footstep_sound modify exact [eax]
int player_fired_gun_near(struct sprite_record *,short);
#pragma aux player_fired_gun_near modify exact [eax]
void __pascal debug_line(unsigned,unsigned);
#pragma aux (__pascal) debug_line modify exact [eax ebx ecx edx]
extern const char source_name[],integer_format[];
void hunt_sprite_sound(unsigned short,short);
#pragma aux hunt_sprite_sound modify exact [eax edx]

/* Keep the random turn in EAX in both arms of opcode 133. This register
 * constraint emits no instructions. */
extern int turn_in_eax(int);
#pragma aux turn_in_eax = parm nomemory [eax] value [eax] modify exact nomemory [];

/* The actor height and the player's sprite index enter separate opcode
 * 51 tests through EDX. Neither register constraint emits instructions. */
extern struct sprite_record *actor_in_edx(struct sprite_record *);
#pragma aux actor_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];
extern int player_sprite_in_edx(int);
#pragma aux player_sprite_in_edx = parm nomemory [edx] value [edx] modify exact nomemory [];

char parse(void)
{
    long j, l, s, nextj;
    /* Keep the four corner checks in one function-scope sectors slot. */
    short probe_sector;

    if(killit_flag) return 1;

    switch(*insptr)
    {
        case 3:
            insptr++;
            parseifelse( rnd(*insptr));
            break;
        case 45:

            if(g_x > 1024)
            {
                short sclip, angdif;

                if( badguy(g_sp) && g_sp->xrepeat > 56 )
                {
                    sclip = 3084;
                    angdif = 48;
                }
                else
                {
                    sclip = 768;
                    angdif = 16;
                }

                /* The trace result is live only after the clip settings are known. */
                {
                    short temphit;

                    j = hit_sprite_distance(g_i,&temphit);
                    if(j == (1<<30))
                    {
                        parseifelse(1);
                        break;
                    }
                    if(j > sclip)
                    {
                        if(temphit >= 0 && sprites[temphit].picnum == g_sp->picnum)
                            j = 0;
                        else
                        {
                            g_sp->ang += angdif;j = hit_sprite_distance(g_i,&temphit);g_sp->ang -= angdif;
                            if(j > sclip)
                            {
                                if(temphit >= 0 && sprites[temphit].picnum == g_sp->picnum)
                                    j = 0;
                                else
                                {
                                    g_sp->ang -= angdif;j = hit_sprite_distance(g_i,&temphit);g_sp->ang += angdif;
                                    if( j > 768 )
                                    {
                                        if(temphit >= 0 && sprites[temphit].picnum == g_sp->picnum)
                                            j = 0;
                                        else j = 1;
                                    }
                                    else j = 0;
                                }
                            }
                            else j = 0;
                        }
                    }
                    else j =  0;
                }
            }
            else j = 1;

            parseifelse(j);
            break;
        case 91:
            j = cansee(g_sp->x,g_sp->y,g_sp->z-((TRAND&41)<<8),g_sp->sectnum,players[g_p].posx,players[g_p].posy,players[g_p].posz/*-((TRAND&41)<<8)*/,sprites[players[g_p].i].sectnum);
            parseifelse(j);
            if( j ) hittype[g_i].timetosleep = SLEEPTIME;
            break;
        case 110:
            j = cansee(g_sp->x,g_sp->y,g_sp->z,g_sp->sectnum,players[g_p].posx,players[g_p].posy,players[g_p].posz,sprites[players[g_p].i].sectnum);
            parseifelse(j);
            if( j ) hittype[g_i].timetosleep = SLEEPTIME;
            break;

        case 49:
            parseifelse(hittype[g_i].actorstayput == -1);
            break;
        case 5:
        {
            struct sprite_record *s;
            short sect;
            s=&sprites[players[g_p].i];
            if(sintable[g_sp->ang&2047]*(s->y-g_sp->y) + (s->x-g_sp->x)*sintable[(g_sp->ang+512)&2047] >= 0)
                j=cansee(g_sp->x,g_sp->y,g_sp->z-(TRAND%(52<<8)),g_sp->sectnum,
                    s->x,s->y,players[g_p].oposz-(TRAND%(32<<8)),players[g_p].cursectnum);
            else j=0;
            parseifelse(j==1);
            break;
        }
        case 6:
            parseifelse(has_trophy_hit(g_i) == 1);
            break;
        case 27:
            parseifelse( ifsquished(g_i, g_p) == 1);
            break;
        case 26:
            {
                j = g_sp->extra;
                if(g_sp->picnum == APLAYER)
                    j--;
                parseifelse(j < 0);
            }
            break;
        case 24:
            insptr++;
            g_t[5] = *insptr;
            g_t[4] = *(long *)(g_t[5]);       // Action
            g_t[1] = *(long *)(g_t[5]+4);       // move
            g_sp->hitag = *(long *)(g_t[5]+8);    // Ai
            g_t[0] = g_t[2] = g_t[3] = 0;
            if(g_sp->hitag&random_angle)
                g_sp->ang = TRAND&2047;
            insptr++;
            break;
        case 7:
            insptr++;
            g_t[2] = 0;
            g_t[3] = 0;
            g_t[4] = *insptr;
            insptr++;
            break;

        case 8:
            insptr++;
            if(get_hunt_pause()) parseifelse(0);
            else parseifelse(g_x < *insptr);
            if(g_x > MAXSLEEPDIST && hittype[g_i].timetosleep == 0)
                hittype[g_i].timetosleep = SLEEPTIME;
            break;
        case 9:
            insptr++;
            parseifelse(g_x > *insptr);
            if(g_x > MAXSLEEPDIST && hittype[g_i].timetosleep == 0)
                hittype[g_i].timetosleep = SLEEPTIME;
            break;
        case 10:
            insptr = (long *) *(insptr+1);
            break;
        case 100:
            insptr++;
            g_sp->extra += *insptr;
            insptr++;
            break;
        case 11:
            insptr++;
            g_sp->extra = *insptr;
            insptr++;
            break;
        case 133:
            switch (TRAND&1)
            {
            case 0:
                g_sp->ang = (g_sp->ang + 512 + (turn_in_eax(TRAND) & 511)) & 2047;
                break;
            case 1:
                g_sp->ang = (g_sp->ang - 512 - (turn_in_eax(TRAND) & 511)) & 2047;
                break;
            }
            insptr++;
            break;
        case 136:
            /* Deer only spawns on the second step of this four-step event. */
            word_119BD8++;
            switch(word_119BD8)
            {
                case 1:
                case 3:
                    break;
                case 2:
                    spawn(g_i, MINION);
                    break;
                case 4:
                    operateactivators(666, players[g_p].i);
                    break;
            }
            insptr++;
            break;
        case 146:
            g_sp->ang = TRAND&2047;
            g_sp->xvel = 25;
            insptr++;
            break;
        case 137:
            operateactivators(667,players[g_p].i);
            insptr++;
            break;
        case 138:
            if (word_119BDA)
            {
                word_119BDA--;
                spawn(g_i, RABBIT);
            }
            insptr++;
            break;
        case 139:
            if (g_sp->pal == 31)
                earthquaketime = 4;
            else if (g_sp->pal == 32)
                earthquaketime = 6;
            insptr++;
            break;
        case 143:
            if (word_119BDC == 0)
            {
                short rnum = (TRAND&3)+1;
                if (rnum == 4)
                {
                    spritesound(262, g_i);
                    word_119BDC = 262;
                }
                else if (rnum == 1)
                {
                    spritesound(272, g_i);
                    word_119BDC = 272;
                }
                else if (rnum == 2)
                {
                    spritesound(273, g_i);
                    word_119BDC = 273;
                }
                else
                {
                    spritesound(273, g_i);
                    word_119BDC = 273;
                }
            }
            else
            {
                if (sounds[word_119BDC].count == 0)
                    spritesound(word_119BDC, g_i);
            }
            insptr++;
            break;
        case 144:
            if (sounds[411].count == 0)
                spritesound(411, g_i);
            insptr++;
            break;
        case 94:
            insptr++;

            if(ud.coop >= 1 && ud.multimode > 1)
            {
                if(*insptr == 0)
                {
                    for(j=0;j < players[g_p].weapreccnt;j++)
                        if( g_sp->picnum == players[g_p].weaprecs[j] )
                            break;

                    parseifelse(j < players[g_p].weapreccnt && g_sp->owner == g_i);
                }
                else if(players[g_p].weapreccnt < 256)
                {
                    players[g_p].weaprecs[players[g_p].weapreccnt++] = g_sp->picnum;
                    parseifelse(g_sp->owner == g_i);
                }
            }
            else parseifelse(0);
            break;
        case 95:
            insptr++;
            if(g_sp->picnum == APLAYER)
                g_sp->pal = players[g_sp->yvel].palookup;
            else g_sp->pal = hittype[g_i].tempang;
            hittype[g_i].tempang = 0;
            break;
        case 104:
            insptr++;
            checkweapons(&players[g_sp->yvel]);
            break;
        case 106:
            insptr++;
            break;
        case 97:
            insptr++;
            if(sounds[g_sp->yvel].count == 0)
                spritesound(g_sp->yvel,g_i);
            break;
        case 96:
            insptr++;

            if( ud.multimode > 1 && g_sp->picnum == APLAYER )
            {
                if(players[otherp].quick_kick == 0)
                    players[otherp].quick_kick = 14;
            }
            else if(g_sp->picnum != APLAYER && players[g_p].quick_kick == 0)
                players[g_p].quick_kick = 14;
            break;
        case 28:
            insptr++;

            j = ((*insptr)-g_sp->xrepeat)<<1;
            g_sp->xrepeat += ksgn(j);

            insptr++;

            if( ( g_sp->picnum == APLAYER && g_sp->yrepeat < 36 ) || *insptr < g_sp->yrepeat || ((g_sp->yrepeat*(tilesizy[g_sp->picnum]+8))<<2) < (hittype[g_i].floorz - hittype[g_i].ceilingz) )
            {
                j = ((*insptr)-g_sp->yrepeat)<<1;
                if( klabs(j) ) g_sp->yrepeat += ksgn(j);
            }

            insptr++;

            break;
        case 99:
            insptr++;
            g_sp->xrepeat = (char) *insptr;
            insptr++;
            g_sp->yrepeat = (char) *insptr;
            insptr++;
            break;
        case 13:
            break;
        case 127:
            insptr++;
            parseifelse((short)*insptr == ambientlotag[g_sp->ang]);
            break;
        case 128:
            insptr++;
            if (*insptr == 0)
                parseifelse(ambienthitag[g_sp->ang] > g_x);
            else if (*insptr == 1)
                parseifelse(ambienthitag[g_sp->ang] < g_x);
            insptr++;
            break;
        case 126:
            insptr++;
            hunt_sprite_sound(ambientlotag[g_sp->ang],g_i);
            break;
        case 125:
            insptr++;
            if (sounds[ambientlotag[g_sp->ang]].count == 0)
                hunt_sprite_sound(ambientlotag[g_sp->ang],g_i);
            break;
        case 87:
            insptr++;
            if( sounds[*insptr].count == 0 )
                hunt_sprite_sound((short) *insptr,g_i);
            insptr++;
            break;
        case 89:
            insptr++;
            if( sounds[*insptr].count > 0 )
                stopsound((short)*insptr);
            insptr++;
            break;
        case 92:
            insptr++;
            if(g_p == screenpeek || ud.coop==1)
                hunt_sprite_sound((short) *insptr,players[screenpeek].i);
            insptr++;
            break;
        case 124:
            insptr++;
            aim_at_nearest_bait(g_i);
            break;
        case 141:
            insptr++;
            players[myconnectindex].level_exit_ticks = 150;
            break;
        case 119:
            insptr++;
            parseifelse(g_sp->extra > (short)*insptr);
            break;
        case 120:
            insptr++;
            parseifelse(g_sp->extra < (short)*insptr);
            break;
        case 15:
            insptr++;
            hunt_sprite_sound((short) *insptr,g_i);
            insptr++;
            break;
        case 84:
            insptr++;
            players[g_p].tipincs = 26;
            break;
        case 112:
            if (g_sp->filler == 1)
            {
                j = 1;
                g_sp->filler++;
            }
            else
                j = 0;
            parseifelse(j > 0);
            break;
        case 111:
            parseifelse(find_new_spot(g_i));
            break;
        case 123:
            insptr++;
            leave_hunt_droppings(g_i);
            break;
        case 16:
            insptr++;
            g_sp->xoffset = 0;
            g_sp->yoffset = 0;

            {
                long c;
                short sphit;

                sphit = 0;
                if (sectors[g_sp->sectnum].lotag == 801)
                {
                    if (g_sp->picnum == ROCK)
                    {
                        spawn(g_i, ROCK2);
                        spawn(g_i, ROCK2);
                        deletesprite(g_i);
                    }
                }
                else if (sectors[g_sp->sectnum].lotag == 802)
                {
                    if (g_sp->picnum != APLAYER && badguy(g_sp) && g_sp->z == hittype[g_i].floorz-FOURSLEIGHT)
                    {
                        guts(g_sp, JIBS6, 5, g_p);
                        spritesound(SQUISHED, g_i);
                        deletesprite(g_i);
                    }
                }
                else if (sectors[g_sp->sectnum].lotag == 803)
                {
                    if (g_sp->picnum == ROCK2)
                        deletesprite(g_i);
                }
                else
                if(sectors[g_sp->sectnum].lotag == 800)
                {
                    if (g_sp->picnum == 40)
                    {
                        deletesprite(g_i);
                        break;
                    }
                    if (g_sp->picnum != APLAYER && (badguy(g_sp) || g_sp->picnum == HEN || g_sp->picnum == COW || g_sp->picnum == DOGRUN || g_sp->picnum == RABBIT) && g_sp->filler < 128)
                    {
                        g_sp->z = hittype[g_i].floorz-FOURSLEIGHT;
                        g_sp->zvel = 8000;
                        g_sp->extra = 0;
                        g_sp->filler++;
                        sphit = 1;
                    }
                    else if (g_sp->picnum != APLAYER)
                    {
                        if (!g_sp->filler)
                            deletesprite(g_i);
                        break;
                    }
                    hittype[g_i].picnum = SHOTSPARK1;
                    hittype[g_i].extra = 1;
                }
                else if (sectors[g_sp->sectnum].floorpicnum == RRTILE7820 || sectors[g_sp->sectnum].floorpicnum == RRTILE7768)
                {
                    if (g_sp->picnum != MINION && g_sp->pal != 19)
                    {
                        if ((TRAND&3) == 1)
                        {
                            hittype[g_i].picnum = SHOTSPARK1;
                            hittype[g_i].extra = 5;
                        }
                    }
                }
                if( floor_space(g_sp->sectnum) )
                    c = 0;
                else
                {
                    if( ceiling_space(g_sp->sectnum) || sectors[g_sp->sectnum].lotag == 2)
                        c = gc/6;
                    else c = gc;
                }

                if( hittype[g_i].cgg <= 0 || (sectors[g_sp->sectnum].floorstat&2) )
                {
                    get_global_z(g_i);
                    hittype[g_i].cgg = 6;
                }
                else hittype[g_i].cgg --;

                if( g_sp->z < (hittype[g_i].floorz-FOURSLEIGHT) )
                {
                    g_sp->zvel += c;
                    g_sp->z+=g_sp->zvel;

                    if(g_sp->zvel > 6144) g_sp->zvel = 6144;
                }
                else
                {
                    g_sp->z = hittype[g_i].floorz - FOURSLEIGHT;

                    if( badguy(g_sp) || ( g_sp->picnum == APLAYER && g_sp->owner >= 0) )
                    {

                        if( g_sp->zvel > 3084 && g_sp->extra <= 1)
                        {
                            if(g_sp->pal != 1 && g_sp->picnum != DRONE)
                            {
                                if(g_sp->picnum == APLAYER && g_sp->extra > 0)
                                    goto SKIPJIBS;
                                if (sphit)
                                {
                                    guts(g_sp,JIBS6,5,g_p);
                                    spritesound(69,g_i);
                                }
                                else
                                {
                                    guts(g_sp,JIBS6,15,g_p);
                                    spritesound(69,g_i);
                                    spawn(g_i,BLOODPOOL);
                                }
                            }

                            SKIPJIBS:

                            hittype[g_i].picnum = SHOTSPARK1;
                            hittype[g_i].extra = 1;
                            g_sp->zvel = 0;
                        }
                        else if(g_sp->zvel > 2048 && sectors[g_sp->sectnum].lotag != 1)
                        {

                            j = g_sp->sectnum;
                            pushmove(&g_sp->x,&g_sp->y,&g_sp->z,&j,128L,(4L<<8),(4L<<8),CLIPMASK0);
                            if(j != g_sp->sectnum && j >= 0 && j < MAXSECTORS)
                                changespritesect(g_i,j);

                        }
                    }
                    if(sectors[g_sp->sectnum].lotag == 1)
                        switch (g_sp->picnum)
                        {
                            case HULKBOAT:
                                g_sp->z += (12<<8);
                                break;
                            case MINIONBOAT:
                                g_sp->z += (3<<8);
                                break;
                            case EMPTYBOAT:
                                g_sp->z += (6<<8);
                                break;
                            case DRONE:
                                break;
                            case BIKER:
                                g_sp->z += (24<<8);
                                break;
                            default:
                                g_sp->z += (24<<8);
                                break;
                        }
                    else g_sp->zvel = 0;
                }
            }
            break;
        case 4:
        case 12:
        case 18:
            return 1;
        case 30:
            insptr++;
            return 1;
        case 2:
            insptr++;
            if( players[g_p].ammo_amount[*insptr] >= max_ammo_amount[*insptr] )
            {
                killit_flag = 2;
                break;
            }
            addammo( *insptr, &players[g_p], *(insptr+1) );
            if(players[g_p].curr_weapon == KNEE_WEAPON)
                if( players[g_p].gotweapon[*insptr] )
                    /* Fetch the signed weapon argument before the player address. */
                    addweapon( &players[g_p], *(const volatile long *)insptr );
            insptr += 2;
            break;
        case 86:
            insptr++;
            spawn_money(g_sp,*insptr);
            insptr++;
            break;
        case 102:
            insptr++;
            spawn_mail(g_sp,*insptr);
            insptr++;
            break;
        case 105:
            insptr++;
            hittype[g_i].timetosleep = (short)*insptr;
            insptr++;
            break;
        case 103:
            insptr++;
            spawn_paper(g_sp,*insptr);
            insptr++;
            break;
        case 88:
            insptr++;
            insptr++;
            break;
        case 93:
            insptr++;
            sprite_glass(g_i,*insptr);
            insptr++;
            break;
        case 22:
            insptr++;
            killit_flag = 1;
            break;
        case 23:
            insptr++;
            if( players[g_p].gotweapon[*insptr] == 0 ) addweapon( &players[g_p], *insptr );
            else if( players[g_p].ammo_amount[*insptr] >= max_ammo_amount[*insptr] )
            {
                 killit_flag = 2;
                 break;
            }
            addammo( *insptr, &players[g_p], *(insptr+1) );
            if(players[g_p].curr_weapon == KNEE_WEAPON)
                if( players[g_p].gotweapon[*insptr] )
                    addweapon( &players[g_p], *insptr );
            insptr+=2;
            break;
        case 68:
            insptr++;
            debug_line((unsigned)source_name,0x555);
            printf(integer_format,*insptr);
            insptr++;
            break;
        case 69:
            insptr++;
            players[g_p].timebeforeexit = *insptr;
            players[g_p].customexitsound = -1;
            ud.eog = 1;
            insptr++;
            break;
        case 113:
            insptr++;
            players[g_p].drink_amt += *insptr;
            j = sprites[players[g_p].i].extra;
            if (j > 0)
                j += *insptr;
            if (j > max_player_health * 2)
                j = max_player_health * 2;
            if (j < 0)
                j = 0;

            if(ud.god == 0)
            {
                if(*insptr > 0)
                {
                    if( ( j - *insptr ) < (max_player_health>>2) &&
                        j >= (max_player_health>>2) )
                            spritesound(DUKE_GOTHEALTHATLOW,players[g_p].i);

                    players[g_p].last_extra = j;
                }

                sprites[players[g_p].i].extra = j;
            }
            if (players[g_p].drink_amt > 100)
                players[g_p].drink_amt = 100;
            players[g_p].at596 = 1;

            if (sprites[players[g_p].i].extra >= max_player_health)
            {
                sprites[players[g_p].i].extra = max_player_health;
                players[g_p].last_extra = max_player_health;
            }
            insptr++;
            break;
        case 117:
            insptr++;
            move_sprite_engine(g_i,sintable[(g_sp->ang+1024)&2047]>>10,sintable[(g_sp->ang+512)&2047]>>10,g_sp->zvel,CLIPMASK0);
            break;
        case 118:
            insptr++;
            move_sprite_engine(g_i,sintable[(g_sp->ang-0)&2047]>>10,sintable[(g_sp->ang-512)&2047]>>10,g_sp->zvel,CLIPMASK0);
            break;
        case 116:
            insptr++;
            leave_hunt_tracks(g_i);
            break;
        case 115:
            insptr++;
            {
                /* Keep the marker index ahead of the tags and the sector after lotag. */
                struct sprite_record *js;
                short wi, wj;
                short spr;
                short hitag;
                short wallstart2, wallend2;
                short k, jj;
                short nextk, nextjj;
                short lotag, sectnum;
                short wallstart, wallend;

                /* This sector must contain the RRTILE63 marker that supplies spr and lotag. */
                hitag = 0;
                k = headspritesect[g_sp->sectnum];
                while (k != -1)
                {
                    nextk = nextspritesect[k];
                    if (sprites[k].picnum == RRTILE63)
                    {
                        lotag = sprites[k].lotag;
                        spr = k;
                        if (sprites[k].hitag)
                            hitag = sprites[k].hitag;
                    }
                    k = nextk;
                }
                jj = headspritestat[100];
                while (jj >= 0)
                {
                    nextjj = nextspritestat[jj];
                    js = &sprites[jj];
                    if (hitag)
                        if (hitag == js->hitag)
                    {
                        k = headspritesect[js->sectnum];
                        while (k != -1)
                        {
                            nextk = nextspritesect[k];
                            if (sprites[k].picnum == DESTRUCTO)
                            {
                                hittype[k].picnum = SHOTSPARK1;
                                hittype[k].extra = 1;
                            }
                            k = nextk;
                        }
                    }
                    if (sprites[spr].sectnum != js->sectnum)
                        if (lotag == js->lotag)
                    {
                        sectnum = sprites[spr].sectnum;
                        wallstart = sectors[sectnum].wallptr;
                        wallend = wallstart+sectors[sectnum].wallnum;
                        wallstart2 = sectors[js->sectnum].wallptr;
                        wallend2 = wallstart2+sectors[js->sectnum].wallnum;
                        for (wi = wallstart,wj = wallstart2; wi < wallend; wi++,wj++)
                        {
                            walls[wi].picnum = walls[wj].picnum;
                            walls[wi].overpicnum = walls[wj].overpicnum;
                            walls[wi].shade = walls[wj].shade;
                            walls[wi].xrepeat = walls[wj].xrepeat;
                            walls[wi].yrepeat = walls[wj].yrepeat;
                            walls[wi].xpanning = walls[wj].xpanning;
                            walls[wi].ypanning = walls[wj].ypanning;
                            if (walls[wi].nextwall != -1)
                            {
                                walls[wi].cstat = 0;
                                walls[walls[wi].nextwall].cstat = 0;
                            }
                        }
                        sectors[sectnum].floorz = sectors[js->sectnum].floorz;
                        sectors[sectnum].ceilingz = sectors[js->sectnum].ceilingz;
                        sectors[sectnum].ceilingstat = sectors[js->sectnum].ceilingstat;
                        sectors[sectnum].floorstat = sectors[js->sectnum].floorstat;
                        sectors[sectnum].ceilingpicnum = sectors[js->sectnum].ceilingpicnum;
                        sectors[sectnum].ceilingheinum = sectors[js->sectnum].ceilingheinum;
                        sectors[sectnum].ceilingshade = sectors[js->sectnum].ceilingshade;
                        sectors[sectnum].ceilingpal = sectors[js->sectnum].ceilingpal;
                        sectors[sectnum].ceilingxpanning = sectors[js->sectnum].ceilingxpanning;
                        sectors[sectnum].ceilingypanning = sectors[js->sectnum].ceilingypanning;
                        sectors[sectnum].floorpicnum = sectors[js->sectnum].floorpicnum;
                        sectors[sectnum].floorheinum = sectors[js->sectnum].floorheinum;
                        sectors[sectnum].floorshade = sectors[js->sectnum].floorshade;
                        sectors[sectnum].floorpal = sectors[js->sectnum].floorpal;
                        sectors[sectnum].floorxpanning = sectors[js->sectnum].floorxpanning;
                        sectors[sectnum].floorypanning = sectors[js->sectnum].floorypanning;
                        sectors[sectnum].visibility = sectors[js->sectnum].visibility;
                        sectors[sectnum].filler = sectors[js->sectnum].filler;
                        sectors[sectnum].lotag = sectors[js->sectnum].lotag;
                        sectors[sectnum].hitag = sectors[js->sectnum].hitag;
                        sectors[sectnum].extra = sectors[js->sectnum].extra;
                    }
                    jj = nextjj;
                }
                k = headspritesect[g_sp->sectnum];
                while (k != -1)
                {
                    nextk = nextspritesect[k];
                    switch (sprites[k].picnum)
                    {
                        case DESTRUCTO:
                        case RRTILE63:
                        case TORNADO:
                        case APLAYER:
                        case COOT:
                            break;
                        default:
                            deletesprite(k);
                            break;
                    }
                    k = nextk;
                }
            }
            break;
        case 114:
            insptr++;
            players[g_p].eat += *insptr;
            if (players[g_p].eat > 100)
            {
                players[g_p].eat = 100;
            }
            players[g_p].drink_amt -= *insptr;
            if (players[g_p].drink_amt < 0)
                players[g_p].drink_amt = 0;
            j = sprites[players[g_p].i].extra;
            if (g_sp->picnum != ATOMICHEALTH)
            {
                if (j > max_player_health && *insptr > 0)
                {
                    insptr++;
                    break;
                }
                else
                {
                    if (j > 0)
                        j += (*insptr)*3;
                    if ( j > max_player_health && *insptr > 0 )
                        j = max_player_health;
                }
            }
            else
            {
                if( j > 0 )
                    j += *insptr;
                if ( j > (max_player_health<<1) )
                    j = (max_player_health<<1);
            }

            if(j < 0) j = 0;

            if(ud.god == 0)
            {
                if(*insptr > 0)
                {
                    if( ( j - *insptr ) < (max_player_health>>2) &&
                        j >= (max_player_health>>2) )
                            spritesound(229,players[g_p].i);

                    players[g_p].last_extra = j;
                }

                sprites[players[g_p].i].extra = j;
            }

            insptr++;
            break;
        case 25:
            insptr++;

            j = sprites[players[g_p].i].extra;

            if(g_sp->picnum != ATOMICHEALTH)
            {
                if( j > max_player_health && *insptr > 0 )
                {
                    insptr++;
                    break;
                }
                else
                {
                    if(j > 0)
                        j += *insptr;
                    if ( j > max_player_health && *insptr > 0 )
                        j = max_player_health;
                }
            }
            else
            {
                if( j > 0 )
                    j += *insptr;
                if ( j > (max_player_health<<1) )
                    j = (max_player_health<<1);
            }

            if(j < 0) j = 0;

            if(ud.god == 0)
            {
                if(*insptr > 0)
                {
                    if( ( j - *insptr ) < (max_player_health>>2) &&
                        j >= (max_player_health>>2) )
                            spritesound(229,players[g_p].i);

                    players[g_p].last_extra = j;
                }

                sprites[players[g_p].i].extra = j;
            }

            insptr++;
            break;
        case 17:
            {
                long *tempscrptr;

                tempscrptr = insptr+2;

                insptr = (long *) *(insptr+1);
                while(1) if(parse()) break;
                insptr = tempscrptr;
            }
            break;
        case 29:
            insptr++;
            while(1) if(parse()) break;
            break;
        case 32:
            g_t[0]=0;
            insptr++;
            g_t[1] = *insptr;
            insptr++;
            g_sp->hitag = *insptr;
            insptr++;
            if(g_sp->hitag&random_angle)
                g_sp->ang = TRAND&2047;
            break;
        case 31:
            insptr++;
            if(g_sp->sectnum >= 0 && g_sp->sectnum < MAXSECTORS)
                spawn(g_i,*insptr);
            insptr++;
            break;
        case 33:
            insptr++;
            parseifelse( hittype[g_i].picnum == *insptr);
            break;
        case 21:
            insptr++;
            parseifelse(g_t[5] == *insptr);
            break;
        case 34:
            insptr++;
            parseifelse(g_t[4] == *insptr);
            break;
        case 35:
            insptr++;
            parseifelse(g_t[2] >= *insptr);
            break;
        case 36:
            insptr++;
            g_t[2] = 0;
            break;
        case 37:
            {
                short dnum;

                insptr++;
                dnum = *insptr;
                insptr++;

                if(g_sp->sectnum >= 0 && g_sp->sectnum < MAXSECTORS)
                    for(j=(*insptr)-1;j>=0;j--)
                {
                    if(dnum == SCRAP1)
                        s = 0;
                    else s = (TRAND%3);

                    l = egs(g_sp->sectnum,
                            g_sp->x+(TRAND&255)-128,(TRAND&255)+g_sp->y-128,g_sp->z-(8<<8)-(TRAND&8191),
                            dnum+s,g_sp->shade,32+(TRAND&15),32+(TRAND&15),
                            TRAND&2047,(TRAND&127)+32,
                            -(TRAND&2047),g_i,5);
                    if(dnum == SCRAP1)
                        sprites[l].yvel = weaponsandammosprites[j%14];
                    else sprites[l].yvel = -1;
                    sprites[l].pal = g_sp->pal;
                }
                insptr++;
            }
            break;
        case 52:
            insptr++;
            g_t[0] = (short) *insptr;
            insptr++;
            break;
        case 101:
            insptr++;
            g_sp->cstat |= (short)*insptr;
            insptr++;
            break;
        case 40:
            insptr++;
            g_sp->cstat = (short) *insptr;
            insptr++;
            break;
        case 140:
            insptr++;
            g_sp->clipdist = (char)*insptr;
            insptr++;
            break;
        case 142:
            insptr++;
            g_sp->picnum = (short)*insptr;
            insptr++;
            break;
        case 41:
            insptr++;
            parseifelse(g_t[1] == *insptr);
            break;
        case 42:
            insptr++;

            if(ud.multimode < 2)
            {
                if( lastsavedpos >= 0 && ud.recstat != 2 )
                {
                    players[g_p].game_mode = MODE_MENU;
                    KB_ClearKeyDown(sc_Space);
                    change_menu(15000);
                }
                else players[g_p].game_mode = MODE_RESTART;
                killit_flag = 2;
            }
            else
            {
                char respawn_pal;
                pick_random_spot(g_p);
                g_sp->x = hittype[g_i].bposx = players[g_p].bobposx = players[g_p].oposx = players[g_p].posx;
                g_sp->y = hittype[g_i].bposy = players[g_p].bobposy = players[g_p].oposy =players[g_p].posy;
                g_sp->z = hittype[g_i].bposy = players[g_p].oposz =players[g_p].posz;
                /* Watcom loads Y before computing X for this call. */
                updatesector(players[g_p].posx, *(const volatile long *)&players[g_p].posy,
                             &players[g_p].cursectnum);
                setsprite(players[g_p].i,players[g_p].posx,players[g_p].posy,players[g_p].posz+PHEIGHT);
                ((volatile struct sprite_record *)g_sp)->owner = g_i;
                respawn_pal = players[g_p].palookup;
                g_sp->cstat = 257;

                g_sp->shade = -12;
                g_sp->clipdist = 32;
                g_sp->xrepeat = 24;
                g_sp->yrepeat = 17;
                g_sp->xoffset = 0;
                g_sp->pal = respawn_pal;

                players[g_p].last_extra = g_sp->extra = max_player_health;
                players[g_p].wantweaponfire = -1;
                players[g_p].horiz = 100;
                players[g_p].on_crane = -1;
                players[g_p].frag_ps = g_p;
                players[g_p].horizoff = 0;
                players[g_p].opyoff = 0;
                players[g_p].wackedbyactor = -1;
                players[g_p].shield_amount = max_armour_amount;
                players[g_p].dead_flag = 0;
                players[g_p].pals_time = 0;
                players[g_p].footprintcount = 0;
                players[g_p].weapreccnt = 0;
                players[g_p].fta = 0;
                players[g_p].ftq = 0;
                players[g_p].posxv = players[g_p].posyv = 0;

                players[g_p].falling_counter = 0;

                hittype[g_i].extra = -1;
                hittype[g_i].owner = g_i;

                hittype[g_i].cgg = 0;
                hittype[g_i].movflag = 0;
                hittype[g_i].tempang = 0;
                hittype[g_i].actorstayput = -1;
                hittype[g_i].dispicnum = 0;
                hittype[g_i].owner = players[g_p].i;

                reset_inventory(g_p);
                reset_weapons(g_p);

                cameradist = 0;
                cameraclock = totalclock;
            }
            set_player_palette(&players[g_p]);

            break;
        case 130:
            parseifelse(ud.coop || numplayers > 2);
            break;
        case 129:
            parseifelse( klabs(g_sp->z-sectors[g_sp->sectnum].floorz) < (32<<8) && sectors[g_sp->sectnum].floorpicnum == 3073);
            break;
        case 43:
            parseifelse(sectors[g_sp->sectnum].hitag == 2003);
            break;
        case 131:
            parseifelse(players[g_p].MotoSpeed > 60);
            break;
        case 134:
            parseifelse(players[g_p].OnMotorcycle == 1);
            break;
        case 135:
            parseifelse(players[g_p].OnBoat == 1);
            break;
        case 145:
            g_sp->xrepeat--;
            g_sp->yrepeat--;
            parseifelse(g_sp->xrepeat <= 5);
            break;
        case 132:
            parseifelse(is_upwind_of_player(g_i,g_p));
            break;
        case 44:
            parseifelse(sectors[g_sp->sectnum].hitag == 2003 && klabs(g_sp->z-sectors[g_sp->sectnum].floorz) < (32<<8));
            break;
        case 46:
            insptr++;
            parseifelse(g_t[0] >= *insptr);
            break;
        case 53:
            insptr++;
            parseifelse(g_sp->picnum == *insptr);
            break;
        case 47:
            insptr++;
            g_t[0] = 0;
            break;
        case 48:
            {
                long item;

                insptr+=2;
                item = *(insptr-1);
                switch(item)
            {
                case 0:
                    players[g_p].steroids_amount = *insptr;
                    players[g_p].inven_icon = 2;
                    break;
                case 1:
                    players[g_p].shield_amount +=          *insptr;// 100;
                    if(players[g_p].shield_amount > max_player_health)
                        players[g_p].shield_amount = max_player_health;
                    break;
                case 2:
                    players[g_p].scuba_amount =             *insptr;// 1600;
                    players[g_p].inven_icon = 6;
                    break;
                case 3:
                    players[g_p].holoduke_amount =          *insptr;// 1600;
                    players[g_p].inven_icon = 3;
                    break;
                case 4:
                    players[g_p].jetpack_amount =           *insptr;// 1600;
                    players[g_p].inven_icon = 4;
                    break;
                case 6:
                    switch(g_sp->lotag)
                    {
                        case 100: players[g_p].keys[1] = 1;break;
                        case 101: players[g_p].keys[2] = 1;break;
                        case 102: players[g_p].keys[3] = 1;break;
                        case 103: players[g_p].keys[4] = 1;break;
                    }
                    break;
                case 7:
                    players[g_p].heat_amount = *insptr;
                    players[g_p].inven_icon = 5;
                    break;
                case 9:
                    players[g_p].inven_icon = 1;
                    players[g_p].firstaid_amount = *insptr;
                    break;
                case 10:
                    players[g_p].inven_icon = 7;
                    players[g_p].boot_amount = *insptr;
                    break;
            }
            insptr++;
            break;
            }
        case 50:
            actor_radius_notice(g_i,*(insptr+1),*(insptr+2),*(insptr+3),*(insptr+4),*(insptr+5));
            insptr+=6;
            break;
        case 51:
            {
                insptr++;

                l = *insptr;
                j = 0;

                s = g_sp->xvel;

                if( (l&8) && players[g_p].on_ground && (sync[g_p].bits&2) )
                       j = 1;
                else if( (l&16) && players[g_p].jumping_counter == 0 && !players[g_p].on_ground &&
                    players[g_p].poszv > 2048 )
                        j = 1;
                else if( (l&32) && players[g_p].jumping_counter > 348 )
                       j = 1;
                else if( (l&1) && s >= 0 && s < 8)
                       j = 1;
                else if( (l&2) && s >= 8 && !(sync[g_p].bits&(1<<5)) )
                       j = 1;
                else if( (l&4) && s >= 8 && sync[g_p].bits&(1<<5) )
                       j = 1;
                else if( (l&64) && (actor_in_edx(g_sp)->z-(48<<8)) > players[g_p].posz )
                       j = 1;
                else if( (l&128) && s <= -8 && !(sync[g_p].bits&(1<<5)) )
                       j = 1;
                else if( (l&256) && s <= -8 && (sync[g_p].bits&(1<<5)) )
                       j = 1;
                else if( (l&512) && player_touched_sprite(g_sp,g_p) )
                       j = 1;
                else if( (l&1024) && players[g_p].active_input && !get_hunt_pause() )
                       j = 1;
                else if( (l&2048) && players[g_p].jetpack_on )
                       j = 1;
                else if( (l&4096) && footstep_sound(g_sp,g_p) )
                       j = 1;
                else if( (l&8192) && player_fired_gun_near(g_sp,g_p))
                       j = 1;
                else if( (l&16384) && sprites[players[g_p].i].xrepeat > 8 && sprites[players[g_p].i].extra > 0 && players[g_p].timebeforeexit == 0 )
                       j = 1;
                else if( (l&32768) && sprites[player_sprite_in_edx(players[g_p].i)].extra <= 0 )
                       j = 1;
                else if( (l&65536L) )
                {
                    if(g_sp->picnum == APLAYER && ud.multimode > 1)
                        j = get_inc_angle(players[otherp].ang,
                            getangle(players[g_p].posx - players[otherp].posx,
                                     players[g_p].posy - players[otherp].posy));
                    else
                    {
                        /* Keep the actor X load separate from the Y calculation. */
                        const volatile long *x = &g_sp->x;
                        j = get_inc_angle(players[g_p].ang,
                            getangle(*x - players[g_p].posx,
                                     g_sp->y - players[g_p].posy));
                    }

                    if( j > -128 && j < 128 )
                        j = 1;
                    else
                        j = 0;
                }

                parseifelse((long) j);

            }
            break;
        case 56:
            insptr++;
            parseifelse(g_sp->extra <= *insptr);
            break;
        case 58:
            insptr += 2;
            guts(g_sp,*(insptr-1),*insptr,g_p);
            insptr++;
            break;
        case 59:
            insptr++;

            parseifelse( hittype[g_i].picnum == *insptr);
            break;
        case 121:
            insptr++;
            force_player_angle(&players[g_p]);
            players[g_p].posxv -= sintable[(players[g_p].ang+512)&2047]<<7;
            players[g_p].posyv -= sintable[players[g_p].ang&2047]<<7;
            return 0;
        case 61:
            insptr++;
            players[g_p].posxv -= sintable[(players[g_p].ang+512)&2047]<<10;
            players[g_p].posyv -= sintable[players[g_p].ang&2047]<<10;
            players[g_p].jumping_counter = 767;
            players[g_p].jumping_toggle = 1;
            return 0;
        case 62:
            insptr++;
            parseifelse( (( hittype[g_i].floorz - hittype[g_i].ceilingz ) >> 8 ) < *insptr);
            break;
        case 63:
            parseifelse( sync[g_p].bits&(1<<29));
            break;
        case 64:
            parseifelse(sectors[g_sp->sectnum].hitag==2000);
            break;
        case 65:
            parseifelse(ud.multimode > 1);
            break;
        case 66:
            insptr++;
            if( sectors[g_sp->sectnum].lotag == 0 )
            {
                neartag(g_sp->x,g_sp->y,g_sp->z-(32<<8),g_sp->sectnum,g_sp->ang,&neartagsector,&neartagwall,&neartagsprite,&neartaghitdist,768L,1);
                if( neartagsector >= 0 && isanearoperator(sectors[neartagsector].lotag) )
                    if( (sectors[neartagsector].lotag&0xff) == 23 || sectors[neartagsector].floorz == sectors[neartagsector].ceilingz )
                        if( (sectors[neartagsector].lotag&16384) == 0 )
                            if( (sectors[neartagsector].lotag&32768) == 0 )
                        {
                            j = headspritesect[neartagsector];
                            while(j >= 0)
                            {
                                if(sprites[j].picnum == ACTIVATOR)
                                    break;
                                j = nextspritesect[j];
                            }
                            if(j == -1)
                                operatesectors(neartagsector,g_i);
                        }
            }
            break;
        case 67:
            parseifelse(ceiling_space(g_sp->sectnum));
            break;

        case 74:
            insptr++;
            if(g_sp->picnum != APLAYER)
                hittype[g_i].tempang = g_sp->pal;
            g_sp->pal = *insptr;
            insptr++;
            break;

        case 77:
            insptr++;
            g_sp->picnum = *insptr;
            insptr++;
            break;

        case 70:
            parseifelse( dodge(g_sp) == 1);
            break;
        case 71:
            if( badguy(g_sp) )
                parseifelse( ud.respawn_monsters );
            else if( inventory(g_sp) )
                parseifelse( ud.respawn_inventory );
            else
                parseifelse( ud.respawn_items );
            break;
        case 72:
            insptr++;

            parseifelse( (hittype[g_i].floorz - g_sp->z) <= ((*insptr)<<8));
            break;
        case 73:
            insptr++;

            parseifelse( ( g_sp->z - hittype[g_i].ceilingz ) <= ((*insptr)<<8));
            break;
        case 14:

            insptr++;
            players[g_p].pals_time = *insptr;
            insptr++;
            /* Store each color byte before advancing the script pointer. */
            for (j = 0; j < 3; j++) {
                ((volatile char *)players[g_p].pals)[j] = *insptr;
                insptr++;
            }
            break;

/*        case 74:
            insptr++;
            get_global_z(g_i);
            parseifelse( (( hittype[g_i].floorz - hittype[g_i].ceilingz ) >> 8 ) >= *insptr);
            break;
*/
        case 78:
            insptr++;
            parseifelse( sprites[players[g_p].i].extra < *insptr);
            break;

        case 75: {
            insptr++;
            j = 0;
            switch (*(insptr++)) {
                case 0:
                    if (*insptr != players[g_p].steroids_amount)
                        j = 1;
                    break;
                case 1:
                    if (players[g_p].shield_amount != max_player_health)
                        j = 1;
                    break;
                case 2:
                    if (players[g_p].scuba_amount != *insptr)
                        j = 1;
                    break;
                case 3:
                    if (*insptr != players[g_p].holoduke_amount)
                        j = 1;
                    break;
                case 4:
                    if (players[g_p].jetpack_amount != *insptr)
                        j = 1;
                    break;
                case 6:
                    switch (g_sp->lotag) {
                        case 100:
                            if (players[g_p].keys[1])
                                j = 1;
                            break;
                        case 101:
                            if (players[g_p].keys[2])
                                j = 1;
                            break;
                        case 102:
                            if (players[g_p].keys[3])
                                j = 1;
                            break;
                        case 103:
                            if (players[g_p].keys[4])
                                j = 1;
                            break;
                    }
                    break;
                case 7:
                    if (players[g_p].heat_amount != *insptr)
                        j = 1;
                    break;
                case 9:
                    if (*insptr != players[g_p].firstaid_amount)
                        j = 1;
                    break;
                case 10:
                    if (players[g_p].boot_amount != *insptr)
                        j = 1;
                    break;
            }

            parseifelse(j);
            break;
        }
        case 38:
            insptr++;
            if( players[g_p].knee_incs == 0 && sprites[players[g_p].i].xrepeat >= 9 )
                if( cansee(g_sp->x,g_sp->y,g_sp->z-(4<<8),g_sp->sectnum,players[g_p].posx,players[g_p].posy,players[g_p].posz+(16<<8),sprites[players[g_p].i].sectnum) )
            {
                players[g_p].knee_incs = 1;
                if(players[g_p].weapon_pos == 0)
                    players[g_p].weapon_pos = -1;
                players[g_p].actorsqu = g_i;
            }
            break;
        case 90:
            probe_sector = g_sp->sectnum;
            j = 0;
            updatesector(g_sp->x+108, g_sp->y+108, &probe_sector);
            if (probe_sector == g_sp->sectnum)
            {
                updatesector(g_sp->x-108, g_sp->y-108, &probe_sector);
                if (probe_sector == g_sp->sectnum)
                {
                    updatesector(g_sp->x+108, g_sp->y-108, &probe_sector);
                    if (probe_sector == g_sp->sectnum)
                    {
                        updatesector(g_sp->x-108, g_sp->y+108, &probe_sector);
                        if (probe_sector == g_sp->sectnum)
                            j = 1;
                    }
                }
            }
            parseifelse(j);
            break;
        case 80:
            insptr++;
            FTA(*insptr,&players[g_p]);
            insptr++;
            break;
        case 81:
            parseifelse( floor_space(g_sp->sectnum));
            break;
        case 82:
            parseifelse( (hittype[g_i].movflag&49152) > 16384 );
            break;
        case 83:
            insptr++;
            switch(g_sp->picnum)
            {
                case FEM10:
                case NAKED1:
                case STATUE:
                    if(g_sp->yvel) operate_respawns(g_sp->yvel);
                    break;
                default:
                    if(g_sp->hitag >= 0) operate_respawns(g_sp->hitag);
                    break;
            }
            break;
        case 85:
            insptr++;
            parseifelse( g_sp->pal == *insptr);
            break;

        case 109:

            for(j=0;j<NUM_SOUNDS;j++)
                if( owners[j][0].index == g_i )
                    break;

            parseifelse( j == NUM_SOUNDS );
            break;
        default:
            killit_flag = 1;
            break;
    }
    return 0;
}
