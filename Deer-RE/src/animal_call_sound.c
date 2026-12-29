/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "SOUNDTBL.H"
#include "WEAPONS.H"

extern const char touch_sprite_trace1[], touch_sprite_trace2[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
void trace_sprite(struct sprite_record *,const char *);
#pragma aux trace_sprite modify exact [eax]
int sprite_sound(unsigned short,short);
#pragma aux sprite_sound modify exact [eax edx]
extern int level;
extern const char touch_sprite_trace3[], touch_sprite_trace4[];
void trace_player(struct player_record *,const char *);
#pragma aux trace_player modify exact [eax]
void trace_sprite_index(short,const char *);
#pragma aux trace_sprite_index modify exact [eax]
int is_blocking_sprite(short);
#pragma aux is_blocking_sprite modify exact [eax]
short sprite_index_ax(short);
#pragma aux sprite_index_ax = parm nomemory [ax] value [ax] modify exact [];
/* The zero-byte AX identity retains the original short sprite-index load. */
void animal_call_sound(short i, short player)
{
    trace_player_index(player, touch_sprite_trace1);
    trace_player(&players[player], touch_sprite_trace2);
    trace_sprite_index(i, touch_sprite_trace3);
    trace_sprite(&sprites[i], touch_sprite_trace4);
    if (is_blocking_sprite(i))
        switch (level) {
            case 0:
                if (!sounds[12].count)
                    sprite_sound(12, sprite_index_ax(players[player].i));
                break;
            case 1:
                if (!sounds[16].count)
                    sprite_sound(16, sprite_index_ax(players[player].i));
                break;
            case 2:
                if (!sounds[20].count)
                    sprite_sound(20, sprite_index_ax(players[player].i));
                break;
            case 3:
                if (!sounds[24].count)
                    sprite_sound(24, sprite_index_ax(players[player].i));
                break;
        }
}
