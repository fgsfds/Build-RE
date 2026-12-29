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

/* Bubble effects adapted from PCExhumed bubbles.cpp (NBlood 6f382f3).
 * The DOS game uses a packed run ID and two release-specific diagnostic
 * paths. See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "anims.h"
#ifdef RELEASE_SEPT
#include <stdio.h>
#endif

typedef struct {
    short nFrame;
    short nSeq;
    short nSprite;
    short nRunRec;
} Bubble;

typedef struct {
    short nTimer;
    short nSprite;
    short nPeriod;
} MachineRec;

extern void WheresMyMouth(short nSprite, long *x, long *y, long *z, short *sect);

short BubbleCount = 0;
Bubble BubbleList[200];
unsigned char nBubblesFree[200];
MachineRec Machine[125];
short nFreeCount;
short nMachineCount;

extern int SectAbove[1024];
extern short inita;
extern short levelnew;

void InitBubbles(void) {
    int i;
    BubbleCount = 0;
    nMachineCount = 0;
    for (i = 0; i < 200; i++) {
        nBubblesFree[i] = (unsigned char)i;
    }
    nFreeCount = (short)i;
}

void DestroyBubble(short nBubble) {
    short nSprite = BubbleList[nBubble].nSprite;
    DoSubRunRec((short)sprite[nSprite].lotag - 1);
    DoSubRunRec(sprite[nSprite].owner);
    SubRunRec(BubbleList[nBubble].nRunRec);
    mydeletesprite(nSprite);
    nBubblesFree[nFreeCount] = (unsigned char)nBubble;
    nFreeCount++;
}

short GetBubbleSprite(short nBubble) {
    return BubbleList[nBubble].nSprite;
}

/* The September build narrows the sector on entry. Its local order
 * preserves x in ESI and y in EBP across the allocator calls. */
#ifdef RELEASE_SEPT
int BuildBubble(int x, int y, int z, short nSect) {
    short nSize;
    int run;
    short spr;
    short nBubble;
#else
int BuildBubble(int x, int y, int z, int nSect) {
    short nSize;
    short nBubble;
    short spr;
    int run;
#endif

    nSize = RandomSize(3);
    if ((int)nSize > 4) {
        nSize -= 4;
    }
    if (nFreeCount <= 0) {
        return -1;
    }
    nFreeCount--;
    nBubble = nBubblesFree[nFreeCount];
    spr = insertsprite(nSect, 402);
    if (!(spr >= 0 && (int)spr < 4096)) {
        __assert(0, "spr>=0 && spr<MAXSPRITES", "bubbles.c", 118);
    }
    sprite[spr].x = x;
    sprite[spr].y = y;
    sprite[spr].z = z;
    sprite[spr].cstat = 0;
    sprite[spr].shade = -32;
    sprite[spr].pal = 0;
    sprite[spr].clipdist = 5;
    sprite[spr].xrepeat = 40;
    sprite[spr].yrepeat = 40;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    sprite[spr].picnum = 1;
    sprite[spr].ang = inita;
    sprite[spr].xvel = 0;
    sprite[spr].yvel = 0;
    sprite[spr].zvel = -1200;
    sprite[spr].lotag = (unsigned short)(HeadRun() + 1);
    sprite[spr].hitag = -1;
    sprite[spr].extra = -1;
    GrabTimeSlot(3);
    BubbleList[nBubble].nSprite = spr;
    BubbleList[nBubble].nFrame = 0;
    BubbleList[nBubble].nSeq = (short)(SeqOffsets[15] + nSize);
    run = nBubble | 0x140000;
    sprite[spr].owner = (short)AddRunRec((short)(sprite[spr].lotag - 1), run);
    BubbleList[nBubble].nRunRec = (short)AddRunRec(NewRun, run);
    return run;
}

/* The sector link is a dword, but only its signed low word is used.
 * Watcom holds it in AX while it tests the sprite tag in EDX. This
 * register contract emits no instructions. */
extern short bubbleSector(short);
#pragma aux bubbleSector = "" parm nomemory [ax] value [ax] modify exact [];

void FuncBubble(int nMessage, int damage, int nRun) {
    short nBubble = RunData[(short)nRun].nVal;
    short nSeq, nSprite;
    if (!(nBubble >= 0 && (int)nBubble < 200)) {
        __assert(0, "Bubble>=0 && Bubble<MAX_BUBBLES", "bubbles.c", 172);
    }
    nSprite = BubbleList[nBubble].nSprite;
    nSeq = BubbleList[nBubble].nSeq;
    switch (nMessage & 0x7f0000) {
    case 0x20000:
        MoveSequence(nSprite, nSeq, BubbleList[nBubble].nFrame);
        BubbleList[nBubble].nFrame++;
        if (BubbleList[nBubble].nFrame >= SeqSize[nSeq]) {
            BubbleList[nBubble].nFrame = 0;
        }
        sprite[nSprite].z += (unsigned long)sprite[nSprite].zvel;
        {
            int nSect = sprite[nSprite].sectnum;
            if (sprite[nSprite].z > sector[nSect].ceilingz) {
                return;
            }
            {
                short nAbove = bubbleSector((short)SectAbove[nSect]);
                if ((int)sprite[nSprite].hitag > -1 && (int)nAbove != -1) {
                    BuildAnim(-1, 70, 0, sprite[nSprite].x, sprite[nSprite].y,
                              sector[nAbove].floorz, nAbove, 64, 0);
                }
                DestroyBubble(nBubble);
            }
        }
        break;
    case 0x90000:
        PlotSequence((short)nMessage, nSeq, BubbleList[nBubble].nFrame, 1);
        tsprite[nMessage & 0xffff].owner = -1;
        break;
    case 0x80000:
    case 0xa0000:
        break;
    default:
#ifdef RELEASE_SEPT
        printf("unknown msg %d for Bubble\n", nMessage & 0x7f0000);
#else
        DebugOut("unknown msg %d for Bubble\n", nMessage & 0x7f0000);
#endif
        break;
    }
}

void DoBubbleMachines(void) {
    int i;
    MachineRec *m = Machine;
    for (i = 0; i < nMachineCount; i++, m++) {
        if (--m->nTimer <= 0) {
            spritetype *spr;
            m->nTimer = (short)(RandomWord() % m->nPeriod + 30);
            spr = &sprite[m->nSprite];
            BuildBubble(spr->x, spr->y, spr->z, spr->sectnum);
        }
    }
}

void BuildBubbleMachine(short nSprite) {
    MachineRec *m;
    if ((int)nMachineCount >= 125) {
        bail2dos("too many bubble machines in level %d\n", (int)levelnew);
    }
    m = &Machine[nMachineCount];
    m->nPeriod = 75;
    m->nSprite = nSprite;
    m->nTimer = m->nPeriod;
    nMachineCount++;
    sprite[nSprite].cstat = -32768;
}

void DoBubbles(short nSprite) {
    short nSect;
    long x, y, z;
    int nBubble;
    WheresMyMouth(nSprite, &x, &y, &z, &nSect);
    nBubble = BuildBubble(x, y, z, nSect);
    sprite[GetBubbleSprite((short)nBubble)].hitag = nSprite;
}
