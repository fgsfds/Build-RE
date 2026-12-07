#include "build95.h"

extern void *memset(void *dst, int c, unsigned int n);
extern int BuildAnim(int a, int b, int c, int x, int y, int z, int sect, int rep, int d);
extern short GetAnimSprite(int nAnim);

extern int nBulletCount;
extern short BulletFree[500];
extern int nBulletsFree;
extern short nBulletEnemy[500];
extern short sintable[];
extern short tilesizy[];
typedef struct {
    short f0;
    short f2;
    short nSprite;
    short nRun;
    short f8;
    char pad[22];
} BulletRec;

extern BulletRec BulletList[];
extern void DoSubRunRec(int nRun);
extern void SubRunRec(int nRun);
extern void StopSpriteSound(int nSprite);
extern short nFlameHeight;

void InitBullets(void) {
    short i;
    nBulletCount = 0;
    for (i = 0; (int)i < 500; i++) {
        BulletFree[i] = i;
    }
    nBulletsFree = i;
    memset(nBulletEnemy, 0xff, 0x3e8);
}

short GrabBullet(void) {
    nBulletsFree--;
    return BulletFree[nBulletsFree];
}

void BackUpBullet(long *x, long *y, short ang) {
    *x -= sintable[(ang + 512) & 2047] >> 11;
    *y -= sintable[ang & 2047] >> 11;
}

void SetBulletEnemy(short nBullet, short nEnemy) {
    if (nBullet >= 0) {
        nBulletEnemy[nBullet] = nEnemy;
    }
}

void IgniteSprite(short nSprite) {
    short nFlame;
    short yrep;
    short nAnim;

    sprite[nSprite].hitag += 2;
    nAnim = (short)BuildAnim(-1, 38, 0, sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z, sprite[nSprite].sectnum, 40, 276);
    nFlame = GetAnimSprite(nAnim);
    sprite[nFlame].hitag = nSprite;
    changespritestat(nFlame, 404);
    yrep = (short)((tilesizy[sprite[nFlame].picnum] << 5) / nFlameHeight);
    if (yrep < 1) {
        yrep = 1;
    }
    sprite[nFlame].yrepeat = (unsigned char)yrep;
}

void DestroyBullet(short nBullet) {
    short nSprite = BulletList[nBullet].nSprite;
    DoSubRunRec(BulletList[nBullet].nRun);
    DoSubRunRec((short)(sprite[nSprite].lotag - 1));
    SubRunRec(BulletList[nBullet].f8);
    StopSpriteSound(nSprite);
    mydeletesprite(nSprite);
    BulletFree[nBulletsFree++] = nBullet;
}
