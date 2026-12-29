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
