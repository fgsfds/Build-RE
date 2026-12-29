#include "WEAPONS.H"

extern const char arrow_player_label[], arrow_player_pointer[], arrow_allocation_error[],
    arrow_pointer_error[];
short insert_sprite(long, long);
#pragma aux insert_sprite modify exact [eax]

void spawn_hunt_arrow(short player)
{
    struct player_record *ps;
    struct sprite_record *s;
    short arrow, horizon;
    check_player(player, arrow_player_label);
    ps = &players[player];
    check_player_pointer(ps, arrow_player_pointer);
    arrow = insert_sprite(ps->cursectnum, 809);
    if (arrow < 0 || arrow >= 4096) {
        print_notice(arrow_allocation_error);
        return;
    }
    s = &sprites[arrow];
    if (!s) {
        print_notice(arrow_pointer_error);
        return;
    }
    s->x = ps->posx;
    s->y = ps->posy;
    s->z = ps->posz;
    s->ang = (ps->ang + 3) & 2047;
    s->xvel = sintable[(s->ang + 512) & 2047] >> 2;
    s->yvel = sintable[s->ang & 2047] >> 2;

    horizon = 100 - (short)ps->horiz;
    s->picnum = 3450;
    s->cstat = 1;
    s->owner = 0;
    s->clipdist = 4;
    s->xrepeat = 14;
    s->yrepeat = 14;
    s->shade = 0;
    s->xoffset = 0;
    s->yoffset = 0;
    s->lotag = 0;
    s->hitag = 0;
    s->extra = 0;
    s->pal = 0;
    s->zvel = (horizon + 1) << 9;
    s->cstat |= 0x8001;
}
