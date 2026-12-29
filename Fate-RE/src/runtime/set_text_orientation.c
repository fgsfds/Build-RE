#include "grstate.h"
extern short _ErrorStatus;

void _settextorient(short x, short y)
{
    if (x || y) {
        _TextSettings.x_direction = x;
        _TextSettings.y_direction = y;
    } else {
        _ErrorStatus = -4;
    }
}
