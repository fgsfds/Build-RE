#include "spawns.h"

void InitAnubis(void) {
    AnubisCount = MAX_ANUBIS;
    AnubisSprite = 1;
    nAnubisDrum = 1;
}

int BuildAnubis(short spr, long x, long y, long z, short sect, short angle, short drum) {
#ifdef RELEASE_SEPT
    int run;
    short head;
    short enemy = --AnubisCount;
#else
    short head;
    int run;
    short enemy = --AnubisCount;
#endif

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 101);
        } else {
            changespritestat(spr, 101);
            x = sprite[spr].x;
            y = sprite[spr].y;
            sect = sprite[spr].sectnum;
            z = sector[sect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "anubis.c", 127);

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

        if (!drum) {
            AnubisList[enemy].action = 0;
        } else {
            AnubisList[enemy].action = nAnubisDrum + 6;
            if ((int)++nAnubisDrum >= 5)
                nAnubisDrum = 0;
        }
        AnubisList[enemy].health = 540;
        AnubisList[enemy].frame = 0;
        AnubisList[enemy].nSprite = spr;
        AnubisList[enemy].target = -1;
        AnubisList[enemy].timer = 0;

        run = enemy | 0x90000;
        head = sprite[spr].lotag - 1;
        sprite[spr].owner = AddRunRec(head, run);
        AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
