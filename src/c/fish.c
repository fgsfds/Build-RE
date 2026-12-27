#include "build95.h"
#include "anims.h"
#include "buildaux.h"

typedef struct {
    short f0;
    short f2;
    short f4;
    short nSprite;
    short f8;
    short fa;
    short fc;
    short f14;
} FishRec;

extern short FishCount;
extern short FishSprite;
extern short nChunksFree;
extern int nFreeChunk[];
extern FishRec FishList[];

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

void DestroyFish(short nFish) {
    short nSprite = FishList[nFish].nSprite;
    DoSubRunRec(sprite[nSprite].owner);
    FreeRun((short)sprite[nSprite].lotag - 1);
    SubRunRec(FishList[nFish].f14);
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
