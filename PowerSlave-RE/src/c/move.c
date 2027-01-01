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

/* Movement and sprite pools adapted from PCExhumed move.cpp
 * (NBlood 6f382f3) for the DOS sprite layout, ABI and September release.
 * See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "anims.h"
#include "trigdat.h"
#include "buildaux.h"
#include "player.h"

extern long cansee(long x1, long y1, long z1, short sect1,
                   long x2, long y2, long z2, short sect2);
extern short nTotalPlayers;
extern int nQuake[];

extern short nFreeze;
extern short levelnum;
extern int lCountDown;
extern short nDronePitch;
extern int lFinaleStart;
extern int totalclock;
extern int localclock;
extern int movefifoend;
extern int movefifopos;
extern short tilesizy[];
extern short SectFlag[];
extern short SectDamage[];
extern short sintable[2048];
extern short nPushBlocks;
extern short nCurChunkNum;
extern short nChunkSprite[];
extern short nBodyGunSprite[];
extern short nBodySprite[];
extern short nCurBodyNum;
extern short nCurBodyGunNum;
extern short nBodyTotal;
extern short nChunkTotal;

extern void *memset(void *dst, int c, unsigned int n);

extern void UndoFlashes(void);
extern void DoLights(void);
extern void DoSpiritHead(void);
extern void ExecObjects(void);
extern void CleanRunRecs(void);
extern void MoveStatus(void);
extern void DoBubbleMachines(void);
extern void DoDrips(void);
extern void DoMovingSects(void);
extern void DoRegenerates(void);
extern void DoFinale(void);
extern void BendAmbientSound(void);
extern int movesprite(short nSprite, int dx, int dy, int dz, int flordist, int cliptype, int clipmask);
extern int ksqrt(int n);
extern void MonoOut(const char *fmt, ...);
extern void mychangespritesect(short nSprite, short nSector);
extern short NearSector[];
extern short NearCount;
extern int SectAbove[];
extern int NearFar[];
extern int clipinsidebox(int x, int y, short wallnum, int walldist);

int lsqrt(int v1) {
    int result = 0;
    int v2 = v1 - 0x40000000;

    if (v2 >= 0) {
        result = 32768;
        v1 = v2;
    }
    if (v1 - ((result << 15) + 0x10000000) >= 0) {
        v1 -= (result << 15) + 0x10000000;
        result += 16384;
    }
    if (v1 - ((result << 14) + 0x4000000) >= 0) {
        v1 -= (result << 14) + 0x4000000;
        result += 8192;
    }
    if (v1 - ((result << 13) + 0x1000000) >= 0) {
        v1 -= (result << 13) + 0x1000000;
        result += 4096;
    }
    if (v1 - ((result << 12) + 0x400000) >= 0) {
        v1 -= (result << 12) + 0x400000;
        result += 2048;
    }
    if (v1 - ((result << 11) + 0x100000) >= 0) {
        v1 -= (result << 11) + 0x100000;
        result += 1024;
    }
    if (v1 - ((result << 10) + 0x40000) >= 0) {
        v1 -= (result << 10) + 0x40000;
        result += 512;
    }
    if (v1 - ((result << 9) + 0x10000) >= 0) {
        v1 -= (result << 9) + 0x10000;
        result += 256;
    }
    if (v1 - ((result << 8) + 0x4000) >= 0) {
        v1 -= (result << 8) + 0x4000;
        result += 128;
    }
    if (v1 - ((result << 7) + 4096) >= 0) {
        v1 -= (result << 7) + 4096;
        result += 64;
    }
    if (v1 - ((result << 6) + 1024) >= 0) {
        v1 -= (result << 6) + 1024;
        result += 32;
    }
    if (v1 - (32 * result + 256) >= 0) {
        v1 -= 32 * result + 256;
        result += 16;
    }
    if (v1 - (16 * result + 64) >= 0) {
        v1 -= 16 * result + 64;
        result += 8;
    }
    if (v1 - (8 * result + 16) >= 0) {
        v1 -= 8 * result + 16;
        result += 4;
    }
    if (v1 - (4 * result + 4) >= 0) {
        v1 -= 4 * result + 4;
        result += 2;
    }
    if (v1 - (2 * result + 1) >= 0) {
        result += 1;
    }
    return result;
}

int MoveThings(void) {
    UndoFlashes();
    DoLights();

    if (!nFreeze) {
        ExecObjects();
        CleanRunRecs();
    } else if ((int)nFreeze == 1 || (int)nFreeze == 2) {
        DoSpiritHead();
    }

    MoveStatus();
    DoBubbleMachines();
    DoDrips();
    DoMovingSects();
    DoRegenerates();

    /* The September version ends the tick before the finale logic. */
