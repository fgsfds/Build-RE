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

/* Object, trail and sector helpers adapted from PCExhumed object.cpp
 * (NBlood 6f382f3) for the DOS layouts and ABI. See licenses/GPL-2.0.txt. */
#include <stdarg.h>
#include "build95.h"
#include "sound.h"
#include "channel.h"
#include "player.h"
#include "object.h"

extern Trail sTrail[20];
extern MoveSect sMoveSect[];
extern short sMoveDir[];
extern Drip sDrip[];
extern void CreatePushBlock(short nSector);
extern int AllocChannel(int value);

extern short ObjectCount;
extern short nTraps;
extern short nDrips;
extern short nBobs;
extern short nTrails;
extern short nTrailPoints;
extern short nMoveSects;
extern short nEnergyBlocks;
#ifndef RELEASE_SEPT
extern short nDronePitch;
extern short nFinaleStage;
extern int lFinaleStart;
extern short nSmokeSparks;
#endif
extern short ElevCount;
extern short nElevSound;
extern short nStoneSound;
extern short WallFaceCount;
extern short PointCount;
extern short PointFree[];
extern int SlideCount;
extern short SlideFree[];
extern short headspritesect[];
extern short nextspritesect[];

extern void *memset(void *dst, int c, unsigned int n);
extern int GetSpriteHeight(int nSprite);
#ifndef RELEASE_SEPT
extern void BuildSpark(int nSprite, int a2);
extern void PlayFX2(int nSound, int nSprite);
#endif
extern short GetPlayerFromSprite(short nSprite);
#ifdef RELEASE_SEPT
extern void DamageEnemy(int nSprite, int nSource, int nDamage);
#else
extern void DamageEnemy(short nSprite, short nSource, short nDamage);
#endif

short CheckSectorSprites(short nSector, short crush) {
    short blocked = 0;
    short i;
    int height;
    if (crush == 0) {
        for (i = headspritesect[nSector]; (int)i != -1; i = nextspritesect[i]) {
            if ((int)(short)(sprite[i].cstat & 0x101)) return 1;
        }
        return 0;
    }
    height = sector[nSector].floorz - sector[nSector].ceilingz;
    for (i = headspritesect[nSector]; (int)i != -1; i = nextspritesect[i]) {
        if ((int)(short)(sprite[i].cstat & 0x101) && height < GetSpriteHeight(i)) {
            if ((int)crush != 1) return 1;
            blocked = 1;
            DamageEnemy(i, -1, 5);
            if ((int)sprite[i].statnum == 100 && PlayerList[GetPlayerFromSprite(i)].nHealth <= 0) {
                PlayFXAtXYZ(StaticSound[60], sprite[i].x, sprite[i].y, sprite[i].z,
                            (short)(sprite[i].sectnum | 0x4000));
            }
        }
    }
    return blocked;
}

void MoveSectorSprites(short nSector, int dz) {
    short i;
    for (i = headspritesect[nSector]; (int)i != -1; i = nextspritesect[i]) {
        if ((int)sprite[i].statnum != 200) {
            sprite[i].z += dz;
        }
    }
}

void InitObjects(void) {
    ObjectCount = 0;
    nTraps = 0;
    nDrips = 0;
    nBobs = 0;
    nTrails = 0;
    nTrailPoints = 0;
    nMoveSects = 0;

    memset(sTrail, 0xff, sizeof(sTrail));

    nEnergyBlocks = 0;
#ifndef RELEASE_SEPT
    nDronePitch = 0;
    nFinaleStage = 0;
    lFinaleStart = 0;
    nSmokeSparks = 0;
#endif
}

void InitElev(void) {
    ElevCount = 1024;
}

void StartElevSound(short nSprite, short flags) {
    if ((int)(short)(flags & 2)) {
        D3PlayFX(StaticSound[nElevSound], nSprite);
    } else {
        D3PlayFX(StaticSound[nStoneSound], nSprite);
    }
}

void InitWallFace(void) {
    WallFaceCount = 4096;
}

extern WallSwitch WallFace[];

int BuildWallFace(short nChannel, short nWall, short count, ...) {
    int index;
    va_list pics;
    /* The DOS pool allocates from the end. bail2dos terminates. */
    if (WallFaceCount > 0) {
        index = --WallFaceCount;
    } else {
        bail2dos("Too many wall faces!\n");
    }
    WallFace[index].count = 0;
    WallFace[index].wall = nWall;
    WallFace[index].channel = nChannel;
    if ((int)count > 8) count = 8;
    va_start(pics, count);
    while (WallFace[index].count < count) {
        WallFace[index].pic[WallFace[index].count++] = (short)va_arg(pics, int);
    }
    va_end(pics);
    return index | 0x70000;
}

void FuncWallFace(int msg, int damage, short run) {
    short ws = RunData[run].nVal;
    short nChannel, frame;
    if (ws < 0 || (int)ws >= 4096) {
#ifdef RELEASE_SEPT
        __assert(0, "ws>=0 && ws<MAXWALLFACE", "object.c", 656);
#else
        __assert(0, "ws>=0 && ws<MAXWALLFACE", "object.c", 690);
#endif
    }
    nChannel = WallFace[ws].channel;
    if ((msg & 0x7f0000) != 0x10000) return;
    frame = channel[nChannel].value;
    /* Preserve the original inclusive upper bound. */
    if (frame <= WallFace[ws].count && frame >= 0) {
        wall[WallFace[ws].wall].picnum = WallFace[ws].pic[frame];
    }
}

