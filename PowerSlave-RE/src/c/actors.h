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
#define MAX_FISH_LIMBS 128

typedef struct {
    short nSprite, frame, sequence, reserved;
} FishLimb;

typedef char FishLimbLayout[sizeof(FishLimb) == 8 ? 1 : -1];
extern FishLimb FishChunk[MAX_FISH_LIMBS];

extern ActorRec MummyList[MAX_MUMMIES];
extern ActorRec FishList[MAX_FISH];
extern short MummyCount, FishCount;
extern short nCreaturesLeft;

void InitMummy(void);
int BuildMummy(short spr, long x, long y, long z, short sect, short angle);
void CheckMummyRevive(short enemy);
void InitFishes(void);
int BuildFishLimb(short fish, int part);
void FuncFishLimb(int message, int damage, short nRun);
void BuildBlood(int x, int y, int z, short nSect);
#ifdef RELEASE_SEPT
int BuildFish(short spr, long x, long y, long z, int sectorIndex, short angle);
#else
int BuildFish(short spr, long x, long y, long z, short sect, short angle);
#endif
void DestroyFish(short fish);
int FishBitesEnemy(short fishSprite, short targetSprite);

#endif
