#include "build95.h"

extern short ObjectCount;
extern short nTraps;
extern short nDrips;
extern short nBobs;
extern short nTrails;
extern short nTrailPoints;
extern short nMoveSects;
extern short sTrail[];
extern short sMoveSect[];
extern short nEnergyBlocks;
extern short nDronePitch;
extern short nFinaleStage;
extern int lFinaleStart;
extern short nSmokeSparks;
extern short ElevCount;
extern short nElevSound;
extern short nStoneSound;
extern unsigned short StaticSound[];
extern short WallFaceCount;
extern short PointCount;
extern short PointFree[];
extern int SlideCount;
extern short SlideFree[];
extern short headspritesect[];
extern short nextspritesect[];

extern void *memset(void *dst, int c, unsigned int n);
extern void D3PlayFX(int nSound, int nSprite);
extern void BuildTrap(int nSprite, int nType, int a3, int a4);
extern int GetSpriteHeight(int nSprite);
extern void BuildSpark(int nSprite, int a2);
extern void PlayFX2(int nSound, int nSprite);

void InitObjects(void) {
    ObjectCount = 0;
    nTraps = 0;
    nDrips = 0;
    nBobs = 0;
    nTrails = 0;
    nTrailPoints = 0;
    nMoveSects = 0;

    memset(sTrail, 0xff, 160);

    nEnergyBlocks = 0;
    nDronePitch = 0;
    nFinaleStage = 0;
    lFinaleStart = 0;
    nSmokeSparks = 0;
}

void InitElev(void) {
    ElevCount = 1024;
}

void StartElevSound(short nSprite, short flags) {
    int nSound;
    if (flags & 2) {
        nSound = nElevSound;
    } else {
        nSound = nStoneSound;
    }
    D3PlayFX(StaticSound[nSound], nSprite);
}

void InitWallFace(void) {
    WallFaceCount = 4096;
}

void InitPoint(void) {
    short i;
    PointCount = 0;
    for (i = 0; (int)i < 1024; i++) {
        PointFree[i] = i;
    }
}

int GrabPoint(void) {
    short nPoint = PointFree[PointCount];
    PointCount++;
    return nPoint;
}

void DropPoint(short nPoint) {
    PointFree[PointCount--] = nPoint;
}

int LongSeek(int *val, int target, int minStep, int maxStep) {
    int diff = target - *val;
    if (diff < 0) {
        if (-minStep > diff) {
            diff = -minStep;
        }
        *val += diff;
    }
    if (diff > 0) {
        if (maxStep < diff) {
            diff = maxStep;
        }
        *val += diff;
    }
    return diff;
}

void MoveSectorSprites(short nSector, int dz) {
    short i = headspritesect[nSector];
    while (i != -1) {
        if (sprite[i].statnum != 200) {
            sprite[i].z += dz;
        }
        i = nextspritesect[i];
    }
}

void InitSlide(void) {
    int i;
    SlideCount = 128;
    for (i = 0; i < 128; i++) {
        SlideFree[i] = (short)i;
    }
}

short GrabSlide(void) {
    SlideCount--;
    return SlideFree[SlideCount];
}

void BuildArrow(short nSprite, short a2) {
    BuildTrap(nSprite, 0, -1, a2);
}

void BuildFireBall(short nSprite, short a2, short a3) {
    BuildTrap(nSprite, 1, a2, a3);
}

void ExplodeScreen(short nSprite) {
    int i;
    sprite[nSprite].z -= GetSpriteHeight(nSprite) / 2;
    for (i = 0; i < 30; i++) {
        BuildSpark(nSprite, 0);
    }
    sprite[nSprite].cstat = (short)0x8000;
    PlayFX2(StaticSound[78], nSprite);
}

int SectIsMoving(short nSect) {
    int i;
    for (i = 0; i < nMoveSects; i++) {
        if (sMoveSect[i * 8] == nSect) {
            return 1;
        }
    }
    return 0;
}
