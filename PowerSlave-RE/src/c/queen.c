#include "flying.h"
#include "actors.h"
#include "sequence.h"
#include "anims.h"

extern int GetSpriteHeight(int spr);
extern void BuildExplosion(int spr);
extern int BuildLavaLimb(short parent, short index, unsigned height);
extern int BuildCreatureChunk(short spr, short pic);

void InitQueens(void) {
    int i;
    QueenCount = 1;
    for (i = 0; i < 10; i++) {
        nEggFree[i] = (short)i;
        QueenEgg[i].nRun = -1;
    }
    nEggsFree = (short)i;
}

int GrabEgg(void) {
    if (nEggsFree == 0) {
        return -1;
    }
    nEggsFree--;
    return nEggFree[nEggsFree];
}

void BlowChunks(short spr) {
    int i;

    for (i = 0; i < 4; i++)
        BuildCreatureChunk(spr, GetSeqPicnum(16, i + 41, 0));
}

void DestroyEgg(short egg) {
    short spr = QueenEgg[egg].nSprite;
    int i;

    if ((int)QueenEgg[egg].action != 4) {
        BuildAnim(-1, 34, 0, sprite[spr].x, sprite[spr].y, sprite[spr].z,
                  sprite[spr].sectnum, sprite[spr].xrepeat, 4);
    } else {
        for (i = 0; i < 4; i++)
            BuildCreatureChunk(spr, GetSeqPicnum(56, i % 2 + 24, 0));
    }

    DoSubRunRec(sprite[spr].owner);
    /* September passes this subtraction as a signed 32-bit value. */
    DoSubRunRec((short)sprite[spr].lotag - 1);
    SubRunRec(QueenEgg[egg].nRun);
    QueenEgg[egg].nRun = -1;
    mydeletesprite(spr);
    nEggFree[nEggsFree++] = egg;
}

void DestroyAllEggs(void) {
    int i;
    for (i = 0; i < 10; i++) {
        if (QueenEgg[i].nRun > -1) {
            DestroyEgg((short)i);
        }
    }
}

void SetHeadVel(short spr) {
    short angle = sprite[spr].ang;

    if (headVelShift >= 0) {
        sprite[spr].xvel = sintable[(angle + 512) & 2047] >> FLIGHT_SHIFT(headVelShift);
        sprite[spr].yvel = sintable[angle & 2047] >> FLIGHT_SHIFT(headVelShift);
    } else {
        sprite[spr].xvel = (unsigned)sintable[(angle + 512) & 2047] << FLIGHT_SHIFT(-headVelShift);
        sprite[spr].yvel = (unsigned)sintable[angle & 2047] << FLIGHT_SHIFT(-headVelShift);
    }
}

int DestroyTailPart(void) {
    short spr;
    int i;

    if (!QueenHead.tails)
        return 0;
    spr = tailspr[--QueenHead.tails];
    BlowChunks(spr);
    BuildExplosion(spr);
    for (i = 0; i < 5; i++)
        BuildLavaLimb(spr, i, GetSpriteHeight(spr));
    mydeletesprite(spr);
    return 1;
}

/* Local order preserves the different coordinate spills in September
 * and retail. All seven sprites start at the head's current position. */
void BuildTail(void) {
    short spr;
    int i;
#ifdef RELEASE_SEPT
    long y, z, x;
#else
    long z, y, x;
#endif
    short sect;

    spr = QueenHead.nSprite;
    x = sprite[spr].x;
    y = sprite[spr].y;
    z = sprite[spr].z;
    sect = sprite[spr].sectnum;

    for (i = 0; i < 7; i++) {
        spr = tailspr[i] = insertsprite(sect, 121);
        if (spr < 0)
            bail2dos("Can't create queen's tail!\n");

        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, (i + 1) | 0x1b0000);
        sprite[spr].hitag = 0;
        sprite[spr].x = x;
        sprite[spr].cstat = 0;
        sprite[spr].shade = -12;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].clipdist = 100;
        sprite[spr].xrepeat = 80;
        sprite[spr].yrepeat = 80;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].picnum = 1;
        sprite[spr].extra = -1;
    }

    /* Seed position and sector history. The angle history is untouched. */
    for (i = 0; i < 25; i++) {
        MoveQX[i] = x;
        MoveQY[i] = y;
        MoveQZ[i] = z;
        MoveQS[i] = sect;
    }
    nQHead = 0;
    QueenHead.tails = 7;
}

