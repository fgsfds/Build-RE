#include "build95.h"

typedef struct {
    short f0;
    short f2;
    short nSprite;
    short f6;
    short f8;
    short fa;
    int fc;
    int f10;
    int f14;
    int f18;
    int f1c;
} GrenadeRec;

extern void DoSubRunRec(int nRun);
extern void SubRunRec(int nRun);
extern void D3PlayFX(int nSound, int nSprite);

extern int nGrenadeCount;
extern short GrenadeFree[50];
extern int nGrenadesFree;
extern GrenadeRec GrenadeList[];
extern short sintable[];
extern unsigned short StaticSound[];

void InitGrenades(void) {
    short i;
    nGrenadeCount = 0;
    for (i = 0; (int)i < 50; i++) {
        GrenadeFree[i] = i;
    }
    nGrenadesFree = i;
}

short GrabGrenade(void) {
    nGrenadesFree--;
    return GrenadeFree[nGrenadesFree];
}

void DestroyGrenade(short nGrenade) {
    DoSubRunRec(GrenadeList[nGrenade].f6);
    SubRunRec(GrenadeList[nGrenade].f8);
    DoSubRunRec(sprite[GrenadeList[nGrenade].nSprite].extra - 1);
    mydeletesprite(GrenadeList[nGrenade].nSprite);
    GrenadeFree[nGrenadesFree++] = nGrenade;
}

void BounceGrenade(short nGrenade, short nAngle) {
    GrenadeList[nGrenade].f10 >>= 1;
    GrenadeList[nGrenade].f14 = (sintable[(nAngle + 512) & 0x7ff] >> 5) * GrenadeList[nGrenade].f10;
    GrenadeList[nGrenade].f18 = (sintable[nAngle & 0x7ff] >> 5) * GrenadeList[nGrenade].f10;
    D3PlayFX(StaticSound[3], GrenadeList[nGrenade].nSprite);
}
