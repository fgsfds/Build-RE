#ifndef PS_CREATURE_H
#define PS_CREATURE_H

#include "build95.h"
#include "actors.h"
#include "sequence.h"

#define MAX_RATS 50

typedef struct {
    short frame, action, nSprite, nRunRec;
    short target, timer, count, reserved;
} RatRec;

typedef char RatRecordSize[sizeof(RatRec) == 16 ? 1 : -1];
extern RatRec RatList[MAX_RATS];

#define MAX_SPIDERS 100
#define MAX_LAVA 20

typedef struct {
    short nSprite, nRunRec, action, target;
    short health, frame, channel, reserved;
} LavaRec;
typedef char LavaRecordSize[sizeof(LavaRec) == 16 ? 1 : -1];

extern ActorRec SpiderList[MAX_SPIDERS];
extern LavaRec LavaList[MAX_LAVA];
extern short SpiderCount, SpiderSprite;
extern short LavaCount, LavaSprite;
extern short ActionSeq[9][2];
extern short nRatCount, nMinChunk, nMaxChunk, nPlayerPic;
extern short sintable[2048];
extern short nChunkTotal, nChunkSprite[75], nBodyTotal, nBodySprite[50];

extern int RandomLong(void);
extern long cansee(long x1, long y1, long z1, short sect1,
                   long x2, long y2, long z2, short sect2);
extern int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask);

void InitSpider(void);
int BuildSpider(short spr, long x, long y, long z, short sect, short angle);
void InitRats(void);
void SetRatVel(short nSprite);
#ifdef RELEASE_SEPT
int BuildRat(short spr, long x, long y, long z, short sect, short angle);
#else
int BuildRat(short spr, long x, long y, long z, int sect, short angle);
#endif
short FindFood(short spr);
void InitLava(void);
int BuildLavaLimb(short parent, short index, unsigned height);
void FuncLavaLimb(int message, int damage, short run);
int BuildLava(short spr, long x, long y, long z, short sect, short angle, short channel);

#endif