#ifndef RELEASE_SEPT
    if ((int)levelnum == 20) {
        DoFinale();
        if (lCountDown < 1800 && (int)nDronePitch < 2400 && !lFinaleStart) {
            nDronePitch += 64;
            BendAmbientSound();
        }
    }
#endif
    return 0;
}

void ResetMoveFifo(void) {
    localclock = totalclock;
    movefifoend = 0;
    movefifopos = 0;
}

#ifdef __WATCOMC__
/* Keep Y in EDI while the two endpoints are sorted. */
extern int wallY(int);
#pragma aux wallY = "" parm nomemory [edi] value [edi] modify exact nomemory [];
#else
#define wallY(x) (x)
#endif

short clipwall(int x, int y, short nWall, int walldist) {
    int half = walldist / 2;
    int x1, x2, y1, y2, tmp, inside;

    y = wallY(y);
    x1 = wall[nWall].x;
    y1 = wall[nWall].y;
    x2 = wall[wall[nWall].point2].x;
    y2 = wall[wall[nWall].point2].y;

    if (x1 > x2) {
        tmp = x1;
        x1 = x2;
        x2 = tmp;
    }
    if (y1 > y2) {
        tmp = y1;
        y1 = y2;
        y2 = tmp;
    }

    inside = x1 <= (int)((unsigned)x + half) && (int)((unsigned)x - half) <= x2 &&
             (int)((unsigned)y + half) >= y1 && (int)((unsigned)y - half) <= y2;
    return inside != 0;
}

extern int SectBelow[], SectDepth[];
extern int lohit;
extern short overridesect, bTouchFloor;


/* EAX holds the sector number for the depth and damage lookups. */
#ifdef __WATCOMC__
extern int sectorIndex(int);
#pragma aux sectorIndex = "" parm nomemory [eax] value [eax] modify exact nomemory [];
#else
#define sectorIndex(v) (v)
#endif


int BelowNear(short spr) {
    spritetype *s = &sprite[spr];
    short sect = s->sectnum;
    int z = s->z;
    int hit, floor;

    if ((lohit & 0xc000) == 0xc000) {
        hit = 0xc000;
        floor = sprite[lohit & 0x3fff].z;
    } else {
        int local = sectorIndex(sect);
        floor = (int)((unsigned)sector[sect].floorz + SectDepth[local]);
        hit = 0x20000;
        /* BuildNear seeds and appends only valid sectors. Each traversal
         * visits the first sector before it reaches a negative link. */
        if (NearCount > 0) {
            short i, bottom, next;
            for (i = 0; i < NearCount; i++) {
                int height, diff;
                next = NearSector[i];
                while (next >= 0) {
                    bottom = next;
                    next = SectBelow[next];
                }
                height = (int)((unsigned)sector[bottom].floorz + SectDepth[bottom]);
                diff = (int)((unsigned)height - z);
                if (diff < 0 && diff >= -5120) {
                    floor = height;
                    sect = bottom;
                }
            }
        }
    }
    if (floor < s->z) {
        s->z = floor;
        overridesect = sect;
        s->zvel = 0;
        bTouchFloor = 1;
    } else {
        hit = 0;
    }
    return hit;
}

