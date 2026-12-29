#include "build95.h"
#include "anims.h"
#include "buildaux.h"
#include "sequence.h"
#include "actors.h"

#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
/* The retail constructor carries Y in EDI across sprite allocation.
 * This identity constraint emits no instructions. */
extern long fishY(long);
#pragma aux fishY = "" parm nomemory [edi] value [edi] modify exact nomemory [];
#endif

/* The first word of each action pair is the sequence offset. */
extern short ActionSeq[][2];
extern short FishSprite;
extern short nChunksFree;
extern int nFreeChunk[];

void InitFishes(void) {
    int i;
    FishCount = 0;
    FishSprite = 1;
    nChunksFree = 128;
    for (i = 0; i < 128; i++) {
        nFreeChunk[i] = i;
    }
}

void BuildBlood(int x, int y, int z, short nSect) {
    BuildAnim(-1, 19, 36, x, y, z, nSect, 75, 128);
}

#ifdef RELEASE_SEPT
int BuildFish(short spr, long x, long y, long z, int sectorIndex, short angle) {
    short sect = sectorIndex;
#else
int BuildFish(short spr, long x, long y, long z, short sect, short angle) {
#endif
    short enemy;
    int run;

    /* The counter advances even on a failed allocation. */
    enemy = FishCount++;
    if ((int)enemy < MAX_FISH) {
        if (spr != -1) {
            x = sprite[spr].x;
            y = sprite[spr].y;
            z = sprite[spr].z;
            angle = sprite[spr].ang;
            changespritestat(spr, 103);
        } else {
            spr = insertsprite(sect, 103);
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "fish.c", 275);

#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
        y = fishY(y);
#endif
        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].clipdist = 80;
        sprite[spr].xrepeat = 40;
        sprite[spr].yrepeat = 40;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].picnum = GetSeqPicnum(19, ActionSeq[0][0], 0);
        sprite[spr].ang = angle;
        sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].zvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        FishList[enemy].action = 0;
        FishList[enemy].health = 200;
        FishList[enemy].frame = 0;
        FishList[enemy].nSprite = spr;
        FishList[enemy].target = -1;
        FishList[enemy].timer = 60;

        run = enemy | 0x120000;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
        FishList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}

void DestroyFish(short nFish) {
    short nSprite = FishList[nFish].nSprite;
    DoSubRunRec(sprite[nSprite].owner);
    FreeRun((short)sprite[nSprite].lotag - 1);
    SubRunRec(FishList[nFish].nRunRec);
    mydeletesprite(nSprite);
}

int FishBitesEnemy(short nFishSprite, short nTargetSprite) {
    if (klabs((int)((unsigned long)sprite[nTargetSprite].x - sprite[nFishSprite].x)) > 0x500 ||
        klabs((int)((unsigned long)sprite[nTargetSprite].y - sprite[nFishSprite].y)) > 0x500 ||
        klabs((int)((unsigned long)sprite[nTargetSprite].z - sprite[nFishSprite].z)) > 0xa00) {
        return 0;
    }
    return 1;
}
