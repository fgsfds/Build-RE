/*
Copyright (C) 2010-2019 EDuke32 developers and contributors
Copyright (C) 2019 sirlemonhead, Nuke.YKT

This file is part of PCExhumed.

PCExhumed is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License version 2
as published by the Free Software Foundation.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 51 Franklin Street, Fifth Floor, Boston, MA  02110-1301, USA.
*/

/* Sequence loading and rendering adapted from PCExhumed sequence.cpp
 * (NBlood 6f382f3). The DOS renderer uses the original Build sprite layout,
 * VGA flags and page coordinates. See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "sound.h"
#include "sequence.h"
#include "trigdat.h"

extern short chunks;
extern short ChunkPict[];
extern short ChunkXpos[];
extern short ChunkYpos[];
extern short ChunkFlag[];
extern short SeqBase[];
extern short FrameBase[];
extern short FrameSize[];
extern short FrameFlag[];
extern short FrameSound[];
extern short nPilotLightBase;
extern short nPilotLightFrame;
extern int laststatusx;
extern int laststatusy;
extern short laststatustile;
extern short bHiRes;
extern int nLocalPlayer;
extern short nPlayerViewSect[];
extern unsigned short SectFlag[];
extern short nPlayerInvisible[];
extern long nPlayerDAng;
extern long windowx1, windowy1, windowx2, windowy2;

extern void loadtile(int tilenum);
extern void overwritesprite(int x, int y, int tilenum, int shade, int stat, int dapalnum);
extern void rotatesprite(int sx, int sy, int z, short angle, short picnum,
                         signed char shade, char pal, int stat,
                         int x1, int y1, int x2, int y2);

extern short sequences;
extern const char *SeqNames[];
extern short nShadowPic;
extern short nShadowWidth;
extern short nFlameHeight;
extern short nBackgroundPic;
extern short nPilotLightCount;
extern short nFontFirstChar;
extern short tilesizx[], tilesizy[];
extern long picanm[];
extern int initx, inity, initz;
extern int nCamerax, nCameray, spritesortcnt, nNetPlayerCount;
extern short eyelevel[];
extern short ReadSequence(const char *name);
extern int printf(const char *, ...);

void precacheanims(void) {
    int i;
    for (i = 0; i < chunks; i++) {
        loadtile(ChunkPict[i]);
    }
}

short GetFirstSeqPicnum(short nSeq) {
    short chunk = FrameBase[SeqBase[SeqOffsets[nSeq]]];
    return ChunkPict[chunk];
}

enum {
    SEQ_FLAMER = 4,
    SEQ_SHADOW = 32,
    SEQ_FIRE_POOF = 38,
    SEQ_BACKGROUND = 58,
    SEQ_FONT = 69,
    SEQ_FILES = 78
};

void LoadSequences(void) {
    short i, seq, size;

    for (i = 0; (int)i < SEQ_FILES; i++) {
        SeqOffsets[i] = sequences;
        if (!ReadSequence(SeqNames[i])) {
            printf("Error loading '%s'\n", SeqNames[i]);
        }
    }

    nShadowPic = GetFirstSeqPicnum(SEQ_SHADOW);
    nShadowWidth = tilesizx[nShadowPic];
    nFlameHeight = tilesizy[GetFirstSeqPicnum(SEQ_FIRE_POOF)];
    nBackgroundPic = GetFirstSeqPicnum(SEQ_BACKGROUND);
    seq = SeqOffsets[SEQ_FLAMER] + 3;
    nPilotLightBase = SeqBase[seq];
    nPilotLightCount = SeqSize[seq];
    nPilotLightFrame = 0;
    nFontFirstChar = GetFirstSeqPicnum(SEQ_FONT);
    /* Font glyphs use their own origin. Clear both signed tile offsets. */
    size = SeqSize[SeqOffsets[SEQ_FONT]];
    for (i = 0; i < size; i++) {
        picanm[nFontFirstChar + i] &= 0xff0000ffUL;
    }
}

short SpriteSequence(short nSprite, short nSeq, short nFrame) {
    short direction, index;
    int flip;
    unsigned char y;

    index = GetMyAngle(initx - tsprite[nSprite].x, inity - tsprite[nSprite].y);
    direction = ((tsprite[nSprite].ang - index + 128) & 2047) >> 8;
    index = FrameBase[nFrame + SeqBase[nSeq + direction]];
    flip = ChunkFlag[index] & 1;
    if (flip) {
        tsprite[nSprite].xoffset = ChunkXpos[index];
        tsprite[nSprite].cstat |= 4;
    } else {
        tsprite[nSprite].xoffset = -ChunkXpos[index];
    }
    y = ChunkYpos[index];
    tsprite[nSprite].yoffset = -y;
    tsprite[nSprite].picnum = ChunkPict[index];
    return ChunkPict[index];
}

