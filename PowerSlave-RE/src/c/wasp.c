#include "flying.h"

void InitWasps(void) {
    nWaspCount = 0;
}

void SetWaspVel(short spr) {
    short angle = sprite[spr].ang;

    if (waspVelShift >= 0) {
        sprite[spr].xvel = sintable[(angle + 512) & 2047] >> FLIGHT_SHIFT(waspVelShift);
        sprite[spr].yvel = sintable[angle & 2047] >> FLIGHT_SHIFT(waspVelShift);
    } else {
        sprite[spr].xvel = (unsigned)sintable[(angle + 512) & 2047] << FLIGHT_SHIFT(-waspVelShift);
        sprite[spr].yvel = (unsigned)sintable[angle & 2047] << FLIGHT_SHIFT(-waspVelShift);
    }
}
