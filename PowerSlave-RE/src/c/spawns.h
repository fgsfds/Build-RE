#ifndef PS_SPAWNS_H
#define PS_SPAWNS_H

#include "build95.h"
#include "actors.h"

/* These pools allocate from the high end. A failed attempt leaves the
 * decremented counter negative. Map sprites start at the sector floor.
 * Local declaration order keeps Watcom's retail and September register
 * assignments distinct without changing the spawn logic. */
#define MAX_ANUBIS 80
#define MAX_LION 40
#define MAX_REX 50
#define MAX_SET 10
#define MAX_SCORP 5
#define MAX_ROACH 100

/* The first five words match ActorRec. The remaining fields depend on
 * the actor class. Roaches and scorpions keep the run index at byte 10. */
typedef struct {
    short health, frame, action, nSprite;
    short target, nRunRec, timer, reserved;
} RoachRec;

typedef struct {
    short health, frame, action, nSprite;
    short target, nRunRec, timer;
    signed char counter, moveTimer;
} ScorpRec;

typedef struct {
    short health, frame, action, nSprite;
    short target, timer;
    unsigned char state, flags;
    short reserved;
} SetRec;

typedef char SpawnRecordSizes[
    sizeof(RoachRec) == 16 && sizeof(ScorpRec) == 16 && sizeof(SetRec) == 16 ? 1 : -1
];

extern short AnubisCount, AnubisSprite, nAnubisDrum;
extern short LionCount, RexCount, SetCount, ScorpCount;
extern short RoachCount, RoachSprite;
extern ActorRec AnubisList[MAX_ANUBIS], LionList[MAX_LION], RexList[MAX_REX];
extern SetRec SetList[MAX_SET];
extern ScorpRec ScorpList[MAX_SCORP];
extern RoachRec RoachList[MAX_ROACH];
extern short MoveHook[MAX_LION];
extern short RexChan[MAX_REX], SetChan[MAX_SET], ScorpChan[MAX_SCORP];

void InitAnubis(void);
int BuildAnubis(short spr, long x, long y, long z, short sect, short angle, short drum);
void InitLion(void);
int BuildLion(short spr, long x, long y, long z, short sect, short angle);
void InitRexs(void);
int BuildRex(short spr, long x, long y, long z, short sect, short angle, short channel);
void InitSets(void);
int BuildSet(short spr, long x, long y, long z, short sect, short angle, short channel);
int BuildSoul(short enemy);
void FuncSoul(int message, int damage, short run);
void InitScorp(void);
int BuildScorp(short spr, long x, long y, long z, short sect, short angle, short channel);
void InitRoachs(void);
int BuildRoach(short type, short spr, long x, long y, long z, int sectorIndex, short angle);
void GoRoach(short spr);

#endif
