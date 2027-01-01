#include "build95.h"
#include "anims.h"
#include "buildaux.h"
#include "sequence.h"
#include "actors.h"

#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
/* The retail constructor carries Y in EDI across sprite allocation.
 * This identity constraint emits no instructions. */
extern long fishY(long);
#pragma aux fishY = "" parm nomemory [edi] value [edi] modify exact nomemory [];
#endif

/* The first word of each action pair is the sequence offset. */
extern short ActionSeq[][2];
extern short FishSprite;
extern short nChunksFree;
extern int nFreeChunk[MAX_FISH_LIMBS];
extern short sintable[2048];

extern int RandomBit(void);
extern int RandomByte(void);
extern int Gravity(short spr);
extern int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask);

void InitFishes(void) {
    int i;
    FishCount = 0;
    FishSprite = 1;
    nChunksFree = MAX_FISH_LIMBS;
    for (i = 0; i < MAX_FISH_LIMBS; i++) {
        nFreeChunk[i] = i;
    }
}

/* Both limb routines form the flat DOS address before checking the
 * signed index. Do the arithmetic as integers and wait for the check
 * before accessing the sprite. */
#define LIMB_SPRITE(spr) ((spritetype *)((unsigned long)sprite + (spr) * (long)sizeof(spritetype)))

int BuildFishLimb(short fish, int part) {
    spritetype *body, *piece;
    short spr;
    FishLimb *limb;
    short chunk;
    int run;

    if (nChunksFree <= 0) {
        run = -1;
    } else {
        chunk = nFreeChunk[--nChunksFree];
        limb = &FishChunk[chunk];
        fish = FishList[fish].nSprite;
        body = &sprite[fish];
        spr = insertsprite(body->sectnum, 99);
        piece = LIMB_SPRITE(spr);
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "fish.c", 125);

        limb->nSprite = spr;
        limb->sequence = (short)part + 40;
        limb->frame = (unsigned)RandomSize(3) % SeqSize[SeqOffsets[19] + limb->sequence];
        piece->x = body->x;
        piece->y = body->y;
        piece->z = body->z;
        piece->cstat = 0;
        piece->shade = -12;
        piece->pal = 0;
        piece->xvel = (RandomSize(5) - 16) * 256;
        piece->yvel = (RandomSize(5) - 16) * 256;
        piece->zvel = -(RandomByte() + 512) * 2;
        piece->xrepeat = 64;
        piece->yrepeat = 64;
        piece->xoffset = 0;
        piece->yoffset = 0;
        /* The initial picture is the part number. Only a tick uses the
         * sequence picture, even though the constructor performs the lookup. */
        GetSeqPicnum(19, limb->sequence, 0);
        piece->picnum = part;
        piece->lotag = HeadRun() + 1;
        piece->clipdist = 0;
        GrabTimeSlot(3);
        piece->extra = -1;

        run = chunk | 0x200000;
        piece->owner = AddRunRec(piece->lotag - 1, run);
        piece->hitag = AddRunRec(NewRun, run);
    }
    return run;
}

void BuildBlood(int x, int y, int z, short nSect) {
    BuildAnim(-1, 19, 36, x, y, z, nSect, 75, 128);
}

void FuncFishLimb(int message, int damage, short nRun) {
    short chunk = RunData[nRun].nVal;
    short spr = FishChunk[chunk].nSprite;
    spritetype *piece;
    short seq;

    piece = LIMB_SPRITE(spr);
    if (!(spr >= 0 && (int)spr < 4096))
        __assert(0, "spr>=0 && spr<MAXSPRITES", "fish.c", 198);
    seq = SeqOffsets[19] + FishChunk[chunk].sequence;

    switch (message & 0x7f0000) {
    case 0x20000: {
        int depth;
        long floor;

        piece->picnum = GetSeqPicnum2(seq, FishChunk[chunk].frame);
        Gravity(spr);
        if (++FishChunk[chunk].frame >= SeqSize[seq]) {
            FishChunk[chunk].frame = 0;
            if (RandomBit())
                BuildBlood(piece->x, piece->y, piece->z, piece->sectnum);
        }

        floor = sector[piece->sectnum].floorz;
        if (floor <= piece->z) {
            piece->z = (long)((unsigned long)piece->z + 256);
            depth = (int)((unsigned long)piece->z - floor);
            if (depth > 0x6400) {
                piece->zvel = 0;
                DoSubRunRec(piece->owner);
                FreeRun((short)piece->lotag - 1);
                SubRunRec(piece->hitag);
                mydeletesprite(spr);
            } else if (depth > 0) {
                piece->zvel = 1024;
            }
        } else if (movesprite(spr, piece->xvel * 256, piece->yvel * 256,
                              piece->zvel, 2560, -2560, 1)) {
            piece->xvel = piece->yvel = 0;
        }
        break;
    }
    case 0x90000: {
        short view = (short)(message & 0xffff);
        PlotSequence(view, seq, FishChunk[chunk].frame, 1);
        break;
    }
    }
}

