#include "flying.h"
#include "actors.h"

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

/* Both builds carry the incoming X in EDI until insertion. Watcom
 * emits no instructions for this register declaration. */
#ifdef __WATCOMC__
extern long waspX(long);
#pragma aux waspX = "" parm nomemory [edi] value [edi] modify exact nomemory [];
#else
#define waspX(v) (v)
#endif

int BuildWasp(short spr, long x, long y, long z, short sect, short angle) {
    short wasp, small;
#ifndef RELEASE_SEPT
    short head;
#endif
    int run;

    if ((int)nWaspCount >= MAX_WASPS)
        return -1;
    wasp = nWaspCount++;
    /* A -2 request makes a smaller wasp with half damage, a fixed
     * timer and one fewer random draw. */
    small = (int)spr == -2;
    if (spr >= 0) {
        angle = sprite[spr].ang;
        changespritestat(spr, 107);
    } else {
        spr = insertsprite(sect, 107);
        if (!(spr >= 0 && (int)spr < 4096))
#ifdef RELEASE_SEPT
            __assert(0, "spr>=0 && spr<MAXSPRITES", "wasp.c", 151);
#else
            __assert(0, "spr>=0 && spr<MAXSPRITES", "wasp.c", 152);
#endif
        sprite[spr].x = waspX(x);
        sprite[spr].y = y;
        sprite[spr].z = z;
    }

    sprite[spr].cstat = 0x101;
    sprite[spr].shade = -12;
    sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
    sprite[spr].clipdist = 70;
    if (small)
        sprite[spr].xrepeat = sprite[spr].yrepeat = 20;
    else {
        sprite[spr].xrepeat = 50;
        sprite[spr].yrepeat = 50;
    }
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = angle;
    sprite[spr].xvel = sprite[spr].yvel = 0;
    sprite[spr].zvel = 0;
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].extra = -1;
    GrabTimeSlot(3);

    WaspList[wasp].action = 0;
    WaspList[wasp].health = 800;
    WaspList[wasp].frame = 0;
    WaspList[wasp].nSprite = spr;
    WaspList[wasp].target = -1;
    WaspList[wasp].damage = 10;
    if (small) {
        WaspList[wasp].timer = 60;
        WaspList[wasp].damage /= 2;
    } else {
        WaspList[wasp].timer = RandomSize(5);
    }
    WaspList[wasp].step = RandomSize(7) + 127;
    WaspList[wasp].phase = 0;
    WaspList[wasp].speed = WaspList[wasp].state = 0;

    run = wasp | 0x1e0000;
#ifdef RELEASE_SEPT
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
#else
    head = sprite[spr].lotag - 1;
    sprite[spr].owner = AddRunRec(head, run);
#endif
    WaspList[wasp].nRunRec = AddRunRec(NewRun, run);
    nCreaturesLeft++;
    return spr;
}
