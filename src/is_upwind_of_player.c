#include "HUNT.H"

int abs(int);
#pragma intrinsic(abs)

int is_upwind_of_player(long sprite, long player)
{
    struct sprite_record *s;
    struct player_record *ps;
    long angle;
    long difference;
    sprite = (short)sprite;
    player = (short)player;
    check_sprite(sprite, upwind_sprite_label);
    s = &sprites[sprite];
    check_sprite_pointer(s, upwind_pointer_label);
    check_player(player, upwind_player_label);
    ps = &players[player];
    check_player_pointer(ps, upwind_player_pointer_label);
    angle = get_angle(s->x - ps->posx, s->y - ps->posy) & 2047;
    difference = wind_angle - angle;
    difference = abs(difference);
    return difference < 256;
}
