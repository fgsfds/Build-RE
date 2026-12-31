#ifndef FLYING_H
#define FLYING_H

#include "build95.h"

#define MAX_WASPS 100

typedef struct {
    short health, frame, action, nSprite;
    short nRunRec, target, timer, phase;
    short step, speed, state, damage;
    short reserved[4];
} WaspRec;

typedef char WaspRecordSize[sizeof(WaspRec) == 32 ? 1 : -1];
extern WaspRec WaspList[MAX_WASPS];

typedef struct {
    short health, frame, action, nSprite;
    short nRun, target, timer, kind;
} QueenEggRec;

typedef struct {
    short health, frame, action, nSprite;
    short nRun, target, timer, tails;
} QueenHeadRec;

typedef struct {
    short health, frame, action, nSprite;
    short target, phase, timer, reserved;
    short shots, reservedTail[7];
} QueenRec;

typedef char QueenRecordSize[sizeof(QueenRec) == 32 && sizeof(QueenEggRec) == 16 &&
                             sizeof(QueenHeadRec) == 16 ? 1 : -1];

/* The original table holds one body, ten eggs and a single head. */
extern QueenRec QueenList[1];
extern QueenHeadRec QueenHead;
extern short QueenChan[1], nHeadVel;
extern short tailspr[7], MoveQS[25];
extern long MoveQX[25], MoveQY[25], MoveQZ[25];
extern int nQHead;

/* Watcom 10 on the 386 emits variable-count shifts using CL.
 * Other compilers need the explicit five-bit mask for large counts. */
#if defined(__WATCOMC__) && defined(__386__)
#define FLIGHT_SHIFT(n) (n)
#else
#define FLIGHT_SHIFT(n) ((n) & 31)
#endif

extern short sintable[2048];
extern short nWaspCount, QueenCount;
extern short nEggFree[10], nEggsFree;
extern QueenEggRec QueenEgg[10];

/* Both modules call this nVelShift in the debug data, at separate addresses. */
extern short waspVelShift, headVelShift;

void InitWasps(void);
void SetWaspVel(short spr);
int BuildWasp(short spr, long x, long y, long z, short sect, short angle);
void InitQueens(void);
int GrabEgg(void);
void BlowChunks(short spr);
void DestroyEgg(short nEgg);
void DestroyAllEggs(void);
void SetHeadVel(short spr);
int DestroyTailPart(void);
void BuildTail(void);
int BuildQueenEgg(short queen, short kind);
int BuildQueenHead(short queen);
int BuildQueen(short spr, long x, long y, long z, short sect, short angle, short channel);
void SetQueenSpeed(short spr, short speed);

#endif
