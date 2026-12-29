#ifndef PS_ACTORS_H
#define PS_ACTORS_H

/* Each actor uses an action number and frame. The phase word is set by the
 * mummy constructor. Reusing a fish slot leaves that word alone. */
typedef struct {
    short health, frame, action, nSprite;
    short target, phase, timer, nRunRec;
} ActorRec;

typedef char ActorLayout[sizeof(ActorRec) == 16 ? 1 : -1];

#define MAX_MUMMIES 150
#define MAX_FISH 128

extern ActorRec MummyList[MAX_MUMMIES];
extern ActorRec FishList[MAX_FISH];
extern short MummyCount, FishCount;
extern short nCreaturesLeft;

void InitMummy(void);
int BuildMummy(short spr, long x, long y, long z, short sect, short angle);
void InitFishes(void);
void BuildBlood(int x, int y, int z, short nSect);
#ifdef RELEASE_SEPT
int BuildFish(short spr, long x, long y, long z, int sectorIndex, short angle);
#else
int BuildFish(short spr, long x, long y, long z, short sect, short angle);
#endif
void DestroyFish(short fish);
int FishBitesEnemy(short fishSprite, short targetSprite);

#endif
