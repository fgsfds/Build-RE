#include "build95.h"
#include "player.h"
#include "anims.h"

typedef struct {
    short target;
    short nSprites[8];
    short f12;
    short f14;
    char pad[10];
} SnakeRec;
typedef char SnakeSize[sizeof(SnakeRec) == 32 ? 1 : -1];

extern void *memset(void *dst, int c, unsigned int n);
extern void RefreshStatus(void);
extern void RadialDamageEnemy(int nSprite, int damage, int radius);
extern void AddFlash(short nSect, int x, int y, int z, int a5);
extern void StopSpriteSound(int nSprite);

extern int nSnakeCount;
extern short SnakeFree[50];
extern int nSnakesFree;
extern short nPlayerSnake[8];
extern SnakeRec SnakeList[50];
extern short nSnakeCam;
extern short nSnakePlayer[50];
extern short headspritesect[], nextspritesect[];
extern short GetAngleToSprite(short from, short to);
extern short bFullScreen;
extern short nPlayerDouble[];
extern short BulletInfo[];

void InitSnakes(void) {
    short i;
    nSnakeCount = 0;
    for (i = 0; (int)i < 50; i++) {
        SnakeFree[i] = i;
    }
    nSnakesFree = i;
    memset(nPlayerSnake, 0, sizeof(nPlayerSnake));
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
        DoSubRunRec((short)sprite[nSprite].lotag - 1);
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

#ifdef __WATCOMC__
/* AX carries the owner sprite until the head index is fetched. */
extern short snakeOwner(short);
#pragma aux snakeOwner = "" parm nomemory [ax] value [ax] modify exact nomemory [];
#else
#define snakeOwner(x) (x)
#endif

/* Angles wrap in one direction. The first sprite wins a tie. */
short FindSnakeEnemy(short snake) {
    short owner = snakeOwner(PlayerList[nSnakePlayer[snake]].nSprite);
    short head = SnakeList[snake].nSprites[0];
    short heading = sprite[head].ang;
    short best = 2048, candidate = -1;
    short i, next;

    for (i = headspritesect[sprite[head].sectnum]; i >= 0; i = next) {
        int status;
        /* Capture the link before testing the sprite. The separate loop
         * update keeps this word in DI across GetAngleToSprite. */
        short following = nextspritesect[i];
        short delta;

        status = sprite[i].statnum;
        next = following;
        if (status < 90 || status >= 150 || !(int)(short)(sprite[i].cstat & 0x101) ||
            i == owner || ((int)sprite[i].cstat & 0x8000)) {
            continue;
        }
        delta = (heading - GetAngleToSprite(head, i)) & 2047;
        if (delta < best) {
            candidate = i;
            best = delta;
        }
    }

    if ((int)candidate != -1) {
        SnakeList[snake].target = candidate;
    } else if ((int)--SnakeList[snake].target < -25) {
        /* With no new target the counter eventually sends the snake home. */
        candidate = owner;
        SnakeList[snake].target = candidate;
    }
    return candidate;
}
