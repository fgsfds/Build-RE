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

extern SectorBob sBob[];
extern short sBobID[];
extern unsigned short SectFlag[];
extern Trap sTrap[];
extern short nTrapInterval[];
extern int BuildBullet(int spr, int type, int x, int y, int z,
                       int angle, int target, int damage);
#ifdef RELEASE_SEPT
extern int printf(const char *fmt, ...);
#endif

/* Preserve the EAX array index after GrabTimeSlot. */
extern int trapIndex(int);
#pragma aux trapIndex = "" parm nomemory [eax] value [eax] modify exact nomemory [];

#ifdef RELEASE_SEPT
int BuildTrap(short nSprite, short fire, short tag, short speed) {
#else
/* Retail keeps the incoming speed in its own stack slot. */
int BuildTrap(short nSprite, short fire, short tag, volatile short speed) {
#endif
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

/* BuildBullet returns a packed value. Preserve the DOS field addresses
 * even when its low word is -1. In that case they precede sprite[0]. */
#define SHOT_ANGLE(i) (*(short *)((unsigned long)&sprite[0].ang + \
                                 (unsigned long)(i) * sizeof(spritetype)))
#define SHOT_CLIP(i) (*(unsigned char *)((unsigned long)&sprite[0].clipdist + \
                                        (unsigned long)(i) * sizeof(spritetype)))

void FuncTrap(int msg, int damage, short run) {
    short index = RunData[run].nVal;
    Trap *trap = &sTrap[index];
    short spr = trap->sprite;
    short type, shot;

    switch (msg & 0x7f0000) {
    case 0x20000:
        if (trap->timer < 0) break;
        trap->timer--;
        if ((int)trap->timer > 10) break;
        type = trap->type;
        if (!trap->timer) {
            trap->timer = nTrapInterval[index];
            if ((int)type == 14) {
                if ((int)trap->wall1 > -1) wall[trap->wall1].picnum = trap->pic1;
                if ((int)trap->wall2 > -1) wall[trap->wall2].picnum = trap->pic2;
            }
        } else if ((int)trap->timer == 5) {
            shot = BuildBullet(spr, type, 0, 0, 0, sprite[spr].ang, 0, 1);
            if ((int)type == 15) {
                SHOT_ANGLE(shot) = (SHOT_ANGLE(shot) - 512) & 0x7ff;
                D3PlayFX(StaticSound[32], spr);
            } else {
                SHOT_CLIP(shot) = 50;
                if ((int)trap->wall1 > -1) wall[trap->wall1].picnum = trap->pic1 + 1;
                if ((int)trap->wall2 > -1) wall[trap->wall2].picnum = trap->pic2 + 1;
                D3PlayFX(StaticSound[36], spr);
            }
        }
        break;
    case 0x10000:
        if (channel[(short)(msg & 0x3fff)].value > 0) {
            trap->timer = 12;
        } else {
            trap->timer = -1;
        }
        break;
    case 0x30000:
    case 0x80000:
    case 0x90000:
    case 0xa0000:
        break;
    default:
#ifdef RELEASE_SEPT
        printf("unknown msg %d for trap\n", msg & 0x7f0000);
#else
        DebugOut("unknown msg %d for trap\n", msg & 0x7f0000);
#endif
        break;
    }
}

#undef SHOT_ANGLE
#undef SHOT_CLIP

void BuildArrow(short nSprite, short speed) {
    BuildTrap(nSprite, 0, -1, (int)speed);
}

void BuildFireBall(short nSprite, short tag, short speed) {
    BuildTrap(nSprite, 1, tag, (int)speed);
}

#ifndef RELEASE_SEPT
extern short sintable[2048];
extern int movesprite(short spr, int dx, int dy, int dz, int ceiling, int floor, int mask);

/* The DOS build reads the source index from EDX for the Z copy and
 * keeps the result in ESI across the two exits. */
extern int sparkSource(int);
#pragma aux sparkSource = "" parm nomemory [edx] value [edx] modify exact nomemory [];
extern int sparkResult(int);
#pragma aux sparkResult = "" parm nomemory [esi] value [esi] modify exact nomemory [];

