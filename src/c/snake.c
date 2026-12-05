#include "build95.h"

typedef struct {
    short f0;
    short nSprites[8];
    short f12;
    short f14;
    char pad[10];
} SnakeRec;

typedef struct {
    short f0;
    short f2;
    short f4;
    short nSprite;
    char pad[56];
} PlayerSnake;

extern void *memset(void *dst, int c, unsigned int n);
extern void SubRunRec(int nRun);
extern void DoSubRunRec(int nRun);
extern void RefreshStatus(void);
extern void RadialDamageEnemy(int nSprite, int damage, int radius);
extern void BuildAnim(int a1, int a2, int a3, int x, int y, int z, int nSect, int a8, int a9);
extern void AddFlash(short nSect, int x, int y, int z, int a5);
extern void StopSpriteSound(int nSprite);

extern int nSnakeCount;
extern short SnakeFree[50];
extern int nSnakesFree;
extern short nPlayerSnake[];
extern SnakeRec SnakeList[];
extern short nSnakeCam;
extern short bFullScreen;
extern short nPlayerDouble[];
extern short BulletInfo[];
extern PlayerSnake PlayerList[];

void InitSnakes(void) {
    short i;
    nSnakeCount = 0;
    for (i = 0; (int)i < 50; i++) {
        SnakeFree[i] = i;
    }
    nSnakesFree = i;
    memset(nPlayerSnake, 0, 0x10);
}

short GrabSnake(void) {
    nSnakesFree--;
    return SnakeFree[nSnakesFree];
}

void DestroySnake(short nSnake) {
    int i;
    SubRunRec(SnakeList[nSnake].f14);
    for (i = 0; i < 8; i++) {
        short nSprite = SnakeList[nSnake].nSprites[i];
        DoSubRunRec((short)(sprite[nSprite].extra - 1));
        DoSubRunRec(sprite[nSprite].owner);
        mydeletesprite(nSprite);
    }
    SnakeFree[nSnakesFree++] = nSnake;
    if (nSnake == nSnakeCam) {
        nSnakeCam = -1;
        if (!bFullScreen) {
            RefreshStatus();
        }
    }
}

void ExplodeSnakeSprite(short nSprite, short nPlayer) {
    short nDamage = BulletInfo[80];
    short nOldOwner;
    if (nPlayerDouble[nPlayer] > 0) {
        nDamage *= 2;
    }
    nOldOwner = sprite[nSprite].owner;
    sprite[nSprite].owner = PlayerList[nPlayer].nSprite;
    RadialDamageEnemy(nSprite, nDamage, BulletInfo[88]);
    sprite[nSprite].owner = nOldOwner;
    BuildAnim(-1, 23, 0, sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z, sprite[nSprite].sectnum, 40, 4);
    AddFlash(sprite[nSprite].sectnum, sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z, 128);
    StopSpriteSound(nSprite);
}
