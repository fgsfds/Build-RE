#include "spawns.h"

void InitLion(void) {
    LionCount = MAX_LION;
}

int BuildLion(short spr, long x, long y, long z, short sect, short angle) {
#ifdef RELEASE_SEPT
    int run;
    short head;
    short enemy = --LionCount;
    short mapSect;
#else
    int run;
    short head;
    short mapSect;
    short enemy = --LionCount;
#endif

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 104);
        } else {
            changespritestat(spr, 104);
            x = sprite[spr].x;
            y = sprite[spr].y;
            mapSect = sprite[spr].sectnum;
            z = sector[mapSect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "lion.c", 107);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].clipdist = 60;
        sprite[spr].xrepeat = 40;
        sprite[spr].yrepeat = 40;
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

        LionList[enemy].action = 0;
        LionList[enemy].health = 500;
        LionList[enemy].frame = 0;
        LionList[enemy].nSprite = spr;
        LionList[enemy].target = -1;
        LionList[enemy].timer = 0;
        LionList[enemy].phase = enemy;

        run = enemy | 0x130000;
        head = sprite[spr].lotag - 1;
        sprite[spr].owner = AddRunRec(head, run);
        MoveHook[enemy] = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