int BuildQueenEgg(short queen, short kind) {
#ifdef RELEASE_SEPT
    short spr, angle, parent, sect;
    long x, z, y;
#else
    short parent, angle, spr, sect;
    long z, y, x;
#endif
    int run;
    short egg = GrabEgg();

    if (egg < 0)
        return -1;
    parent = QueenList[queen].nSprite;
    x = sprite[parent].x;
    y = sprite[parent].y;
    sect = sprite[parent].sectnum;
    z = sector[sect].floorz;
    angle = sprite[parent].ang;
    spr = insertsprite(sect, 121);
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "queen.c", 487);

    sprite[spr].x = x;
    sprite[spr].y = y;
    sprite[spr].z = z;
    sprite[spr].shade = -12;
    sprite[spr].pal = 0;
    sprite[spr].clipdist = 50;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = (angle - 256 + RandomSize(9)) & 2047;
    if (!kind) {
        sprite[spr].xrepeat = 30;
        sprite[spr].yrepeat = 30;
        sprite[spr].xvel = sintable[(sprite[spr].ang + 512) & 2047];
        sprite[spr].yvel = sintable[sprite[spr].ang & 2047];
        sprite[spr].zvel = -6000;
        sprite[spr].cstat = 0;
    } else {
        sprite[spr].xrepeat = sprite[spr].yrepeat = 60;
        sprite[spr].xvel = sprite[spr].yvel = 0;
        sprite[spr].zvel = -2000;
        sprite[spr].cstat = 0x101;
    }
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].extra = -1;
    GrabTimeSlot(3);

    /* Only the large eggs start with a hatch timer. */
    QueenEgg[egg].health = 200;
    QueenEgg[egg].frame = 0;
    QueenEgg[egg].nSprite = spr;
    QueenEgg[egg].kind = kind;
    QueenEgg[egg].target = QueenList[queen].target;
    if (kind) {
        QueenEgg[egg].timer = 200;
        QueenEgg[egg].action = 4;
    } else {
        QueenEgg[egg].action = 0;
    }
    run = egg | 0x1d0000;
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
    QueenEgg[egg].nRun = AddRunRec(NewRun, run);
    return 0;
}

int BuildQueenHead(short queen) {
    short parent, spr, sect, angle;
#ifdef RELEASE_SEPT
    long x, z, y;
#else
    long z, x, y;
#endif

    parent = QueenList[queen].nSprite;
    x = sprite[parent].x;
    y = sprite[parent].y;
    sect = sprite[parent].sectnum;
    z = sector[sect].floorz;
    angle = sprite[parent].ang;
    spr = insertsprite(sect, 121);
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "queen.c", 732);

    sprite[spr].x = x;
    sprite[spr].y = y;
    sprite[spr].z = z;
    sprite[spr].cstat = 0;
    sprite[spr].shade = -12;
    sprite[spr].pal = 0;
    sprite[spr].clipdist = 70;
    sprite[spr].xrepeat = 80;
    sprite[spr].yrepeat = 80;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = angle;
    headVelShift = 2;
    SetHeadVel(spr);
    sprite[spr].zvel = -8192;
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].extra = -1;
    GrabTimeSlot(3);

    QueenHead.action = 0;
    QueenHead.health = 800;
    QueenHead.frame = 0;
    QueenHead.nSprite = spr;
    QueenHead.target = QueenList[queen].target;
    QueenHead.timer = 0;
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, 0x1b0000);
    QueenHead.nRun = AddRunRec(NewRun, 0x1b0000);
    QueenHead.tails = 0;
    return 0;
}

int BuildQueen(short spr, long x, long y, long z, short sect, short angle, short channel) {
    short queen;
#ifdef RELEASE_SEPT
    int index, run;
    short sectorId;
#else
    int run, index;
#endif

    /* A failed attempt also consumes a count. InitQueens resets it. */
    queen = --QueenCount;
    if (queen >= 0) {
        if ((int)spr == -1) {
            spr = insertsprite(sect, 121);
        } else {
            changespritestat(spr, 121);
            x = sprite[spr].x;
            y = sprite[spr].y;
#ifdef RELEASE_SEPT
            sectorId = sprite[spr].sectnum;
            z = sector[sectorId].floorz;
#else
            sect = sprite[spr].sectnum;
            z = sector[sect].floorz;
#endif
            angle = sprite[spr].ang;
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "queen.c", 1089);

        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].pal = 0;
        sprite[spr].clipdist = 100;
        sprite[spr].xrepeat = 80;
        sprite[spr].yrepeat = 80;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].picnum = 1;
        sprite[spr].ang = angle;
        sprite[spr].zvel = sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        index = queen;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        QueenList[index].action = 0;
        QueenList[index].health = 4000;
        QueenList[index].frame = 0;
        QueenList[index].nSprite = spr;
        QueenList[index].target = -1;
        QueenList[index].phase = 0;
        QueenList[index].shots = 5;
        QueenList[index].timer = 0;
        QueenChan[index] = channel;
        nHeadVel = 800;

        run = index | 0x1a0000;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
        AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}

void SetQueenSpeed(short spr, short speed) {
    sprite[spr].xvel = sintable[(sprite[spr].ang + 512) & 2047] >> FLIGHT_SHIFT(2 - speed);
    sprite[spr].yvel = sintable[sprite[spr].ang & 2047] >> FLIGHT_SHIFT(2 - speed);
}