void InitPoint(void) {
    short i;
    PointCount = 0;
    for (i = 0; (int)i < 1024; i++) {
        PointFree[i] = i;
    }
}

short GrabPoint(void) {
    return PointFree[PointCount++];
}

void DropPoint(short nPoint) {
    PointFree[PointCount--] = nPoint;
}

int LongSeek(int *val, int target, int minStep, int maxStep) {
    int diff = target - *val;
    if (diff < 0) {
        if (-minStep > diff) {
            diff = -minStep;
        }
        *val += diff;
    }
    if (diff > 0) {
        if (maxStep < diff) {
            diff = maxStep;
        }
        *val += diff;
    }
    return diff;
}

void InitSlide(void) {
    int i;
    SlideCount = 128;
    for (i = 0; i < 128; i++) {
        SlideFree[i] = (short)i;
    }
}

short GrabSlide(void) {
    SlideCount--;
    return SlideFree[SlideCount];
}

#ifdef RELEASE_SEPT
extern Trap sTrap[];
extern short nTrapInterval[];

/* Preserve the EAX array index after GrabTimeSlot. */
extern int trapIndex(int);
#pragma aux trapIndex = "" parm nomemory [eax] value [eax] modify exact nomemory [];

int BuildTrap(short nSprite, short fire, short tag, short speed) {
    short trap, wallnum;
    sectortype *sect;
    int i;

    if ((int)nTraps >= 40) bail2dos("Too many traps!\n");
    trap = nTraps++;
    changespritestat(nSprite, 0);
    sprite[nSprite].cstat = (short)0x8000;
    sprite[nSprite].xvel = 0;
    sprite[nSprite].yvel = 0;
    sprite[nSprite].zvel = 0;
    sprite[nSprite].extra = -1;
    sprite[nSprite].lotag = HeadRun() + 1;
    sprite[nSprite].hitag = AddRunRec(NewRun, trap | 0x1f0000);
    sprite[nSprite].owner = AddRunRec(sprite[nSprite].lotag - 1, trap | 0x1f0000);
    GrabTimeSlot(3);

    sTrap[trapIndex(trap)].sprite = nSprite;
    sTrap[trap].type = fire ? 14 : 15;
    sTrap[trap].timer = -1;
    nTrapInterval[trap] = 64 - 2 * speed;
    if ((int)nTrapInterval[trap] < 5) nTrapInterval[trap] = 5;
    sTrap[trap].pic1 = sTrap[trap].pic2 = 0;
    /* A tagged fire trap can animate up to two walls. */
    if ((int)tag != -1) {
        sTrap[trap].wall2 = sTrap[trap].wall1 = -1;
        sect = &sector[sprite[nSprite].sectnum];
        wallnum = sect->wallptr;
        for (i = 0; i < sect->wallnum; i++, wallnum++) {
            if (wall[wallnum].hitag == tag) {
                if ((int)sTrap[trap].wall1 != -1) {
                    sTrap[trap].wall2 = wallnum;
                    sTrap[trap].pic2 = wall[wallnum].picnum;
                    break;
                }
                sTrap[trap].wall1 = wallnum;
                sTrap[trap].pic1 = wall[wallnum].picnum;
            }
        }
    }
    return trap | 0x1f0000;
}
#endif

void BuildArrow(short nSprite, short speed) {
    BuildTrap(nSprite, 0, -1, speed);
}

void BuildFireBall(short nSprite, short tag, short speed) {
    BuildTrap(nSprite, 1, tag, speed);
}

#ifndef RELEASE_SEPT
void ExplodeScreen(short nSprite) {
    int i;
    sprite[nSprite].z -= GetSpriteHeight(nSprite) / 2;
    for (i = 0; i < 30; i++) {
        BuildSpark(nSprite, 0);
    }
    sprite[nSprite].cstat = (short)0x8000;
    PlayFX2(StaticSound[78], nSprite);
}
#endif

int SectIsMoving(short nSect) {
    int i;
    for (i = 0; i < nMoveSects; i++) {
        if (sMoveSect[i].sector == nSect) {
            return 1;
        }
    }
    return 0;
}

void BuildDrip(short nSprite) {
    Drip *drip;
    if ((int)nDrips >= 50) bail2dos("Too many drips!\n");
    drip = &sDrip[nDrips++];
    drip->delay = RandomSize(8) + 90;
    drip->sprite = nSprite;
    sprite[nSprite].cstat = (short)0x8000;
}

short FindTrail(short id) {
    int i;
    for (i = 0; i < nTrails; i++) {
        if (sTrail[i].id == id) return i;
    }
    {
        short index = nTrails;
        sTrail[index].id = id;
        sTrail[index].first = -1;
        nTrails++;
        return index;
    }
}

void AddMovingSector(short nSector, short tag, short id, short flags) {
    short trail;
    MoveSect *move;
    if ((int)nMoveSects >= 50) bail2dos("Too many moving sectors\n");
    CreatePushBlock(nSector);
    trail = FindTrail(id);
    sMoveDir[nMoveSects] = 1;
    move = &sMoveSect[nMoveSects++];
    move->trail = trail;
    move->point = -1;
    move->target = -1;
    move->flags = flags;
    move->speed = tag / 1000 + 1;
    move->sector = nSector;
    if ((int)(short)(flags & 8)) {
        move->channel = AllocChannel((short)(id % 1000));
    } else {
        move->channel = -1;
    }
    sector[nSector].floorstat |= 0x40;
}
