#include "creature.h"

void InitLava(void) {
    LavaCount = 0;
    LavaSprite = 1;
}

/* Callers pass a nonzero height. The low two bits cycle the pieces
 * through the sequence offsets 0, 1, 2, 0. */
int BuildLavaLimb(short parent, short index, unsigned height) {
    short spr;

    spr = insertsprite(sprite[parent].sectnum, 118);
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "lavadude.c", 103);

    sprite[spr].x = sprite[parent].x;
    sprite[spr].y = sprite[parent].y;
    sprite[spr].z = sprite[parent].z - (unsigned)RandomLong() % height;
    sprite[spr].cstat = 0;
    sprite[spr].shade = -127;
    sprite[spr].pal = 1;
    sprite[spr].xvel = (RandomSize(5) - 16) * 256;
    sprite[spr].yvel = (RandomSize(5) - 16) * 256;
    sprite[spr].zvel = 2560 - RandomSize(5) * 256;
    sprite[spr].xrepeat = 90;
    sprite[spr].yrepeat = 90;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
#ifdef RELEASE_SEPT
    index &= 3;
    sprite[spr].picnum = index % 3;
#else
    sprite[spr].picnum = (short)(index & 3) % 3;
#endif
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].clipdist = 0;
    GrabTimeSlot(3);
    sprite[spr].extra = -1;

    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, spr | 0x160000);
    sprite[spr].hitag = AddRunRec(NewRun, spr | 0x160000);
    return spr;
}

void FuncLavaLimb(int message, int damage, short run) {
    short spr = RunData[run].nVal;
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "lavadude.c", 157);

    switch (message & 0x7f0000) {
    case 0x20000:
        sprite[spr].shade += 3;
        if (movesprite(spr, sprite[spr].xvel * 4096, sprite[spr].yvel * 4096,
                       sprite[spr].zvel, 2560, -2560, 1) || (int)sprite[spr].shade > 100) {
            sprite[spr].xvel = sprite[spr].yvel = sprite[spr].zvel = 0;
            DoSubRunRec(sprite[spr].owner);
            FreeRun((short)sprite[spr].lotag - 1);
            SubRunRec(sprite[spr].hitag);
            mydeletesprite(spr);
        }
        break;
    case 0x90000:
        PlotSequence((short)message, SeqOffsets[42] + 30 + sprite[spr].picnum, 0, 1);
        break;
    }
}

int BuildLava(short spr, long x, long y, long z, short sect, short angle, short channel) {
    short enemy = LavaCount++;
    int run;

    if ((int)enemy < MAX_LAVA) {
        if (spr != -1) {
            x = sprite[spr].x;
            y = sprite[spr].y;
            sect = sprite[spr].sectnum;
            angle = sprite[spr].ang;
            changespritestat(spr, 118);
        } else {
            spr = insertsprite(sect, 118);
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "lavadude.c", 199);

        sprite[spr].x = x;
        sprite[spr].y = y;
#ifdef RELEASE_SEPT
        z = sector[sect].floorz;
        sprite[spr].z = z;
#else
        sprite[spr].z = sector[sect].floorz;
#endif
        sprite[spr].cstat = (short)0x8000;
        sprite[spr].shade = -12;
        sprite[spr].pal = 0;
        sprite[spr].clipdist = 127;
        sprite[spr].xrepeat = 200;
        sprite[spr].yrepeat = 200;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].picnum = GetSeqPicnum(42, ActionSeq[3][0], 0);
        sprite[spr].ang = angle;
        sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].zvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        LavaList[enemy].action = 0;
        LavaList[enemy].health = 4000;
        LavaList[enemy].frame = 0;
        LavaList[enemy].target = -1;
        LavaList[enemy].nSprite = spr;
        LavaList[enemy].channel = channel;

        run = enemy | 0x150000;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
        LavaList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}
