#include "spawns.h"
#include "sequence.h"
#ifdef RELEASE_SEPT
#include <stdio.h>
#endif

extern short sintable[2048];
extern int GetSpriteHeight(int nSprite);
extern void mychangespritesect(short spr, short sect);
extern int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask);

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

int BuildSoul(short enemy) {
    short parent = SetList[enemy].nSprite;
    short spr = insertsprite(sprite[parent].sectnum, 0);

    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "set.c", 219);

    sprite[spr].cstat = (short)0x8000;
    sprite[spr].shade = -127;
    sprite[spr].pal = 0;
    sprite[spr].clipdist = 5;
    sprite[spr].xrepeat = 1;
    sprite[spr].yrepeat = 1;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = GetSeqPicnum(48, 75, 0);
    sprite[spr].ang = RandomSize(11);
    sprite[spr].xvel = 0;
    sprite[spr].yvel = 0;
    sprite[spr].zvel = -256 - RandomSize(10);
    sprite[spr].x = sprite[parent].x;
    sprite[spr].y = sprite[parent].y;
    sprite[spr].z = (long)((unsigned long)sector[sprite[spr].sectnum].ceilingz
                        - GetSpriteHeight(spr) + (8192 + RandomSize(8) * 256));
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = enemy;
    sprite[spr].extra = 0;
    GrabTimeSlot(3);
    /* The run list stores the sprite index. The return value is
     * just the class, even on a nonzero sprite. */
    sprite[spr].owner = AddRunRec(NewRun, spr | 0x230000);
    return 0x230000;
}

void FuncSoul(int message, int damage, short run) {
    short spr = RunData[run].nVal;
    short seq = SeqOffsets[48] + 75;

    switch (message & 0x7f0000) {
    case 0x20000: {
        int speed;
        short parent;

        MoveSequence(spr, seq, 0);
        if ((int)sprite[spr].xrepeat < 32) {
            sprite[spr].xrepeat++;
            sprite[spr].yrepeat++;
        }
        sprite[spr].extra += (spr & 15) + 5;
        sprite[spr].extra &= 2047;
        speed = sintable[(sprite[spr].extra + 512) & 2047] >> 7;
        if (movesprite(spr, sintable[(sprite[spr].ang + 512) & 2047] * speed,
                       sintable[sprite[spr].ang & 2047] * speed,
                       sprite[spr].zvel, 5120, 0, 0) & 0x10000) {
            /* Re-read the current parent when the soul hits the ceiling. */
            parent = SetList[sprite[spr].hitag].nSprite;
            sprite[spr].cstat = 0;
            sprite[spr].xrepeat = sprite[spr].yrepeat = 1;
            sprite[spr].x = sprite[parent].x;
            sprite[spr].y = sprite[parent].y;
            sprite[spr].z = (long)((unsigned long)sprite[parent].z - (GetSpriteHeight(parent) >> 1));
            mychangespritesect(spr, sprite[parent].sectnum);
        }
        break;
    }
    case 0x80000:
    case 0x90000:
    case 0xa0000:
        break;
    default:
#ifdef RELEASE_SEPT
        printf("unknown msg %d for Soul\n", message & 0x7f0000);
#else
        DebugOut("unknown msg %d for Soul\n", message & 0x7f0000);
#endif
    }
}
