#include "creature.h"

void InitSpider(void) {
    SpiderCount = 0;
    SpiderSprite = 1;
}

int BuildSpider(short spr, long x, long y, long z, short sect, short angle) {
    short enemy = SpiderCount++;
    int run;
#ifdef RELEASE_SEPT
    short head;
#else
    unsigned char pal;
#endif

    /* The original counter advances even when the pool is full. */
    if ((int)enemy < MAX_SPIDERS) {
        if (spr != -1) {
            x = sprite[spr].x;
            y = sprite[spr].y;
            z = sprite[spr].z;
            angle = sprite[spr].ang;
            changespritestat(spr, 99);
        } else {
            spr = insertsprite(sect, 99);
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "spider.c", 99);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].clipdist = 15;
        sprite[spr].xrepeat = 40;
        sprite[spr].yrepeat = 40;
#ifdef RELEASE_SEPT
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
#else
        pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].pal = pal;
#endif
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

        SpiderList[enemy].action = 0;
        SpiderList[enemy].health = 160;
        SpiderList[enemy].frame = 0;
        SpiderList[enemy].nSprite = spr;
        SpiderList[enemy].target = -1;

        run = enemy | 0xc0000;
#ifdef RELEASE_SEPT
        head = sprite[spr].lotag - 1;
        sprite[spr].owner = AddRunRec(head, run);
#else
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
#endif
        SpiderList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