int BuildSpark(short source, short type) {
    short spr, angle;
    int index;
    int result;

    spr = insertsprite(sprite[source].sectnum, 0);
    if (spr < 0) {
        result = -1;
        goto done;
    }
    if ((int)spr >= 4096) {
        __assert(0, "spr<MAXSPRITES", "object.c", 2079);
    }
    sprite[spr].x = sprite[source].x;
    sprite[spr].y = sprite[source].y;
    sprite[spr].cstat = 0;
    sprite[spr].shade = -127;
    sprite[spr].pal = 1;
    sprite[spr].xrepeat = 50;
    sprite[spr].yrepeat = 50;
    sprite[spr].xoffset = 0;
    sprite[spr].yoffset = 0;
    if ((int)type < 2) {
        angle = sprite[source].ang + 256 - RandomSize(9);
        if (type == 0) {
            sprite[spr].xvel = sintable[(angle + 512) & 0x7ff] >> 6;
            sprite[spr].yvel = sintable[angle & 0x7ff] >> 6;
        } else {
            index = angle & 0x7ff;
            sprite[spr].xvel = sintable[(angle + 512) & 0x7ff] >> 5;
            sprite[spr].yvel = sintable[index] >> 5;
        }
        sprite[spr].zvel = -(RandomSize(4) << 7);
        sprite[spr].picnum = 985 + type;
    } else {
        nSmokeSparks++;
        sprite[spr].picnum = 3605;
        if ((int)type == 3) {
            sprite[spr].xrepeat = sprite[spr].yrepeat = 120;
        } else {
            sprite[spr].xrepeat = sprite[spr].yrepeat = sprite[source].xrepeat + 15;
        }
    }
    sprite[spr].z = sprite[sparkSource(source)].z;
    sprite[spr].lotag = HeadRun() + 1;
    sprite[spr].clipdist = 1;
    sprite[spr].hitag = 0;
    GrabTimeSlot(3);
    sprite[spr].extra = -1;
    sprite[spr].owner = AddRunRec(sprite[spr].lotag - 1, spr | 0x260000);
    sprite[spr].hitag = AddRunRec(NewRun, spr | 0x260000);
    result = spr;
done:
    return sparkResult(result);
}

void FuncSpark(int msg, int damage, short run) {
    short spr = RunData[run].nVal;

    if (spr < 0 || (int)spr >= 4096) {
        __assert(0, "spr>=0 && spr<MAXSPRITES", "object.c", 2153);
    }
    switch (msg & 0x7f0000) {
    case 0x20000:
        sprite[spr].shade += 3;
        sprite[spr].xrepeat -= 2;
        if ((int)sprite[spr].xrepeat < 4 || (int)sprite[spr].shade > 100) goto remove;
        sprite[spr].yrepeat -= 2;
        if ((int)sprite[spr].picnum == 986 && (int)(unsigned char)(sprite[spr].xrepeat & 2)) {
            BuildSpark(spr, 2);
        }
        /* Picture 3000 skips motion but does not count as smoke on removal. */
        if ((int)sprite[spr].picnum >= 3000) break;
        sprite[spr].zvel += 128;
        if (!movesprite(spr, sprite[spr].xvel * 4096, sprite[spr].yvel * 4096,
                        sprite[spr].zvel, 2560, -2560, 1)) break;
        if (sprite[spr].zvel <= 0) break;
    remove:
        sprite[spr].xvel = sprite[spr].yvel = sprite[spr].zvel = 0;
        if ((int)sprite[spr].picnum > 3000) nSmokeSparks--;
        DoSubRunRec(sprite[spr].owner);
        FreeRun(sprite[spr].lotag - 1);
        SubRunRec(sprite[spr].hitag);
        mydeletesprite(spr);
        break;
    case 0x10000:
    case 0x30000:
        break;
    }
}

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

/* Keep the running bob index in EDX through the phase store. */
extern int bobIndex(int);
#pragma aux bobIndex = "" parm nomemory [edx] value [edx] modify exact nomemory [];

void AddSectorBob(short sect, short id, short ceiling) {
    if ((int)nBobs >= 200) bail2dos("Too many bobs!\n");
    sBob[nBobs].ceiling = ceiling;
    if (ceiling) sBob[nBobs].z = sector[sect].ceilingz;
    else sBob[nBobs].z = sector[sect].floorz;
    sBob[nBobs].phase = (unsigned)id << 4;
    sBobID[bobIndex(nBobs)] = id;
    sBob[nBobs++].sector = sect;
    SectFlag[sect] |= 0x1000;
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
