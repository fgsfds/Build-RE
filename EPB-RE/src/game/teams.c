/* EPB's roster setup. The local player occupies the last home slot.
 * In the update the current player is active but cannot replace himself.
 * The active and owner fields are also read by weapons.c and sound_owner.c. */
#include "world.h"
#include "player.h"
#include "roster.h"

#define MAXSPRITES 4096
#define LOCAL_SLOT 7
#define APLAYER 532

struct Slot {
    spritetype *s;
    long active, owner, weapon;
#ifdef GAME_UPDATE
    long tile, unknown[5], current;
#endif
};
#ifdef GAME_UPDATE
typedef char team_size[sizeof(struct Slot) == 44 ? 1 : -1];
#else
typedef char team_size[sizeof(struct Slot) == 16 ? 1 : -1];
#endif

extern struct Slot home[8], away[8];
extern long home_count, away_count, deleted, needs_teams;
extern long sound_count_a, sound_count_b;
extern long home_x, home_y, home_z, away_x, away_y, away_z;
extern short myconnectindex;
extern long counter[MAXSPRITES], direction[MAXSPRITES];
extern int deletesprite(short);
#ifdef GAME_UPDATE
extern short numplayers;
extern long multimode, team_icon[8];
extern long saved_counter[MAXSPRITES], sprite_state[MAXSPRITES];
/* The update also clears the fourth array with Watcom's dword fill. */
extern void fill_dwords(long *, long, long);
#pragma aux fill_dwords "__STOSD" parm [eax] [ecx] [edx] modify exact [eax ecx];
#else
extern short headspritestat[], nextspritestat[];
#endif

int next_player(void)
{
    int i;
    for (i = 0; i < 8; i++)
#ifdef GAME_UPDATE
        if (home[i].active && !home[i].current)
#else
        if (home[i].active)
#endif
            return i;
    return -1;
}

void reset_teams(void)
{
    int i;
    for (i = 0; i < MAXSPRITES; i++) {
#ifdef GAME_UPDATE
        counter[i] = -1;
        direction[i] = -1;
        saved_counter[i] = -1;
#else
        counter[i] = 0;
        direction[i] = 0;
#endif
    }
}

/* The update saves the home tile and the icon for the team display.
 * Retail sets every away sprite to size 15 after the tile switch. */
#ifdef GAME_UPDATE
#define HOME_TILE(number, icon, size) do { \
    s->picnum = home[home_count].tile = number; \
    team_icon[home_count] = icon; \
    s->xrepeat = size; \
    s->yrepeat = size; \
} while (0)
#define AWAY_TILE(number, size) do { \
    s->picnum = number; \
    s->xrepeat = size; \
    s->yrepeat = size; \
} while (0)
#else
#define HOME_TILE(number, icon, size) do { \
    s->picnum = number; \
    s->xrepeat = size; \
    s->yrepeat = size; \
} while (0)
#define AWAY_TILE(number, size) s->picnum = number
#endif

