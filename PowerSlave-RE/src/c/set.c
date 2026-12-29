#include "spawns.h"

void InitSets(void) {
    SetCount = MAX_SET;
}

int BuildSet(short spr, long x, long y, long z, short sect, short angle, short channel) {
#ifdef RELEASE_SEPT
    short owner;
    short enemy = --SetCount;
    int run;
#else
    int run;
    short owner;
    short enemy = --SetCount;
#endif

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 120);
        } else {
            changespritestat(spr, 120);
            x = sprite[spr].x;
            y = sprite[spr].y;
            sect = sprite[spr].sectnum;
            z = sector[sect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "set.c", 145);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].clipdist = 110;
        sprite[spr].xrepeat = 87;
        sprite[spr].picnum = 1;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].yrepeat = 96;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].ang = angle;
        sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].zvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        SetList[enemy].action = 1;
        SetList[enemy].health = 8000;
        SetList[enemy].frame = 0;
        SetList[enemy].nSprite = spr;
        SetList[enemy].target = -1;
        SetList[enemy].timer = 90;
        SetList[enemy].state = 0;
        SetList[enemy].flags = 0;
        SetChan[enemy] = channel;

        run = enemy | 0x190000;
        owner = AddRunRec(sprite[spr].lotag - 1, run);
        sprite[spr].owner = owner;
        AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
