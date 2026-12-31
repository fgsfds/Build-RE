#include "creature.h"

void InitRats(void) {
    int i;
    nRatCount = 0;
    nMinChunk = 9999;
    nMaxChunk = -1;
    for (i = 0x7a; i <= 0x83; i++) {
        short pic = GetSeqPicnum(0x19, (short)i, 0);
        if (pic < nMinChunk) {
            nMinChunk = pic;
        }
        if (pic > nMaxChunk) {
            nMaxChunk = pic;
        }
    }
    nPlayerPic = GetSeqPicnum(0x19, 0x78, 0);
}

void SetRatVel(short nSprite) {
    short ang = sprite[nSprite].ang;
    sprite[nSprite].xvel = (short)(sintable[(ang + 512) & 0x7ff] >> 2);
    sprite[nSprite].yvel = (short)(sintable[ang & 0x7ff] >> 2);
}

/* Both releases read the low word of the stack sector at insertion.
 * The retail parameter and local copies keep Z in EBP, where the
 * September build keeps Y. Neither version increments a full pool. */
#ifdef RELEASE_SEPT
int BuildRat(short spr, long x, long y, long z, short sect, short angle) {
    short rat;
    int run;
#else
int BuildRat(short spr, long x, long y, long z, int sect, short angle) {
    short rat, head;
    int run;
    unsigned char pal;
#endif

    if ((int)nRatCount >= MAX_RATS)
        return -1;
    rat = nRatCount++;
    if (spr >= 0) {
        angle = sprite[spr].ang;
        changespritestat(spr, 108);
    } else {
        spr = insertsprite((short)sect, 108);
        if (!(spr >= 0 && (int)spr < 4096))
            __assert(0, "spr>=0 && spr<MAXSPRITES", "rat.c", 139);
        sprite[spr].x = x;
        sprite[spr].y = y;
        sprite[spr].z = z;
    }

    sprite[spr].cstat = 0x101;
    sprite[spr].shade = -12;
#ifdef RELEASE_SEPT
    sprite[spr].pal = sector[sprite[spr].sectnum].ceilingpal;
#else
    pal = sector[sprite[spr].sectnum].ceilingpal;
    sprite[spr].pal = pal;
#endif
    sprite[spr].clipdist = 30;
    sprite[spr].xrepeat = 50;
    sprite[spr].yrepeat = 50;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = angle;
    sprite[spr].xvel = sprite[spr].yvel = 0;
    sprite[spr].zvel = 0;
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].hitag = 0;
    sprite[spr].extra = -1;

    if (angle < 0)
        RatList[rat].action = 4;
    else
        RatList[rat].action = 2;
    RatList[rat].frame = 0;
    RatList[rat].nSprite = spr;
    RatList[rat].target = -1;
    RatList[rat].timer = RandomSize(5);
    RatList[rat].count = RandomSize(3);

    run = rat | 0x240000;
#ifdef RELEASE_SEPT
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, run);
#else
    head = sprite[spr].lotag - 1;
    sprite[spr].owner = AddRunRec(head, run);
#endif
    RatList[rat].nRunRec = AddRunRec(NewRun, run);
    return 0;
}

/* Sample one chunk, then one body. The first sight line starts halfway
 * to the ceiling. The second reads the current sprite Z and sector. */
short FindFood(short spr) {
    spritetype *item;
    short sect = sprite[spr].sectnum;
    int index;
    long x = sprite[spr].x;
    long y = sprite[spr].y;
    /* Preserve the 32-bit sum before signed division toward zero. */
    long z = (long)((unsigned long)sprite[spr].z + sector[sect].ceilingz) / 2;

    if (nChunkTotal) {
        index = (short)((unsigned)RandomSize(7) % nChunkTotal);
        if (nChunkSprite[index] != -1) {
            item = &sprite[nChunkSprite[index]];
            if ((short)cansee(x, y, z, sect, item->x, item->y, item->z, item->sectnum))
                return nChunkSprite[index];
        }
    }
    if (nBodyTotal) {
        index = (unsigned)RandomSize(7) % nBodyTotal;
        if (nBodySprite[index] != -1) {
            item = &sprite[nBodySprite[index]];
            if (item->picnum == nPlayerPic &&
                (short)cansee(x, y, sprite[spr].z, sprite[spr].sectnum,
                              item->x, item->y, item->z, item->sectnum))
                return nBodySprite[index];
        }
    }
    return -1;
}
