/* EPB's eight-player team strip and flag capture checks.
 * Each sprite owner selects a tile. The slot's pointer supplies the
 * position, which need not belong to the same sprite. */
#include "team.h"
#include "player.h"
#include "roster.h"

#define APLAYER 532
#define SPLAT 635

extern long results[5];
extern long panel_x, panel_y;
extern void scan_sound_sprites(void);
extern void draw_scaled_tile(unsigned, unsigned, short, signed char, unsigned char, short);
extern void tag_number(int, int, int, int);

#ifdef GAME_UPDATE
extern long blink_timer, blink_state, panel_col;
extern void match_message(int);
/* This caller passes the complete slot owner. Build reads AX. */
extern int delete_owner(int);
#pragma aux delete_owner "deletesprite_" parm [eax] modify exact [eax];
#else
extern void gameexit(char *);
extern char finish[];
#endif

#define DRAW(tile, scale) draw_scaled_tile(panel_x, panel_y, tile, 0, 4, scale)
#define NUMBER(i) tag_number(panel_x, panel_y + 15ul, (i) + 1, 0)
#define AT_FLAG(x, y, fx, fy, radius) \
    ((x) >= (long)((fx) - (unsigned long)(radius)) && \
     (x) <= (long)((fx) + (unsigned long)(radius)) && \
     (y) >= (long)((fy) - (unsigned long)(radius)) && \
     (y) <= (long)((fy) + (unsigned long)(radius)))

void show_teams(void)
{
    struct Player *p = &ps[myconnectindex];
    short i;
    spritetype *s;

#ifdef GAME_UPDATE
    if (blink_timer <= 5)
        blink_timer++;
    else {
        blink_timer = 0;
        if (blink_state)
            blink_state = 0;
        else
            blink_state = 1;
    }
#endif
    if (!game_mode && deleted)
        return;
#ifdef GAME_UPDATE
    if (numplayers > 1)
        return;
#endif
    if (needs_teams)
        setup_teams();

    for (i = 0; i < 8; i++) {
#ifdef GAME_UPDATE
        /* The signed byte offset survives the first drawing call. */
        int offset = i * (int)sizeof(home[0]);
        DRAW(team_icon[i], -2);
        if (((struct Slot *)((unsigned char *)&home + offset))->current) {
            home[i].active = 1;
            if (!blink_state)
                DRAW(11, -2);
            else
                DRAW(12, -2);
            NUMBER(i);
            panel_x += 30ul;
            if (AT_FLAG(p->posx, p->posy, away_x, away_y, 150)) {
                results[0] += 1000ul;
                results[1] += 600ul;
                match_message(499);
                ps[myconnectindex].gm = 1;
            }
        }
        switch ((unsigned long)home[i].tile) {
        case APLAYER:
            break;
#else
        {
            short owner = home[i].owner;
            s = &sprite[owner];
        }
        switch ((unsigned short)s->picnum) {
        case APLAYER:
            DRAW(33, -2);
            if (!home[i].active)
                DRAW(SPLAT, 2);
            NUMBER(i);
            panel_x += 30ul;
            if (AT_FLAG(p->posx, p->posy, away_x, away_y, 100)) {
                results[0] += 1000ul;
                results[1] += 600ul;
                gameexit(finish);
            }
            break;
#endif
        case 0x23c: case 0x33c: case 0x93c: case 0xa3c:
        case 0xb3c: case 0xc3c: case 0xd3c:
#ifdef GAME_UPDATE
            panel_col += 10ul;
            if (home[i].active)
                NUMBER(i);
            else {
                DRAW(SPLAT, 2);
                delete_owner(home[i].owner);
            }
#else
            if (s->picnum == 0x23c) DRAW(33, -2);
            else if (s->picnum == 0x33c) DRAW(32, -2);
            else if (s->picnum == 0x93c) DRAW(32, -2);
            else if (s->picnum == 0xa3c) DRAW(30, -2);
            else if (s->picnum == 0xb3c) DRAW(34, -2);
            else if (s->picnum == 0xc3c) DRAW(34, -2);
            else if (s->picnum == 0xd3c) DRAW(31, -2);
            if (!home[i].active)
                DRAW(SPLAT, 2);
            NUMBER(i);
#endif
            panel_x += 30ul;
            home[i].s->pal = 0;
#ifdef GAME_UPDATE
            if (AT_FLAG(home[i].s->x, home[i].s->y, away_x, away_y, 350)) {
                results[0] += 1000ul;
                results[1] += 600ul;
                match_message(499);
                ps[myconnectindex].gm = 1;
            }
            break;
        default:
            DRAW(SPLAT, 2);
            panel_x += 30ul;
#else
            if (AT_FLAG(home[i].s->x, home[i].s->y, away_x, away_y, 100)) {
                results[0] += 1000ul;
                results[1] += 600ul;
                gameexit(finish);
            }
#endif
            break;
        }
        {
            short owner = away[i].owner;
            s = &sprite[owner];
        }
        switch ((unsigned short)s->picnum) {
        case 0x23a: case 0x33a: case 0x93a: case 0xa3a:
        case 0xb3a: case 0xc3a: case 0xd3a:
            away[i].s->pal = 2;
#ifdef GAME_UPDATE
            if (AT_FLAG(away[i].s->x, away[i].s->y, home_x, home_y, 350)) {
                match_message(498);
                results[2] += 600ul;
                ps[myconnectindex].gm = 1;
            }
#else
            /* Retail compares both edges as lower bounds. */
            if (away[i].s->x >= (long)(home_x - 100ul) && away[i].s->x >= (long)(home_x + 100ul) &&
                away[i].s->y >= (long)(home_y - 100ul) && away[i].s->y >= (long)(home_y + 100ul)) {
                results[2] += 600ul;
                gameexit(finish);
            }
#endif
            break;
        }
    }
    panel_x = 50;
#ifdef GAME_UPDATE
    panel_col = 80;
#endif
    scan_sound_sprites();
}
