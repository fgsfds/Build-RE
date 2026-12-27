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

/* Animation effects adapted from PCExhumed anims.cpp (NBlood 6f382f3).
 * See licenses/GPL-2.0.txt. The DOS releases store 16-bit animation IDs
 * and use the sprite's high tag to track a burning target. */
#include "build95.h"
#include "anims.h"
#ifdef RELEASE_SEPT
#include <stdio.h>
#endif

#define MAX_LIL_ANIM 400

typedef struct {
    short nSeq;
    short nFrame;
    short field_04;
    short nSprite;
} Anim;

short nMagicSeq = -1;
short nPreMagicSeq = -1;
short nSavePointSeq = -1;
short nAnimsFree = 0;

/* Explicit zero initializers keep the array definitions in source order.
 * WLINK gives these arrays 6,800 bytes of zero-filled storage. */
#pragma data_seg("_BSS", "BSS")
short AnimRunRec[MAX_LIL_ANIM] = { 0 };
short AnimsFree[MAX_LIL_ANIM] = { 0 };
void *AnimCallback[MAX_LIL_ANIM] = { 0 };
Anim AnimList[MAX_LIL_ANIM] = { 0 };
unsigned char AnimFlags[MAX_LIL_ANIM] = { 0 };
#pragma data_seg()

extern unsigned short StaticSound[];
extern unsigned short SectFlag[];

extern void StopSpriteSound(int nSprite);
extern void mychangespritesect(int nSprite, int nSector);
#ifdef RELEASE_SEPT
extern void DamageEnemy(int nSprite, int nSource, int nDamage);
#else
extern void DamageEnemy(short nSprite, short nSource, short nDamage);
#endif
extern void D3PlayFX(int nSound, int nSprite);

void InitAnims(void) {
    int i;
    for (i = 0; i < MAX_LIL_ANIM; i++) {
        AnimsFree[i] = i;
    }
    nAnimsFree = i;
    nMagicSeq = SeqOffsets[41] + 21;
    nPreMagicSeq = SeqOffsets[64];
    nSavePointSeq = SeqOffsets[41] + 12;
}

void DestroyAnim(short nAnim) {
    short nSprite = AnimList[nAnim].nSprite;

    if (nSprite >= 0) {
        StopSpriteSound(nSprite);
        SubRunRec(AnimRunRec[nAnim]);
        DoSubRunRec(sprite[nSprite].extra);
        FreeRun((short)sprite[nSprite].lotag - 1);
    }

    AnimsFree[nAnimsFree++] = nAnim;
}

void SetAnimCallback(short nAnim, void *cb) {
    AnimCallback[nAnim] = cb;
}

