#include "build95.h"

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

extern void BuildAnim(int a1, int a2, int a3, int x, int y, int z, int nSect, int a8, int a9);
extern void DoSubRunRec(int nRun);
extern void FreeRun(int nRun);
extern void SubRunRec(int nRun);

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
    FreeRun((short)(sprite[nSprite].extra - 1));
    SubRunRec(FishList[nFish].f14);
    mydeletesprite(nSprite);
}

int FishBitesEnemy(short nFishSprite, short nTargetSprite) {
    int d;
    d = sprite[nTargetSprite].x - sprite[nFishSprite].x;
    if (d < 0) d = -d;
    if (d > 0x500) return 0;
    d = sprite[nTargetSprite].y - sprite[nFishSprite].y;
    if (d < 0) d = -d;
    if (d > 0x500) return 0;
    d = sprite[nTargetSprite].z - sprite[nFishSprite].z;
    if (d < 0) d = -d;
    if (d > 0xa00) return 0;
    return 1;
}
