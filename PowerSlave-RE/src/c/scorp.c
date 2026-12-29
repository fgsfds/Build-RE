#include "spawns.h"

void InitScorp(void) {
    ScorpCount = MAX_SCORP;
}

int BuildScorp(short spr, long x, long y, long z, short sect, short angle, short channel) {
    int run;
    short mapSect;
    short enemy = --ScorpCount;
    unsigned char pal;

    if (enemy >= 0) {
        if (spr == -1) {
            spr = insertsprite(sect, 122);
        } else {
            changespritestat(spr, 122);
            x = sprite[spr].x;
            y = sprite[spr].y;
            mapSect = sprite[spr].sectnum;
            z = sector[mapSect].floorz;
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "scorp.c", 126);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].clipdist = 70;
        sprite[spr].xrepeat = 80;
        sprite[spr].yrepeat = 80;
        sprite[spr].picnum = 1;
        pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].pal = pal;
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

        ScorpList[enemy].action = 0;
        ScorpList[enemy].health = 20000;
        ScorpList[enemy].frame = 0;
        ScorpList[enemy].nSprite = spr;
        ScorpList[enemy].target = -1;
        ScorpList[enemy].timer = 0;
        ScorpList[enemy].moveTimer = 1;
        ScorpChan[enemy] = channel;

        run = enemy | 0x220000;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
        ScorpList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