/* September passes promoted arguments. The scale is read as a byte. */
#ifdef RELEASE_SEPT
short BuildAnim(nSprite, nSequence, nOffset, x, y, z, nSector, nRepeat, nFlag)
short nSprite, nSequence, nOffset;
int x, y, z;
short nSector;
int nRepeat;
short nFlag;
{
#else
short BuildAnim(short nSprite, short nSequence, short nOffset, int x, int y, int z,
                short nSector, short nRepeat, short nFlag) {
#endif
    short nAnim;
    short nSeq;

    if (!nAnimsFree) {
        return -1;
    }

    nAnim = AnimsFree[--nAnimsFree];

    if ((int)nSprite == -1) {
        nSprite = insertsprite(nSector, 500);
    }

    sprite[nSprite].x = x;
    sprite[nSprite].y = y;
    sprite[nSprite].z = z;
    sprite[nSprite].cstat = 0;

    if ((int)(short)(nFlag & 4)) {
        sprite[nSprite].pal = 4;
        sprite[nSprite].shade = -64;
    } else {
        sprite[nSprite].pal = 0;
        sprite[nSprite].shade = -12;
    }

    sprite[nSprite].clipdist = 10;
    sprite[nSprite].yrepeat = sprite[nSprite].xrepeat = nRepeat;
    sprite[nSprite].picnum = 1;
    sprite[nSprite].xoffset = 0;
    sprite[nSprite].yoffset = 0;
    sprite[nSprite].ang = 0;
    sprite[nSprite].xvel = 0;
    sprite[nSprite].yvel = 0;
    sprite[nSprite].zvel = 0;

    if ((int)sprite[nSprite].statnum < 900) {
        sprite[nSprite].hitag = -1;
    }

    sprite[nSprite].lotag = HeadRun() + 1;
    sprite[nSprite].owner = -1;
    sprite[nSprite].extra = AddRunRec(sprite[nSprite].lotag - 1, nAnim | 0x100000);
    AnimRunRec[nAnim] = AddRunRec(NewRun, nAnim | 0x100000);

    nSeq = SeqOffsets[nSequence] + nOffset;
    AnimList[nAnim].nSeq = nSeq;
    AnimList[nAnim].nFrame = 0;
    AnimList[nAnim].field_04 = 256;
    AnimList[nAnim].nSprite = nSprite;
    AnimFlags[nAnim] = (unsigned char)nFlag;

    if ((int)(short)(nFlag & 0x80)) {
        sprite[nSprite].cstat |= 2;
    }

    return nAnim;
}

short GetAnimSprite(short nAnim) {
    return AnimList[nAnim].nSprite;
}

void FuncAnim(int a, int b, short nRun) {
    short nAnim;
    short nSprite;
    short nIgnitedSprite;
    short nSeq;
    short nFrame;
    short nSector;

    nAnim = RunData[nRun].nVal;
    if (!(nAnim >= 0 && (int)nAnim < MAX_LIL_ANIM)) {
        __assert(0, "nAnim>=0 && nAnim<MAX_LIL_ANIM", "anims.c", 212);
    }

    nSprite = AnimList[nAnim].nSprite;
    nSeq = AnimList[nAnim].nSeq;

    switch (a & 0x7f0000) {
        case 0x20000: {
            nFrame = AnimList[nAnim].nFrame;

            if (!(sprite[nSprite].cstat & (short)0x8000)) {
                MoveSequence(nSprite, nSeq, nFrame);
            }

            if ((int)sprite[nSprite].statnum == 404) {
                nIgnitedSprite = sprite[nSprite].hitag;
                if ((int)nIgnitedSprite > -1) {
                    sprite[nSprite].x = sprite[nIgnitedSprite].x;
                    sprite[nSprite].y = sprite[nIgnitedSprite].y;
                    sprite[nSprite].z = sprite[nIgnitedSprite].z;

                    nSector = sprite[nIgnitedSprite].sectnum;
                    if (nSector != sprite[nSprite].sectnum) {
                        if (nSector >= 0 && (int)nSector < 1024) {
                            mychangespritesect(nSprite, nSector);
                        } else {
                            goto destroy;
                        }
                    }

                    if (!nFrame) {
                        if (sprite[nIgnitedSprite].cstat == (short)0x8000 ||
                            (int)sprite[nIgnitedSprite].hitag-- < 15) {
                            /* Expiry still reaches the frame update below. */
                            sprite[nIgnitedSprite].hitag = 1;
                            DestroyAnim(nAnim);
                            mydeletesprite(nSprite);
                        } else {
                            DamageEnemy(nIgnitedSprite, -1,
                                        (sprite[nIgnitedSprite].hitag - 14) * 2);
                            if ((int)sprite[nIgnitedSprite].shade < 100) {
                                sprite[nIgnitedSprite].shade++;
                                sprite[nIgnitedSprite].pal = 0;
                            }
                            if (!(int)(short)(sprite[nIgnitedSprite].cstat & 0x101)) {
destroy:
                                DestroyAnim(nAnim);
                                mydeletesprite(nSprite);
                                return;
                            }
                        }
                    }
                }
            }

            AnimList[nAnim].nFrame++;
            if (AnimList[nAnim].nFrame >= SeqSize[nSeq]) {
                if ((int)(unsigned char)(AnimFlags[nAnim] & 0x10)) {
                    AnimList[nAnim].nFrame = 0;
                } else if (nSeq == nPreMagicSeq) {
                    AnimList[nAnim].nFrame = 0;
                    AnimList[nAnim].nSeq = nMagicSeq;
                    AnimFlags[nAnim] |= 0x10;
                    sprite[AnimList[nAnim].nSprite].cstat |= 2;
                } else if (nSeq == nSavePointSeq) {
                    AnimList[nAnim].nSeq++;
                    AnimList[nAnim].nFrame = 0;
                    AnimFlags[nAnim] |= 0x10;
                } else {
                    DestroyAnim(nAnim);
                    mydeletesprite(nSprite);
                }
                return;
            }
            return;
        }
        case 0x90000: {
            PlotSequence(a & 0xFFFF, nSeq, AnimList[nAnim].nFrame, 0x101);
            tsprite[a & 0xFFFF].owner = -1;
            return;
        }
        case 0xA0000:
            return;
        default:
#ifdef RELEASE_SEPT
            printf("unknown msg %x for anim\n", a & 0x7f0000);
#else
            DebugOut("unknown msg %x for anim\n", a & 0x7f0000);
#endif
            return;
    }
}

/* The caller passes a full register. Sprite subscripts use its signed low word. */
void BuildExplosion(int nSprite) {
    short nSeq;

    if ((int)(unsigned short)(SectFlag[sprite[(short)nSprite].sectnum] & 0x2000)) {
        nSeq = 75;
    } else if (sprite[(short)nSprite].z == sector[sprite[(short)nSprite].sectnum].floorz) {
        nSeq = 34;
    } else {
        nSeq = 36;
    }

    BuildAnim(-1, nSeq, 0, sprite[(short)nSprite].x, sprite[(short)nSprite].y,
              sprite[(short)nSprite].z, sprite[(short)nSprite].sectnum,
              sprite[(short)nSprite].xrepeat, 4);
}

short BuildSplash(short nSprite, short nSector) {
    short nRepeat;
    short nSound;
    short bIsLava;
    short nFlag;
    short nSeq;
    short nSplash;

    if ((int)sprite[nSprite].statnum == 200) {
        nRepeat = 20;
        nSound = 1;
    } else {
        nRepeat = sprite[nSprite].xrepeat + (RandomWord() % sprite[nSprite].xrepeat);
        nSound = 0;
    }

    bIsLava = SectFlag[nSector] & 0x4000;
    if (bIsLava) {
        nSeq = 43;
        nFlag = 4;
    } else {
        nSeq = 35;
        nFlag = 0;
    }

    nSplash = BuildAnim(-1, nSeq, 0, sprite[nSprite].x, sprite[nSprite].y,
                        sector[nSector].floorz, nSector, nRepeat, nFlag);
    nSplash = AnimList[nSplash].nSprite;
    if (!bIsLava) {
        D3PlayFX((unsigned short)(StaticSound[nSound] | 0xa00), nSplash);
    }

    return nSplash;
}
