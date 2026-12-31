#ifndef FLYING_H
#define FLYING_H

#include "build95.h"

typedef struct {
    unsigned char prefix[8];
    short nRun;
    unsigned char suffix[6];
} QueenEggRec;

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
void InitQueens(void);
int GrabEgg(void);
void DestroyEgg(short nEgg);
void DestroyAllEggs(void);
void SetHeadVel(short spr);
void SetQueenSpeed(short spr, short speed);

#endif