int AboveNear(short spr) {
    int z = sprite[spr].z;
    int ceiling = sector[sprite[spr].sectnum].ceilingz;
    short i, sect, top;

    /* BuildNear puts valid sector indices into NearSector. Each chain
     * visits at least that sector before its negative SectAbove link. */
    if (NearCount > 0) {
        for (i = 0; i < NearCount; i++) {
            sect = NearSector[i];
            while (sect >= 0) {
                top = sect;
                sect = SectAbove[sect];
            }
            if (NearFar[i] < 2040 && z >= sector[top].ceilingz &&
                ceiling < sector[top].ceilingz) {
                ceiling = sector[top].ceilingz;
            }
        }
    }
    return ceiling;
}

#ifdef __WATCOMC__
/* EDX holds the sprite base, then the selected sprite through the tile lookup. */
extern spritetype *heightBase(spritetype *);
#pragma aux heightBase = "" parm nomemory [edx] value [edx] modify exact nomemory [];
#else
#define heightBase(s) (s)
#endif

int GetSpriteHeight(int nSprite) {
    spritetype *pSprite = heightBase(sprite) + nSprite;
    return tilesizy[pSprite->picnum] * heightBase(pSprite)->yrepeat * 4;
}

int Gravity(short nSprite) {
    spritetype *spr = &sprite[nSprite];
    unsigned short underwater = SectFlag[spr->sectnum] & 0x2000;

    if ((int)underwater) {
        /* A submerged player slows to rest. Other sprites still sink. */
        if ((int)spr->statnum == 100) {
            if (spr->zvel > 0) {
                spr->zvel -= 64;
                if (spr->zvel < 0) spr->zvel = 0;
            } else if (spr->zvel < 0) {
                spr->zvel += 64;
                if (spr->zvel > 0) spr->zvel = 0;
            }
        } else if ((int)spr->zvel > 1024) {
            spr->zvel -= 64;
        } else if ((int)spr->zvel < 2048) {
            spr->zvel += 512;
        }
    } else {
        spr->zvel += 512;
        if ((int)spr->zvel > 16384) spr->zvel = 16384;
    }
    return 0;
}

int MoveCreature(short nSprite) {
    return movesprite(nSprite, sprite[nSprite].xvel * 256, sprite[nSprite].yvel * 256,
                      sprite[nSprite].zvel, 15360, -5120, 0);
}

/* Keep the original sector in DX while restoring the three coordinates. */
#ifdef __WATCOMC__
extern short restoreSector(short);
#pragma aux restoreSector = "" parm nomemory [dx] value [dx] modify exact nomemory [];
#else
#define restoreSector(v) (v)
#endif

int MoveCreatureWithCaution(short spr) {
    int x = sprite[spr].x;
    int y = sprite[spr].y;
    int z;

    z = sprite[spr].z;
    {
        short old = sprite[spr].sectnum;
        int result = MoveCreature(spr);
        short next = sprite[spr].sectnum;

        if (next != old &&
            (klabs((int)((unsigned)sector[old].floorz - sector[next].floorz)) > 15360 ||
             (int)(unsigned short)(SectFlag[next] & 0x2000) ||
             (SectBelow[next] > -1 && SectFlag[SectBelow[next]]) ||
             SectDamage[sectorIndex(next)])) {
            old = restoreSector(old);
            sprite[spr].x = x;
            sprite[spr].y = y;
            sprite[spr].z = z;
            mychangespritesect(spr, old);
            sprite[spr].ang += 256;
            sprite[spr].ang &= 2047;
            sprite[spr].xvel = sintable[(sprite[spr].ang + 512) & 2047] >> 2;
            sprite[spr].yvel = sintable[sprite[spr].ang & 2047] >> 2;
            result = 0;
        }
        return result;
    }
}

