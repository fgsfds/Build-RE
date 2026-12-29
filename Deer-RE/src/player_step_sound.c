/* Restored from the original Deer RDH.EXE instructions. See docs/RDH.md. */
#include "HUNTABS.H"
#include "WEAPONS.H"

extern const char footstep_trace1[], footstep_trace2[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
void trace_sprite(struct sprite_record *,const char *);
#pragma aux trace_sprite modify exact [eax]
int sprite_sound(unsigned short,short);
#pragma aux sprite_sound modify exact [eax edx]
extern int level;
extern const char footstep_trace3[];
void trace_player(struct player_record *,const char *);
#pragma aux trace_player modify exact [eax]
short sprite_index_ax(short);
#pragma aux sprite_index_ax = parm nomemory [ax] value [ax] modify exact [];
extern short headspritesect[1024],nextspritesect[4096];
extern int last_step_sprite;
int get_hunt_pause(void);
#pragma aux get_hunt_pause modify exact [eax]
int step_ready(int);
#pragma aux step_ready modify exact [eax]
void touch_feedback(int);
#pragma aux touch_feedback modify exact [eax]
unsigned short ambient_number_bx(unsigned short);
#pragma aux ambient_number_bx = parm nomemory [bx] value [bx] modify exact [];
struct player_record *player_cx(struct player_record *);
#pragma aux player_cx = parm nomemory [ecx] value [ecx] modify exact [ecx];
short sector_tag_dx(short);
#pragma aux sector_tag_dx = parm nomemory [dx] value [dx] modify exact [];
int bool_ax(int);
#pragma aux bool_ax = parm nomemory [eax] value [eax] modify exact [];
int result_dx(int);
#pragma aux result_dx = parm nomemory [edx] value [edx] modify exact [edx];
int sprite_y_si(int);
#pragma aux sprite_y_si = parm nomemory [esi] value [esi] modify exact [];
int sector_index_si(int);
#pragma aux sector_index_si = parm nomemory [esi] value [esi] modify exact [];

/* The register constraints above emit no instructions. Save the following
 * sprite before tracing the current one. An ordinary int lets Watcom
 * schedule the trace label load alongside the sprite address. */
void player_step_sound(short player, int step)
{
    struct player_record *p, *q;
    struct sprite_record *s;
    int i, foot, rustle;
    int next;
    short tag;
    if (get_hunt_pause())
        return;
    trace_player_index(player, footstep_trace1);
    p = &players[player];
    trace_player(p, footstep_trace2);
    tag = sector_tag_dx(sectors[p->cursectnum].hitag);
    q = player_cx(p);
    if (tag == 2003) {
        if (step == 0) {
            if (step_ready(5) == 1)
                sprite_sound(ambient_number_bx(81), sprite_index_ax(q->i));
        } else if (step == 1) {
            if (step_ready(5) == 1)
                sprite_sound(ambient_number_bx(80), sprite_index_ax(q->i));
        } else {
            if (step_ready(5) == 1)
                sprite_sound(ambient_number_bx(82), sprite_index_ax(q->i));
        }
    } else {
        if (step == 0) {
            if (step_ready(5) == 1) {
                switch (level) {
                    case 0:
                        sprite_sound(9, sprite_index_ax(p->i));
                        break;
                    case 1:
                        sprite_sound(13, sprite_index_ax(p->i));
                        break;
                    case 2:
                        sprite_sound(17, sprite_index_ax(p->i));
                        break;
                    case 3:
                        sprite_sound(21, sprite_index_ax(p->i));
                        break;
                }
            }
        } else if (step == 1) {
            if (step_ready(5) == 1) {
                switch (level) {
                    case 0:
                        sprite_sound(10, sprite_index_ax(p->i));
                        break;
                    case 1:
                        sprite_sound(14, sprite_index_ax(p->i));
                        break;
                    case 2:
                        sprite_sound(18, sprite_index_ax(p->i));
                        break;
                    case 3:
                        sprite_sound(22, sprite_index_ax(p->i));
                        break;
                }
            }
        } else {
            if (step_ready(5) == 1) {
                switch (level) {
                    case 0:
                        sprite_sound(11, sprite_index_ax(p->i));
                        break;
                    case 1:
                        sprite_sound(15, sprite_index_ax(p->i));
                        break;
                    case 2:
                        sprite_sound(19, sprite_index_ax(p->i));
                        break;
                    case 3:
                        sprite_sound(23, sprite_index_ax(p->i));
                        break;
                }
            }
        }
    }
    for (i = headspritesect[sector_index_si(q->cursectnum)]; i >= 0; i = next) {
        s = &sprites[i];
        next = nextspritesect[i];
        trace_sprite(s, footstep_trace3);
        switch ((unsigned short)s->picnum) {
            case 998:
            case 999:
            case 1007:
            case 1008:
                foot = 1;
                break;
            default:
                foot = 0;
        }
        if (bool_ax(foot)) {
            if (klabs(q->posx - s->x) + klabs(q->posy - s->y) < s->clipdist) {
                if (i == last_step_sprite)
                    return;
                sprite_sound(25, sprite_index_ax(q->i));
                touch_feedback(4096);
                last_step_sprite = i;
                return;
            }
        }
        switch ((unsigned short)s->picnum) {
            case 981:
            case 982:
                rustle = 1;
                break;
            default:
                rustle = 0;
        }
        if (bool_ax(rustle)) {
            if (result_dx(klabs(q->posx - s->x)) + klabs(q->posy - sprite_y_si(s->y)) < 124)
                touch_feedback(2048);
        }
    }
}
