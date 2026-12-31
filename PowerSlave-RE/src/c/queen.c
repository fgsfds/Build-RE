#include "flying.h"

void InitQueens(void) {
    int i;
    QueenCount = 1;
    for (i = 0; i < 10; i++) {
        nEggFree[i] = (short)i;
        QueenEgg[i].nRun = -1;
    }
    nEggsFree = (short)i;
}

int GrabEgg(void) {
    if (nEggsFree == 0) {
        return -1;
    }
    nEggsFree--;
    return nEggFree[nEggsFree];
}

void DestroyAllEggs(void) {
    int i;
    for (i = 0; i < 10; i++) {
        if (QueenEgg[i].nRun > -1) {
            DestroyEgg((short)i);
        }
    }
}

void SetHeadVel(short spr) {
    short angle = sprite[spr].ang;

    if (headVelShift >= 0) {
        sprite[spr].xvel = sintable[(angle + 512) & 2047] >> FLIGHT_SHIFT(headVelShift);
        sprite[spr].yvel = sintable[angle & 2047] >> FLIGHT_SHIFT(headVelShift);
    } else {
        sprite[spr].xvel = (unsigned)sintable[(angle + 512) & 2047] << FLIGHT_SHIFT(-headVelShift);
        sprite[spr].yvel = (unsigned)sintable[angle & 2047] << FLIGHT_SHIFT(-headVelShift);
    }
}

void SetQueenSpeed(short spr, short speed) {
    sprite[spr].xvel = sintable[(sprite[spr].ang + 512) & 2047] >> FLIGHT_SHIFT(2 - speed);
    sprite[spr].yvel = sintable[sprite[spr].ang & 2047] >> FLIGHT_SHIFT(2 - speed);
}
