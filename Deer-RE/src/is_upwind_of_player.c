#include "HUNT.H"
#include "HUNTABS.H"

int is_upwind_of_player(short sprite, short player)
{
    struct sprite_record *s;
    struct player_record *ps;
    short angle;
    long difference;
    check_sprite(sprite, upwind_sprite_label);
    s = &sprites[sprite];
    check_sprite_pointer(s, upwind_pointer_label);
    check_player(player, upwind_player_label);
    ps = &players[player];
    check_player_pointer(ps, upwind_player_pointer_label);
    angle = get_angle(s->x - ps->posx, s->y - ps->posy) & 2047;
    difference = wind_angle - angle;
    difference = klabs(difference);
    return difference < 256;
}
