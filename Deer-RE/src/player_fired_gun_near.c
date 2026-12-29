/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "SOUNDTBL.H"
#include "WEAPONS.H"

extern const char sound_check_trace1[], sound_check_trace2[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
void trace_sprite(struct sprite_record *,const char *);
#pragma aux trace_sprite modify exact [eax]
/* The original switch deliberately falls through the later animal cases. */
int player_fired_gun_near(struct sprite_record *s, short player)
{
    trace_sprite(s, sound_check_trace1);
    trace_player_index(player, sound_check_trace2);
    switch (s->picnum) {
        case 0x10a4:
            if (sounds[41].count)
                return 1;
        case 0x1603:
            if (sounds[40].count)
                return 1;
        case 0x1351:
            if (sounds[42].count)
                return 1;
        case 0x1a02:
            if (sounds[43].count)
                return 1;
    }
    return 0;
}
