#include "spawns.h"

extern short sintable[2048];

void InitRoachs(void) {
    RoachCount = MAX_ROACH;
    RoachSprite = 1;
}

int BuildRoach(short type, short spr, long x, long y, long z, int sectorIndex, short angle) {
    short sect = sectorIndex;
#ifndef RELEASE_SEPT
    short head;
#endif
    short enemy = --RoachCount;
    int run;

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 105);
        } else {
            changespritestat(spr, 105);
            x = sprite[spr].x;
            y = sprite[spr].y;
            sect = sprite[spr].sectnum;
            z = sector[sect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "roach.c", 124);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].clipdist = 60;
        sprite[spr].xrepeat = 40;
        sprite[spr].yrepeat = 40;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].picnum = 1;
        sprite[spr].ang = angle;
        sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].zvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        if (type)
            RoachList[enemy].action = 0;
        else
            RoachList[enemy].action = 1;
        RoachList[enemy].health = 600;
        RoachList[enemy].nSprite = spr;
        RoachList[enemy].frame = 0;
        RoachList[enemy].target = -1;
        RoachList[enemy].timer = 0;

        run = enemy | 0x1c0000;
#ifdef RELEASE_SEPT
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
#else
        head = sprite[spr].lotag - 1;
        sprite[spr].owner = AddRunRec(head, run);
#endif
        RoachList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}

void GoRoach(short spr) {
    int velocity = sintable[(sprite[spr].ang + 512) & 2047];
    /* Round each shifted term before subtracting. */
    sprite[spr].xvel = (velocity >> 1) - (velocity >> 3);
    velocity = sintable[sprite[spr].ang & 2047];
    sprite[spr].yvel = (velocity >> 1) - (velocity >> 3);
}