short GetAngleToSprite(short nSprite1, short nSprite2) {
    spritetype *pSprite1, *pSprite2;
    int dx, dy;

    if (nSprite1 < 0 || nSprite2 < 0)
        return -1;
    pSprite1 = &sprite[nSprite1];
    pSprite2 = &sprite[nSprite2];
    dx = pSprite2->x - pSprite1->x;
    dy = pSprite2->y - pSprite1->y;
    return GetMyAngle(dx, dy);
}

short GetUpAngle(short from, int fromZ, short to, int toZ) {
    /* The coordinate differences and squared distance wrap at 32 bits. */
    unsigned dx = (unsigned)sprite[to].x - sprite[from].x;
    unsigned dy = (unsigned)sprite[to].y - sprite[from].y;
    int dz = (int)((unsigned)sprite[to].z + toZ - ((unsigned)sprite[from].z + fromZ));
    int distance = lsqrt((int)(dx * dx + dy * dy));
    int pitch = -(dz >> 4) - (dz >> 8);

    return GetMyAngle(distance, pitch);
}

void InitPushBlocks(void) {
    nPushBlocks = 0;
}

short GrabPushBlock(void) {
    if ((int)nPushBlocks >= 100) {
        return -1;
    }
    return nPushBlocks++;
}

#ifndef RELEASE_SEPT
#ifdef __WATCOMC__
/* Preserve Y in EBX while loading the X output pointer from the stack. */
extern int keepCenterY(int);
#pragma aux keepCenterY = "" parm nomemory [ebx] value [ebx] modify exact nomemory [];
#else
#define keepCenterY(val) (val)
#endif

/* The original averages wall vertices. Sectors must contain at least one wall. */
void FindSectorCenter(short sect, int *x, int *y) {
    int sumY = 0, sumX = 0;
    sectortype *s = &sector[sect];
    short first = s->wallptr;
    short count = s->wallnum;
    walltype *w = &wall[first];
    int i, averageX;

    for (i = 0; i < (int)count; i++, w++) {
        sumX = (int)((unsigned)sumX + w->x);
        sumY = (int)((unsigned)sumY + w->y);
    }
    averageX = sumX / count;
    sumY /= count;
    *x = averageX;
    *y = keepCenterY(sumY);
}
#endif

enum { BODY_SLOTS = 50, CHUNK_SLOTS = 75 };

void InitChunks(void) {
    nCurChunkNum = 0;
    memset(nChunkSprite, 0xff, CHUNK_SLOTS * sizeof(short));
    memset(nBodyGunSprite, 0xff, BODY_SLOTS * sizeof(short));
    memset(nBodySprite, 0xff, BODY_SLOTS * sizeof(short));
    nCurBodyNum = 0;
    nCurBodyGunNum = 0;
    nBodyTotal = 0;
    nChunkTotal = 0;
}

/* September repeatedly uses slot zero. Retail also retires the animation
 * on reuse. Its lotag sentinel is signed like owner, unlike a run number. */
short GrabBodyGunSprite(void) {
    short nSprite = nBodyGunSprite[nCurBodyGunNum];

    if (nSprite == -1) {
        nSprite = nBodyGunSprite[nCurBodyGunNum] = insertsprite(0, 899);
#ifndef RELEASE_SEPT
        *(short *)&sprite[nSprite].lotag = -1;
        sprite[nSprite].owner = -1;
    } else {
        if ((int)sprite[nSprite].owner != -1)
            DestroyAnim(sprite[nSprite].owner);
        sprite[nSprite].owner = -1;
        *(short *)&sprite[nSprite].lotag = -1;
#endif
    }
#ifdef RELEASE_SEPT
    if ((int)++nCurBodyGunNum >= 1)
#else
    if ((int)++nCurBodyGunNum >= BODY_SLOTS)
#endif
        nCurBodyGunNum = 0;
    sprite[nSprite].cstat = 0;
    return nSprite;
}

