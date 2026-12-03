#include "build95.h"

extern short ObjectCount;
extern short nTraps;
extern short nDrips;
extern short nBobs;
extern short nTrails;
extern short nTrailPoints;
extern short nMoveSects;
extern short sTrail[];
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

extern void *memset(void *dst, int c, unsigned int n);
extern void D3PlayFX(int nSound, int nSprite);

void InitObjects(void) {
    ObjectCount = 0;
    nTraps = 0;
    nDrips = 0;
    nBobs = 0;
    nTrails = 0;
    nTrailPoints = 0;
    nMoveSects = 0;

    memset(sTrail, -1, 160);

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
    for (i = 0; i < 1024; i++) {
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