void DrawStatusSequence(short nSeq, short nFrame, short yOffset) {
    int frame = nFrame + SeqBase[nSeq];
    short chunk = FrameBase[frame];
    short count = FrameSize[frame];
    short stat;
    int flag;

    while (--count >= 0) {
        stat = 1;
        laststatusx = ChunkXpos[chunk] + 160;
        laststatusy = ChunkYpos[chunk] + 100 + yOffset;
        flag = ChunkFlag[chunk] & 1;
        if (flag) {
            stat = 9;
        }
        flag = ChunkFlag[chunk] & 2;
        if (flag) {
            stat |= 0x10;
        }
        laststatustile = ChunkPict[chunk];
        if (bHiRes) {
            stat |= 2;
        }
        overwritesprite(laststatusx, laststatusy, laststatustile, 0, (signed char)stat, 0);
        chunk++;
    }
}

void DrawSequenceT(short nSeq, short nFrame) {
    int frame = nFrame + SeqBase[nSeq];
    short chunk = FrameBase[frame];
    short count = FrameSize[frame];
    int x, y;
    short stat, tile;
    int flipX, flipY;

    while (--count >= 0) {
        stat = 5;
        x = ChunkXpos[chunk] + 160;
        flipX = ChunkFlag[chunk] & 1;
        if (flipX) {
            stat = 13;
        }
        y = ChunkYpos[chunk] + 100;
        flipY = ChunkFlag[chunk] & 2;
        if (flipY) {
            stat |= 0x10;
        }
        tile = ChunkPict[chunk];
        overwritesprite(x, y, tile, 0, (signed char)stat, 0);
        chunk++;
    }
}

short GetFrameFlag(short nSeq, short nFrame) {
    return FrameFlag[nFrame + SeqBase[nSeq]];
}

void DrawPilotLightSeq(short xOffset, short yOffset) {
    int nSect = nPlayerViewSect[nLocalPlayer];
    short frame, chunk, count;
    short stat, tile;
    int x, y;
    int underwater = SectFlag[nSect] & 0x2000;

    if (underwater) {
        return;
    }
    frame = nPilotLightFrame + nPilotLightBase;
    chunk = FrameBase[frame];
    count = FrameSize[frame];
    while (--count >= 0) {
        stat = 2;
        x = (160 + xOffset) + ChunkXpos[chunk];
        y = (100 + yOffset) + ChunkYpos[chunk];
        tile = ChunkPict[chunk];
        rotatesprite((unsigned)x << 16, (unsigned)y << 16, 0x10000,
                     (-(short)nPlayerDAng * 8) & 2047, tile, -127, 1,
                     (signed char)stat, windowx1, windowy1, windowx2, windowy2);
        chunk++;
    }
}

short DrawGunSequence(short nSeq, short nFrame, short xOffset, short yOffset,
                      signed char shade, signed char pal) {
    short chunk, count, flags, tile;
    int x, y;
    short stat;
    int flag;

    nFrame += SeqBase[nSeq];
    chunk = FrameBase[nFrame];
    count = FrameSize[nFrame];
    flags = FrameFlag[nFrame];
    while (--count >= 0) {
        stat = 3;
        x = ChunkXpos[chunk] + 160;
        flag = ChunkFlag[chunk] & 1;
        if (flag) {
            stat = 11;
        }
        y = ChunkYpos[chunk] + 100;
        flag = ChunkFlag[chunk] & 2;
        if (flag) {
            stat |= 0x10;
        }
        tile = ChunkPict[chunk];
        flag = flags & 4;
        if (flag) {
            shade = -100;
        }
        if (nPlayerInvisible[nLocalPlayer]) {
            stat |= 4;
        }
        overwritesprite(x + xOffset, y + yOffset, tile, shade, (signed char)stat, pal);
        chunk++;
    }
    return flags;
}

void FillSequence(short nSeq, short nFrame) {
    int frame = nFrame + SeqBase[nSeq];
    short chunk = FrameBase[frame];
    short count = FrameSize[frame];
    int x, y;
    short stat, tile;
    int flipX, flipY;

    while (--count >= 0) {
        stat = 1;
        x = ChunkXpos[chunk] + 160;
        flipX = ChunkFlag[chunk] & 1;
        if (flipX) {
            stat = 9;
        }
        y = ChunkYpos[chunk] + 100;
        flipY = ChunkFlag[chunk] & 2;
        if (flipY) {
            stat |= 0x10;
        }
        tile = ChunkPict[chunk];
        overwritesprite(x, y, tile, -63, (signed char)stat, 0);
        chunk++;
    }
}

short GetFrameSound(short nSeq, short nFrame) {
    return FrameSound[nFrame + SeqBase[nSeq]];
}

