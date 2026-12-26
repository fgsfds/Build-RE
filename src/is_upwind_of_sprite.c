#include "HUNT.H"
#include "HUNTABS.H"

int is_upwind_of_sprite(short first, short second)
{
    short angle;
    long difference;
    check_sprite(first, upwind_first_label);
    check_sprite(second, upwind_second_label);
    angle =
        get_angle(sprites[first].x - sprites[second].x, sprites[first].y - sprites[second].y) &
        2047;
    difference = get_hunt_wind_angle() - angle;
    difference = klabs(difference);
    return difference < 512;
}