void setup_teams(void)
{
    int j = 0;
    short i;
    spritetype *s;
#ifndef GAME_UPDATE
    short nexti;
#endif

    reset_teams();
#ifdef GAME_UPDATE
    for (; j < MAXSPRITES; j++) {
        s = &sprite[j];
        i = j;
#else
    for (; j < 15; j++) {
        i = headspritestat[j];
        while (i >= 0) {
            /* deletesprite can unlink this sprite from the status list. */
            nexti = nextspritestat[i];
            s = &sprite[i];
#endif
            switch ((unsigned short)s->picnum) {
            case 0xea3:
                home_x = s->x;
                home_y = s->y;
                home_z = s->z;
                break;
            case 0xea0:
                away_x = s->x;
                away_y = s->y;
                away_z = s->z;
                break;
            case APLAYER:
#ifdef GAME_UPDATE
                if (numplayers >= 2) {
                    s->cstat = 10;
                    break;
                }
#endif
                home[LOCAL_SLOT].active = 1;
#ifndef GAME_UPDATE
                home[LOCAL_SLOT].s->picnum = APLAYER;
#endif
                home[LOCAL_SLOT].s->x = ps[myconnectindex].posx;
                home[LOCAL_SLOT].s->y = ps[myconnectindex].posy;
#ifdef GAME_UPDATE
                home[LOCAL_SLOT].s->z = ps[myconnectindex].posz;
#endif
                home[LOCAL_SLOT].s->ang = ps[myconnectindex].ang;
#ifdef GAME_UPDATE
                home[LOCAL_SLOT].tile = APLAYER;
                {
                    short tile = home[LOCAL_SLOT].tile;
                    home[LOCAL_SLOT].s->picnum = tile;
                }
#endif
                home[LOCAL_SLOT].owner = i;
#ifdef GAME_UPDATE
                home[LOCAL_SLOT].current = 1;
#endif
                ps[myconnectindex].team_slot = LOCAL_SLOT;
                home[LOCAL_SLOT].weapon = home_roster[LOCAL_SLOT].values[4];
#ifdef GAME_UPDATE
                {
                    short weapon = home[LOCAL_SLOT].weapon;
                    ps[myconnectindex].curr_weapon = weapon;
                }
                team_icon[LOCAL_SLOT] = 33;
#else
                ps[myconnectindex].curr_weapon = home[LOCAL_SLOT].weapon;
#endif
                break;
            case 0x23c:
                if (home_count != LOCAL_SLOT) {
                    if (game_mode) {
                        s->xrepeat = 15;
                        s->yrepeat = 15;
                        if (home_roster[home_count].values[0] == 1) {
                            if (home_roster[home_count].name[0] >= 'A' &&
                                home_roster[home_count].name[0] <= 'F')
                                HOME_TILE(0xa3c, 32, 20);
                            else if (home_roster[home_count].name[0] >= 'G' &&
                                     home_roster[home_count].name[0] <= 'P')
                                HOME_TILE(0xb3c, 30, 20);
                            else
                                HOME_TILE(0xd3c, 31, 20);
                        } else {
                            if (home_roster[home_count].name[0] >= 'A' &&
                                home_roster[home_count].name[0] <= 'E')
                                HOME_TILE(0xd3c, 31, 20);
                            else if (home_roster[home_count].name[0] >= 'F' &&
                                     home_roster[home_count].name[0] <= 'P')
                                HOME_TILE(0x93c, 32, 20);
                            else
                                HOME_TILE(0x23c, 33, 15);
                        }
#ifdef GAME_UPDATE
                    }
                    home[home_count].s = s;
                    home[home_count].current = 0;
                    home[home_count].active = 1;
                    home[home_count].owner = i;
                    home[home_count].weapon = home_roster[home_count].values[4];
                    home_count++;
                    counter[i] = -1;
                } else {
                    deletesprite(i);
                    deleted++;
                }
                sprite_state[i] = 0;
#else
                        home[home_count].s = s;
                        home[home_count].owner = i;
                        home[home_count].active = 1;
                        home[home_count].weapon = home_roster[home_count].values[4];
                        home_count++;
                        counter[i] = 50;
                    } else {
                        deletesprite(i);
                        deleted++;
                    }
                }
#endif
                break;
            case 0x23a:
#ifdef GAME_UPDATE
                if (numplayers >= 2) {
                    deletesprite(i);
                    break;
                }
#endif
                if (!game_mode) {
                    deletesprite(i);
                    deleted++;
                    break;
                }
                if (away_roster[away_count].values[0] == 1) {
                    if (away_roster[away_count].name[0] >= 'A' &&
                        away_roster[away_count].name[0] <= 'F') {
                        s->picnum = 0xd3a;
                        s->xrepeat = 20;
                        s->yrepeat = 20;
                    } else if (away_roster[away_count].name[0] >= 'G' &&
                               away_roster[away_count].name[0] <= 'P') {
                        s->picnum = 0xb3a;
                        s->xrepeat = 20;
                        s->yrepeat = 20;
                    } else {
                        s->picnum = 0xd3a;
                        s->xrepeat = 20;
                        s->yrepeat = 20;
                    }
                } else {
                    if (away_roster[away_count].name[0] >= 'A' &&
                        away_roster[away_count].name[0] <= 'E')
                        AWAY_TILE(0x93a, 20);
                    else if (away_roster[away_count].name[0] >= 'F' &&
                             away_roster[away_count].name[0] <= 'P')
                        AWAY_TILE(0x93a, 20);
                    else
                        AWAY_TILE(0x23a, 15);
                }
#ifdef GAME_UPDATE
                away[away_count].active = 1;
                away[away_count].s = s;
                away[away_count].owner = i;
                away[away_count].weapon = away_roster[away_count].values[4];
                counter[i] = -1;
                sprite_state[i] = 0;
                away_count++;
                if (multimode >= 2)
                    s->picnum = APLAYER;
#else
                away[away_count].s = s;
                away[away_count].owner = i;
                away[away_count].active = 1;
                away[away_count].weapon = away_roster[away_count].values[4];
                s->xrepeat = 15;
                s->yrepeat = 15;
                counter[i] = 0;
                away_count++;
#endif
                break;
            }
#ifdef GAME_UPDATE
            sprite_state[i] = 0;
#else
            i = nexti;
        }
#endif
    }
    sound_count_a = home_count + 1;
    home_count = 0;
    sound_count_b = away_count;
    needs_teams = 0;
#ifdef GAME_UPDATE
    away_count = 0;
    fill_dwords(sprite_state, MAXSPRITES, 0);
#endif
}