void MoveSequence(short nSprite, short nSeq, short nFrame) {
    short nSound = FrameSound[nFrame + SeqBase[nSeq]];
    if ((int)nSound == -1) {
        return;
    }
    if ((int)nSprite > -1) {
        D3PlayFX((unsigned short)nSound, nSprite);
    } else {
        PlayLocalSound((unsigned short)nSound, 0);
    }
}

short GetSeqPicnum2(short nSeq, short nFrame) {
    short nBase;
    nFrame += SeqBase[nSeq];
    nBase = FrameBase[nFrame];
    return ChunkPict[nBase];
}

short GetSeqPicnum(short nSeq, short nOffset, short nFrame) {
    nOffset += SeqOffsets[nSeq];
    nFrame += SeqBase[nOffset];
    nSeq = FrameBase[nFrame];
    return ChunkPict[nSeq];
}

short PlotSequence(short nSprite, short nSeq, short nFrame, short nFlags) {
    short direction;
    short frame, chunk, count;
    short tile, owner;
    int base;
    signed char shade;
    int flag;

    direction = GetMyAngle((int)((unsigned)nCamerax - tsprite[nSprite].x),
                           (int)((unsigned)nCameray - tsprite[nSprite].y));
    flag = nFlags & 1;
    if (flag)
        direction = 0;
    else
        direction = ((tsprite[nSprite].ang - direction + 128) & 2047) >> 8;
    /* Lighting comes from the unrotated frame. The selected octant
     * supplies its own chunk list. */
    frame = nFrame + SeqBase[nSeq];
    nFrame += SeqBase[nSeq + direction];
    chunk = FrameBase[nFrame];
    count = FrameSize[nFrame];
    shade = tsprite[nSprite].shade;
    flag = FrameFlag[frame] & 4;
    if (flag)
        shade -= 100;

    tile = ChunkPict[chunk];
    flag = nFlags & 0x100;
    if (flag)
        base = -3;
    else
        base = 100;
    owner = tsprite[nSprite].owner;

    /* The renderer reserves a sorted sprite for each chunk. The
     * original entry becomes the shadow or is hidden by owner -1. */
    while (--count >= 0) {
        tsprite[spritesortcnt].x = tsprite[nSprite].x;
        tsprite[spritesortcnt].y = tsprite[nSprite].y;
        tsprite[spritesortcnt].z = tsprite[nSprite].z;
        tsprite[spritesortcnt].shade = shade;
        tsprite[spritesortcnt].pal = tsprite[nSprite].pal;
        tsprite[spritesortcnt].xrepeat = tsprite[nSprite].xrepeat;
        tsprite[spritesortcnt].yrepeat = tsprite[nSprite].yrepeat;
        tsprite[spritesortcnt].ang = tsprite[nSprite].ang;
        tsprite[spritesortcnt].owner = tsprite[nSprite].owner;
        tsprite[spritesortcnt].sectnum = tsprite[nSprite].sectnum;
        tsprite[spritesortcnt].cstat = tsprite[nSprite].cstat | 0x80;
        tsprite[spritesortcnt].statnum = count + base + 1;
        flag = ChunkFlag[chunk] & 1;
        if (flag) {
            tsprite[spritesortcnt].xoffset = ChunkXpos[chunk];
            tsprite[spritesortcnt].cstat |= 4;
        } else {
            tsprite[spritesortcnt].xoffset = -ChunkXpos[chunk];
        }
        tsprite[spritesortcnt].yoffset = -ChunkYpos[chunk];
        tsprite[spritesortcnt].picnum = ChunkPict[chunk];
        chunk++;
        spritesortcnt++;
    }

    flag = tsprite[nSprite].cstat & 0x101;
    if (flag && ((int)sprite[owner].statnum != 100 || nNetPlayerCount == 0)) {
        long floor = sector[tsprite[nSprite].sectnum].floorz;
        if (floor > (int)((unsigned)initz + eyelevel[nLocalPlayer])) {
            short width;
            tsprite[nSprite].picnum = nShadowPic;
            width = tilesizx[tile] * 32 / nShadowWidth;
            width -= (long)((unsigned long)floor - tsprite[nSprite].z) >> 10;
            if ((int)width < 1)
                width = 1;
            tsprite[nSprite].cstat = 0x22;
            tsprite[nSprite].z = (long)((unsigned long)floor + 1);
            tsprite[nSprite].xrepeat = tsprite[nSprite].yrepeat = width;
            tsprite[nSprite].statnum = -3;
            tsprite[nSprite].pal = 0;
        } else {
            tsprite[nSprite].owner = -1;
        }
    } else {
        tsprite[nSprite].owner = -1;
    }
    /* AX reports the first chunk even after replacing the picture. */
    return tile;
}
