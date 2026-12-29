/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "SOUNDTBL.H"
#include "WEAPONS.H"

extern short view_player;
extern int ambient_sound;
extern const char ambient_poll_trace[], ambient_index_error[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
int sprite_sound(unsigned short,short);
#pragma aux sprite_sound modify exact [eax edx]
short sprite_index_ax(short);
#pragma aux sprite_index_ax = parm nomemory [ax] value [ax] modify exact [];
unsigned short ambient_number_bx(unsigned short);
#pragma aux ambient_number_bx = parm nomemory [bx] value [bx] modify exact [];
void ambient_loop(void)
{
    trace_player_index(view_player, ambient_poll_trace);
    if (ambient_sound) {
        if (ambient_sound < 0 || ambient_sound > 500)
            print_notice(ambient_index_error);
        else if (!sounds[ambient_sound].count)
            sprite_sound(ambient_number_bx((unsigned short)ambient_sound),
                         sprite_index_ax(players[view_player].i));
    }
}