#undef LIMB_SPRITE

#ifdef RELEASE_SEPT
int BuildFish(short spr, long x, long y, long z, int sectorIndex, short angle) {
    short sect = sectorIndex;
#else
int BuildFish(short spr, long x, long y, long z, short sect, short angle) {
#endif
    short enemy;
    int run;

    /* The counter advances even on a failed allocation. */
    enemy = FishCount++;
    if ((int)enemy < MAX_FISH) {
        if (spr != -1) {
            x = sprite[spr].x;
            y = sprite[spr].y;
            z = sprite[spr].z;
            angle = sprite[spr].ang;
            changespritestat(spr, 103);
        } else {
            spr = insertsprite(sect, 103);
        }
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "fish.c", 275);

#if defined(__WATCOMC__) && !defined(RELEASE_SEPT)
        y = fishY(y);
#endif
        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
        sprite[spr].cstat = 0x101;
        sprite[spr].shade = -12;
        sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
        sprite[spr].clipdist = 80;
        sprite[spr].xrepeat = 40;
        sprite[spr].yrepeat = 40;
        sprite[spr].xoffset = 0;
        sprite[spr].yoffset = 0;
        sprite[spr].picnum = GetSeqPicnum(19, ActionSeq[0][0], 0);
        sprite[spr].ang = angle;
        sprite[spr].xvel = 0;
        sprite[spr].yvel = 0;
        sprite[spr].zvel = 0;
        sprite[spr].lotag = HeadRun() + 1;
        sprite[spr].hitag = 0;
        sprite[spr].extra = -1;
        GrabTimeSlot(3);

        FishList[enemy].action = 0;
        FishList[enemy].health = 200;
        FishList[enemy].frame = 0;
        FishList[enemy].nSprite = spr;
        FishList[enemy].target = -1;
        FishList[enemy].timer = 60;

        run = enemy | 0x120000;
        sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
        FishList[enemy].nRunRec = AddRunRec(NewRun, run);
        nCreaturesLeft++;
        return run;
    }
    return -1;
}

void DestroyFish(short nFish) {
    short nSprite = FishList[nFish].nSprite;
    DoSubRunRec(sprite[nSprite].owner);
    FreeRun((short)sprite[nSprite].lotag - 1);
    SubRunRec(FishList[nFish].nRunRec);
    mydeletesprite(nSprite);
}

int FishBitesEnemy(short nFishSprite, short nTargetSprite) {
    if (klabs((int)((unsigned long)sprite[nTargetSprite].x - sprite[nFishSprite].x)) > 0x500 ||
        klabs((int)((unsigned long)sprite[nTargetSprite].y - sprite[nFishSprite].y)) > 0x500 ||
        klabs((int)((unsigned long)sprite[nTargetSprite].z - sprite[nFishSprite].z)) > 0xa00) {
        return 0;
    }
    return 1;
}

void IdleFish(short fish, short vertical) {
    short spr = FishList[fish].nSprite;
    short angle = sprite[spr].ang;

    angle += 256 - RandomSize(9) + 1024;
    /* Read the narrowed angle back from the sprite for both velocities. */
    ((volatile spritetype *)sprite)[spr].ang = angle & 2047;
    sprite[spr].xvel = sintable[(sprite[spr].ang + 512) & 2047] >> 8;
    sprite[spr].yvel = sintable[sprite[spr].ang & 2047] >> 8;
    FishList[fish].action = 0;
    FishList[fish].frame = 0;
    sprite[spr].zvel = RandomSize(9);
    if (vertical == 0) {
        if (RandomBit())
            sprite[spr].zvel = -sprite[spr].zvel;
    } else if (vertical < 0) {
        sprite[spr].zvel = -sprite[spr].zvel;
    }
}
