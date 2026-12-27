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

/* Grenade behavior adapted from PCExhumed grenade.cpp (NBlood 6f382f3).
 * See licenses/GPL-2.0.txt. DOS uses a 32-byte record, a separate player
 * lookup and a run record for each of the sprite and the game clock. */
#include "build95.h"
#include "sound.h"
#include "player.h"
#include "sequence.h"
#ifdef RELEASE_SEPT
#include <stdio.h>
#endif

#define MAX_GRENADES 50

typedef struct {
    short frameStep;
    short frame;
    short nSprite;
    short spriteRun;
    short tickRun;
    short sequence;
    short exploding;
    short fuse;
    int speed;
    int x;
    int y;
    int reserved;
} GrenadeRec;

typedef char GrenadeSize[sizeof(GrenadeRec) == 32 ? 1 : -1];

extern int nGrenadeCount;
extern GrenadeRec GrenadeList[MAX_GRENADES];
extern short GrenadeFree[MAX_GRENADES];
extern int nGrenadesFree;
extern short nGrenadePlayer[MAX_GRENADES];

extern short sintable[];

extern int movesprite(short nSprite, int dx, int dy, int dz, int ceil, int floor, int mask);
extern short GetWallNormal(short nWall);

extern void ExplodeGrenade(short nGrenade);

extern short SectDamage[];
extern int totalmoves;
extern short nRadialSpr;
extern int RandomByte(void);
extern int Gravity(short nSprite);
extern void SelectNewWeapon(short nPlayer);
extern int CheckRadialDamage(short nSprite);

void InitGrenades(void) {
    short i;
    nGrenadeCount = 0;
    for (i = 0; (int)i < MAX_GRENADES; i++) {
        GrenadeFree[i] = i;
    }
    nGrenadesFree = i;
}

short GrabGrenade(void) {
    nGrenadesFree--;
    return GrenadeFree[nGrenadesFree];
}

void DestroyGrenade(short nGrenade) {
    DoSubRunRec(GrenadeList[nGrenade].spriteRun);
    SubRunRec(GrenadeList[nGrenade].tickRun);
    DoSubRunRec((short)sprite[GrenadeList[nGrenade].nSprite].lotag - 1);
    mydeletesprite(GrenadeList[nGrenade].nSprite);
    GrenadeFree[nGrenadesFree++] = nGrenade;
}

void BounceGrenade(short nGrenade, short nAngle) {
    GrenadeList[nGrenade].speed >>= 1;
    GrenadeList[nGrenade].x = (sintable[(nAngle + 512) & 0x7ff] >> 5) * GrenadeList[nGrenade].speed;
    GrenadeList[nGrenade].y = (sintable[nAngle & 0x7ff] >> 5) * GrenadeList[nGrenade].speed;
    D3PlayFX(StaticSound[3], GrenadeList[nGrenade].nSprite);
}

/* Empty identities preserve Watcom's AX tile result and the registers
 * for the two choices when a held grenade expires. */
short tile_number(short);
#pragma aux tile_number = "" parm nomemory [ax] value [ax] modify exact [];
int trigger_state(int);
#pragma aux trigger_state = "" parm nomemory [esi] value [esi] modify exact [];
int weapon_slot(int);
#pragma aux weapon_slot = "" parm nomemory [ebx] value [ebx] modify exact [];

