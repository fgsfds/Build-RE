#include "spawns.h"

void InitRexs(void) {
    RexCount = MAX_REX;
}

int BuildRex(short spr, long x, long y, long z, short sect, short angle, short channel) {
#ifdef RELEASE_SEPT
    short owner;
    short enemy = --RexCount;
    int run;
#else
    int run;
    short owner;
    short enemy = --RexCount;
#endif

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 119);
        } else {
            changespritestat(spr, 119);
            x = sprite[spr].x;
            y = sprite[spr].y;
            sect = sprite[spr].sectnum;
            z = sector[sect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "rex.c", 130);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].clipdist = 80;
        sprite[spr].xrepeat = 64;
        sprite[spr].yrepeat = 64;
        sprite[spr].picnum = 1;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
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

        RexList[enemy].action = 0;
        RexList[enemy].health = 4000;
        RexList[enemy].frame = 0;
        RexList[enemy].nSprite = spr;
        RexList[enemy].target = -1;
        RexList[enemy].phase = 0;
        RexChan[enemy] = channel;

        run = enemy | 0x180000;
        owner = AddRunRec(sprite[spr].lotag - 1, run);
        sprite[spr].owner = owner;
        AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