short GrabBody(void) {
    short nSprite;

    do {
        nSprite = nBodySprite[nCurBodyNum];
        if (nSprite == -1) {
            nSprite = nBodySprite[nCurBodyNum] = insertsprite(0, 899);
            sprite[nSprite].cstat = -32768;
        }
        if ((int)++nCurBodyNum >= BODY_SLOTS)
            nCurBodyNum = 0;
    } while ((int)(short)(sprite[nSprite].cstat & 0x101));

    if ((int)nBodyTotal < BODY_SLOTS)
        ++nBodyTotal;
    sprite[nSprite].cstat = 0;
    return nSprite;
}

short GrabChunkSprite(void) {
    short nSprite = nChunkSprite[nCurChunkNum];

    if (nSprite == -1) {
        nSprite = nChunkSprite[nCurChunkNum] = insertsprite(0, 899);
    } else if (sprite[nSprite].statnum) {
        MonoOut("too many chunks being used at once!\n");
        return -1;
    }

    changespritestat(nSprite, 899);
    if ((int)++nCurChunkNum >= CHUNK_SLOTS)
        nCurChunkNum = 0;
    if ((int)nChunkTotal < CHUNK_SLOTS)
        ++nChunkTotal;
    sprite[nSprite].cstat = 0x80;
    return nSprite;
}

int BuildCreatureChunk(short nSource, short nPic) {
    /* Declaration order selects which short Watcom keeps on the stack. */
#ifdef RELEASE_SEPT
    short nSprite, fast;
#else
    short fast, nSprite;
#endif
    spritetype *chunk;
    spritetype *source;

    nSprite = GrabChunkSprite();
    if (nSprite == -1)
        return -1;
    chunk = &sprite[nSprite];
    /* Bit 14 requests the faster trajectory. */
    if ((int)(short)(nSource & 0x4000)) {
        nSource &= 0x3fff;
        fast = 1;
    } else {
        fast = 0;
    }
    source = &sprite[nSource];
    chunk->x = source->x;
    chunk->y = source->y;
    chunk->z = source->z;
    mychangespritesect(nSprite, source->sectnum);
    chunk->cstat = 0x80;
    chunk->shade = -12;
    chunk->pal = 0;
    chunk->xvel = (RandomSize(5) - 16) * 128;
    chunk->yvel = (RandomSize(5) - 16) * 128;
    chunk->zvel = -(RandomSize(8) + 512) * 8;
    if (fast) {
        chunk->xvel *= 4;
        chunk->yvel *= 4;
        chunk->zvel *= 2;
    }
    chunk->xrepeat = 64;
    chunk->yrepeat = 64;
    chunk->xoffset = 0;
    chunk->yoffset = 0;
    chunk->picnum = nPic;
    chunk->lotag = HeadRun() + 1;
    chunk->clipdist = 40;
    GrabTimeSlot(3);
    chunk->extra = -1;
    chunk->owner = AddRunRec(chunk->lotag - 1, nSprite | 0xd0000);
    chunk->hitag = AddRunRec(NewRun, nSprite | 0xd0000);
    return nSprite | 0xd0000;
}

int PlotCourseToXY(short nSprite, int x, int y) {
    spritetype *pSprite;
    int dx, dy;
    if (nSprite < 0) {
        return -1;
    }
    pSprite = &sprite[nSprite];
    dx = x - pSprite->x;
    dy = y - pSprite->y;
    pSprite->ang = (short)GetMyAngle(dx, dy);
    return ksqrt((unsigned)dx * dx + (unsigned)dy * dy);
}

