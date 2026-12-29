/* Restored from the original Deer RDH.EXE instructions; see docs/RDH.md. */
#include "HUNTABS.H"
#include "SOUNDTBL.H"
#include "WEAPONS.H"

extern const char gun_near_trace1[], gun_near_trace2[];
void trace_player_index(short,const char *);
#pragma aux trace_player_index modify exact [eax]
void trace_sprite(struct sprite_record *,const char *);
#pragma aux trace_sprite modify exact [eax]
int player_touched_sprite(struct sprite_record *s, short player)
{
    int dx, dy;
    trace_sprite(s, gun_near_trace1);
    trace_player_index(player, gun_near_trace2);
    if (sounds[2].count)
        return 1;
    if (sounds[4].count)
        return 1;
    if (sounds[6].count)
        return 1;
    if (sounds[8].count) {
        dx = klabs(players[player].posx - s->x);
        dy = klabs(players[player].posy - s->y);
        if (dx + dy < 0x5a00)
            return 1;
    }
    return 0;
}