void FuncGrenade(int message, int damage, short nRun) {
    int nGrenade = RunData[nRun].value & 0xffff;
    short nSprite, nSeq;

    if (nGrenade < 0 || nGrenade >= MAX_GRENADES) {
        __assert(0, "nGrenade>=0 && nGrenade<MAX_GRENADES", "grenade.c", 330);
    }
    nSprite = GrenadeList[nGrenade].nSprite;
    if (GrenadeList[nGrenade].exploding) {
        nSeq = SeqOffsets[34];
    } else {
        nSeq = SeqOffsets[33] + GrenadeList[nGrenade].sequence;
    }

    switch (message & 0x7f0000) {
    case 0x20000: { /* Game tick */
        int frame;
        int oldVel;
        int hit;
        short nAngle;
        short seqFrame = GrenadeList[nGrenade].frame >> 8;
        MoveSequence(nSprite, nSeq, seqFrame);
        sprite[nSprite].picnum = tile_number(GetSeqPicnum2(nSeq, seqFrame));
        if (--GrenadeList[nGrenade].fuse == 0) {
            short nPlayer = nGrenadePlayer[nGrenade];
            if (GrenadeList[nGrenade].speed < 0) {
                PlayerList[nPlayer].nWeaponState = 0;
                PlayerList[nPlayer].nWeaponFrame = 0;
                if (PlayerList[nPlayer].nAmmo[4]) {
                    PlayerList[nPlayer].bIsFiring = trigger_state(0);
                } else {
                    SelectNewWeapon(nPlayer);
                    PlayerList[nPlayer].nCurrentWeapon = PlayerList[nPlayer].nNewWeapon;
                    PlayerList[nPlayer].nNewWeapon = weapon_slot(-1);
                }
            }
            ExplodeGrenade(nGrenade);
            return;
        }
        if (GrenadeList[nGrenade].speed < 0) {
            return;
        }

        frame = (GrenadeList[nGrenade].frame += GrenadeList[nGrenade].frameStep) >> 8;
        if (frame < 0) {
            GrenadeList[nGrenade].frame += SeqSize[nSeq] << 8;
        } else if (frame >= SeqSize[nSeq]) {
            if (GrenadeList[nGrenade].exploding) {
                DestroyGrenade(nGrenade);
                return;
            }
            GrenadeList[nGrenade].frame = 0;
        }
        if (GrenadeList[nGrenade].exploding) {
            return;
        }

        oldVel = sprite[nSprite].zvel;
        Gravity(nSprite);
        hit = movesprite(nSprite, GrenadeList[nGrenade].x, GrenadeList[nGrenade].y,
                         sprite[nSprite].zvel, (signed char)sprite[nSprite].clipdist >> 1,
                         (signed char)sprite[nSprite].clipdist >> 1, 1);
        if (!hit) {
            return;
        }
        if (hit & 0x20000) { /* Floor contact */
            if (oldVel) {
                short sectorDamage = SectDamage[sprite[nSprite].sectnum];
                if (sectorDamage > 0) {
                    ExplodeGrenade(nGrenade);
                    return;
                }
                GrenadeList[nGrenade].frameStep = totalmoves & 255;
                D3PlayFX(StaticSound[3], nSprite);
                sprite[nSprite].zvel = -(oldVel >> 1);
                if ((int)sprite[nSprite].zvel > -1280) {
                    D3PlayFX(StaticSound[5], nSprite);
                    GrenadeList[nGrenade].frameStep = 0;
                    GrenadeList[nGrenade].sequence = 1;
                    sprite[nSprite].zvel = GrenadeList[nGrenade].frame = 0;
                }
            }
            GrenadeList[nGrenade].frameStep = 255 - 2 * RandomByte();
            GrenadeList[nGrenade].x -= GrenadeList[nGrenade].x >> 4;
            GrenadeList[nGrenade].y -= GrenadeList[nGrenade].y >> 4;
        }
        switch (hit & 0xc000) {
        case 0xc000:
            nAngle = sprite[(short)(hit & 0x3fff)].ang;
            BounceGrenade(nGrenade, nAngle);
            break;
        case 0x8000:
            nAngle = GetWallNormal((short)(hit & 0x3fff));
            BounceGrenade(nGrenade, nAngle);
            break;
        }
        GrenadeList[nGrenade].frame = 0;
        return;
    }
    case 0x90000: /* Draw */
        PlotSequence((short)message, nSeq, GrenadeList[nGrenade].frame >> 8, 1);
        return;
    case 0xa0000: /* Radial damage */
        if (nSprite != nRadialSpr && !GrenadeList[nGrenade].exploding) {
            if (CheckRadialDamage(nSprite) > 280) {
                GrenadeList[nGrenade].fuse = RandomSize(4) + 1;
            }
        }
        return;
    default:
        /* The DOS diagnostic says "bullet" in all three releases. */
#ifdef RELEASE_SEPT
        printf("unknown msg %d for bullet\n", message & 0x7f0000);
#else
        DebugOut("unknown msg %d for bullet\n", message & 0x7f0000);
#endif
    }
}