int PlotCourseToSprite(short nSprite1, short nSprite2) {
    spritetype *pSprite1, *pSprite2;
    int dx, dy;
    if (nSprite1 < 0 || nSprite2 < 0) {
        return -1;
    }
    pSprite1 = &sprite[nSprite1];
    pSprite2 = &sprite[nSprite2];
    dx = pSprite2->x - pSprite1->x;
    dy = pSprite2->y - pSprite1->y;
    pSprite1->ang = (short)GetMyAngle(dx, dy);
    return ksqrt((unsigned)dx * dx + (unsigned)dy * dy);
}

short GetWallNormal(short nWall) {
    short nWall2;
    nWall &= 0x1fff;
    nWall2 = wall[nWall].point2;
    return (GetMyAngle(wall[nWall2].x - wall[nWall].x, wall[nWall2].y - wall[nWall].y) + 512) & 2047;
}

void BuildNear(int x, int y, int walldist, short nSector) {
    short i, nWall, nCount, nNextSect, j;

    NearSector[0] = nSector;
    NearCount = 0;
    i = 0;
    NearCount = 1;
    while (i < NearCount) {
        nWall = sector[NearSector[i]].wallptr;
        nCount = sector[NearSector[i]].wallnum;
        while (--nCount >= 0) {
            nNextSect = wall[nWall].nextsector;
            if (nNextSect >= 0) {
                for (j = 0; j < NearCount; j++) {
                    if (NearSector[j] == nNextSect) {
                        break;
                    }
                }
                if (j >= NearCount) {
                    if (clipinsidebox(x, y, nWall, walldist)) {
                        NearSector[NearCount++] = wall[nWall].nextsector;
                    }
                }
            }
            nWall++;
        }
        i++;
    }
}

short UpdateEnemy(short *enemy) {
    short cstat;
    if (*enemy < 0) return *enemy;
    cstat = sprite[*enemy].cstat & 0x101;
    if ((int)cstat == 0) *enemy = -1;
    return *enemy;
}

short FindPlayer(short spr, int range) {
    /* Keep the eye coordinates together in cansee's stack push order. */
    struct { long z, y, x; } eye;
    int i, target, dx, dy;
    short turn, sect;
    spritetype *player;

    /* A negative index requests the same search without turning. */
    turn = spr >= 0;
    spr = klabs(spr);
    if (range < 0)
        range = 100;
    range = (int)((unsigned)range << 8);
    eye.x = sprite[spr].x;
    eye.y = sprite[spr].y;
    eye.z = (long)((unsigned)sprite[spr].z - GetSpriteHeight(spr));
    sect = sprite[spr].sectnum;

    for (i = 0; i < nTotalPlayers; i++) {
        target = PlayerList[i].nSprite;
        player = &sprite[target];

        if (!(int)(short)(player->cstat & 0x101) || ((int)player->cstat & ~0x7fff))
            continue;

        dx = (int)((unsigned)player->x - eye.x);
        dy = (int)((unsigned)player->y - eye.y);
        if (klabs(dx) < range && klabs(dy) < range &&
            (short)cansee(player->x, player->y, (long)((unsigned)player->z - 7680),
                          player->sectnum, eye.x, eye.y, eye.z, sect)) {
            if (turn)
                PlotCourseToSprite(spr, target);
            return target;
        }
    }
    return -1;
}

void SetQuake(short spr, int strength) {
    int x, i, y, impact;

    x = sprite[spr].x;
    y = sprite[spr].y;
    impact = (int)((unsigned)strength << 8);
    for (i = 0; i < nTotalPlayers; i++) {
        short player = PlayerList[i].nSprite;
        int dx = (int)((unsigned)sprite[player].x - x) >> 8;
        int dy = (int)((unsigned)sprite[player].y - y) >> 8;
        int distance = ksqrt((unsigned)dx * dx + (unsigned)dy * dy);
        int power = impact;

        /* At the source the original skips both attenuation and clamping. */
        if (distance) {
            power /= distance;
            if (power < 256)
                power = 0;
            else if (power > 3840)
                power = 3840;
        }
        if (power > nQuake[i])
            nQuake[i] = power;
    }
}
