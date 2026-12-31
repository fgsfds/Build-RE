// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
#ifndef BUILD95_H
#define BUILD95_H

#pragma pack(1)

typedef struct {
    unsigned short wallptr, wallnum;
    short ceilingpicnum, floorpicnum;
    short ceilingheinum, floorheinum;
    long ceilingz, floorz;
    signed char ceilingshade, floorshade;
    unsigned char ceilingxpanning, floorxpanning;
    unsigned char ceilingypanning, floorypanning;
    unsigned char ceilingstat, floorstat;
    unsigned char ceilingpal, floorpal;
    unsigned char visibility;
    short lotag, hitag, extra;
} sectortype; /* 37 bytes */

typedef struct {
    long x, y;
    short point2, nextsector, nextwall;
    short picnum, overpicnum;
    signed char shade;
    unsigned char pal;
    short cstat;
    unsigned char xrepeat, yrepeat, xpanning, ypanning;
    short lotag, hitag, extra;
} walltype; /* 32 bytes, picnum at 14 and cstat at 20 */

typedef struct {
    long x, y, z;
    short cstat;
    signed char shade;
    unsigned char pal, clipdist;
    unsigned char xrepeat, yrepeat;
    signed char xoffset, yoffset;
    short picnum, ang, xvel, yvel, zvel, owner;
    short sectnum, statnum;
    unsigned short lotag;
    short hitag, extra;
} spritetype; /* 43 bytes */

/* Watcom treats the low word as the actor index and the high word as
 * its dispatch class. Removal marks both words with one signed store. */
typedef struct {
    union {
        int value;
        struct {
            short nVal, function;
        };
    };
    short next, prev;
} RunRec;
/* Both 1995 Capstone BUILD.H copies agree on the packed layout.
 * Total sizes alone cannot detect swapped links or list indices. */
#define BUILD_OFFSET(type, field) ((unsigned)&((type *)0)->field)
typedef char BuildRecordSizes[
    sizeof(sectortype) == 37 && sizeof(walltype) == 32 &&
    sizeof(spritetype) == 43 && sizeof(RunRec) == 8 &&
    BUILD_OFFSET(sectortype, ceilingz) == 12 &&
    BUILD_OFFSET(sectortype, visibility) == 30 &&
    BUILD_OFFSET(walltype, nextsector) == 10 &&
    BUILD_OFFSET(walltype, nextwall) == 12 &&
    BUILD_OFFSET(walltype, picnum) == 14 &&
    BUILD_OFFSET(walltype, cstat) == 20 &&
    BUILD_OFFSET(spritetype, picnum) == 21 &&
    BUILD_OFFSET(spritetype, sectnum) == 33 &&
    BUILD_OFFSET(spritetype, statnum) == 35 ? 1 : -1
];
#undef BUILD_OFFSET

#pragma pack()

extern void __assert(int expr, const char *exprstr, const char *file, int line);
#define assert(e) ((e) ? (void)0 : __assert(0, #e, __FILE__, __LINE__))

extern sectortype sector[];
extern walltype wall[];
extern spritetype sprite[];
extern spritetype tsprite[];
extern RunRec RunData[25600];
extern short SeqOffsets[];
extern short SeqSize[];
extern short NewRun;

extern int RandomSize(short n);
extern unsigned RandomWord(void);
extern int insertsprite(short sectnum, short statnum);
extern int changespritestat(short spritenum, short newstatnum);
extern void mydeletesprite(short nSprite);
extern short HeadRun(void);
extern short AddRunRec(short nRun, int nVal);
#ifdef RELEASE_SEPT
/* The earlier calls pass the promoted result of signed lotag - 1. */
extern int FreeRun(int nRun);
extern void DoSubRunRec(int nRun);
#else
extern int FreeRun(short nRun);
extern void DoSubRunRec(short nRun);
#endif
extern void SubRunRec(short nRun);
extern void MoveSequence(short nSprite, short nSeq, short nFrame);
extern short PlotSequence(short nSprite, short nSeq, short nFrame, short nFlags);
extern short GrabTimeSlot(short nSlot);
extern void DebugOut(const char *fmt, ...);
extern void bail2dos(const char *fmt, ...);

#endif
