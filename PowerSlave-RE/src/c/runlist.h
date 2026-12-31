#ifndef PS_RUNLIST_H
#define PS_RUNLIST_H

#include "build95.h"
#include "channel.h"

typedef struct {
    short depth, signaling;
} RunStack;

extern short RunCount;
extern short nRadialSpr;
/* The private recursion flag directly follows the move stack count. */
extern RunStack nStackCount;
extern short ChannelList;
extern short ChannelLast;
extern short RunChain;
extern int sRunStack[200];
extern short RunFree[25600];
extern int totalmoves;

#ifdef RELEASE_SEPT
#define RUN_HANDLERS 38
#else
#define RUN_HANDLERS 39
#endif

/* The last retail handler is FuncSpark. The 16-bit nesting count
 * immediately follows the last pointer in both releases. */
#pragma pack(1)
typedef struct {
    void (*handlers[RUN_HANDLERS])(int, int, int);
    short radialDepth;
} RunDispatch;
#pragma pack()
typedef char DispatchSize[sizeof(RunDispatch) == 4 * RUN_HANDLERS + 2 ? 1 : -1];

extern RunDispatch funclist;
extern int nRadialDamage;
extern int nDamageRadius;
extern int nRadialOwner;

extern void InitRun(void);
extern void InitChan(void);
extern int AllocChannel(int value);
extern void ReadyChannel(short nChannel);
extern void ProcessChannels(void);
extern void SignalRun(int number, int msg);
extern void ExecObjects(void);
extern void CleanRunRecs(void);
extern int CheckRadialDamage(short nSprite);
extern void RadialDamageEnemy(short nSprite, short nDamage, short nRadius);

#endif
