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

/* Weapon logic adapted from PCExhumed gun.cpp (NBlood 6f382f3).
 * See licenses/GPL-2.0.txt. */
#include "build95.h"
#include "player.h"
#include "status.h"

typedef struct {
    short nSeq;
    short nFrames[12];
    short nAmmoType;
    short field_1c;
    short bUsesAmmo;
    short bFireUnderwater;
    char pad[30];
} Weapon;

typedef struct {
    short field_0;
    short field_2;
    short nRun;
    short nSprite;
    short field_8;
    short field_a;
    short field_c;
    short field_e;
} RaStruct;

typedef char WeaponSize[sizeof(Weapon) == 64 ? 1 : -1];
typedef char RaSize[sizeof(RaStruct) == 16 ? 1 : -1];

extern Weapon WeaponInfo[];
extern RaStruct Ra[];
#ifdef RELEASE_SEPT
extern short nPlayerGrenade[16];
#else
extern short nPlayerGrenade[8];
#endif
extern short nGrenadePlayer[50];
extern short nPlayerWeapons[];
extern short nPlayerViewSect[], nPlayerClip[], SectFlag[];
extern short nPlayerOldWeapon[];
extern short sintable[2048];
extern int nLocalPlayer;
extern short nCounterBullet;

extern void *memset(void *dst, int c, unsigned int n);
extern void CheckClip(short nPlayer);
extern int ksqrt(int value);
extern int hitscan(long x, long y, long z, short sectorNum,
                   long dx, long dy, long dz, short *hitSector, short *hitWall,
                   short *hitSprite, long *hitX, long *hitY, long *hitZ);

void FillWeapons(short nPlayer) {
    short i;

    nPlayerWeapons[nPlayer] = -1;
    StatusMessage(150, "All weapons ON");
    for (i = 0; (int)i < 7; i++) {
        if (WeaponInfo[i].bUsesAmmo) {
            PlayerList[nPlayer].nAmmo[i] = 99;
        }
    }
    CheckClip(nPlayer);
    if ((int)nPlayer == nLocalPlayer) {
        int weapon = PlayerList[nPlayer].nCurrentWeapon;
        SetCounter(PlayerList[nPlayer].nAmmo[weapon]);
    }
}

void InitWeapons(void) {
    memset(nPlayerGrenade, 0, sizeof(nPlayerGrenade));
    memset(nGrenadePlayer, 0, sizeof(nGrenadePlayer));
}

void SetNewWeapon(short nPlayer, int nWeapon) {
    if (nWeapon == 7) {
        PlayerList[nPlayer].nLastWeapon = PlayerList[nPlayer].nCurrentWeapon;
        PlayerList[nPlayer].bIsFiring = 0;
        PlayerList[nPlayer].nWeaponState = 5;
        SetPlayerMummified(nPlayer, 1);
        PlayerList[nPlayer].nWeaponFrame = 0;
    } else {
        int current;

        if (nWeapon < 0) {
            nPlayerOldWeapon[nPlayer] = PlayerList[nPlayer].nCurrentWeapon;
        } else if (nWeapon == 4 && PlayerList[nPlayer].nAmmo[4] <= 0) {
            return;
        }

        current = PlayerList[nPlayer].nCurrentWeapon;
        if (current == 7) {
            PlayerList[nPlayer].nCurrentWeapon = nWeapon;
            PlayerList[nPlayer].nWeaponFrame = 0;
        } else if (PlayerList[nPlayer].bIsFiring || nWeapon == current) {
            return;
        }
    }
    PlayerList[nPlayer].nNewWeapon = nWeapon;
    if ((int)nPlayer == nLocalPlayer) {
        if (nWeapon < 0 || nWeapon > 6) {
            SetCounterImmediate(0);
        } else {
            SetCounterImmediate(PlayerList[nPlayer].nAmmo[nWeapon]);
        }
    }
}

void SetNewWeaponImmediate(short nPlayer, int nWeapon) {
    SetNewWeapon(nPlayer, nWeapon);
    PlayerList[nPlayer].nCurrentWeapon = (short)nWeapon;
    PlayerList[nPlayer].nNewWeapon = -1;
    PlayerList[nPlayer].nWeaponFrame = 0;
    PlayerList[nPlayer].nWeaponState = 0;
}

void SetNewWeaponIfBetter(short nPlayer, int nWeapon) {
    if (nWeapon > PlayerList[nPlayer].nCurrentWeapon) {
        SetNewWeapon(nPlayer, nWeapon);
    }
}

void StopFiringWeapon(short nPlayer) {
    PlayerList[nPlayer].bIsFiring = 0;
}

void FireWeapon(short nPlayer) {
    if (!PlayerList[nPlayer].bIsFiring) {
        PlayerList[nPlayer].bIsFiring = 1;
    }
}

void SetWeaponStatus(short nPlayer) {
    short count;

    if ((int)nPlayer != nLocalPlayer) {
        return;
    }
    if (PlayerList[nPlayer].nCurrentWeapon >= 0) {
        nCounterBullet = WeaponInfo[PlayerList[nPlayer].nCurrentWeapon].nAmmoType;
        count = PlayerList[nPlayer].nAmmo[nCounterBullet];
    } else {
        nCounterBullet = -1;
        count = 0;
    }
    SetCounterImmediate(count);
}

int WeaponCanFire(short nPlayer) {
    int current;

    /* A submerged camera restricts weapons even if the sprite is above water. */
    if ((int)(unsigned short)(SectFlag[nPlayerViewSect[nPlayer]] & 0x2000) &&
        !WeaponInfo[PlayerList[nPlayer].nCurrentWeapon].bFireUnderwater) {
        return 0;
    }
    current = PlayerList[nPlayer].nCurrentWeapon;
    return PlayerList[nPlayer].nAmmo[WeaponInfo[current].nAmmoType] >=
           WeaponInfo[current].bUsesAmmo;
}

void ResetSwordSeqs(void) {
    WeaponInfo[0].nFrames[2] = 3;
    WeaponInfo[0].nFrames[3] = 7;
}

int CheckCloseRange(short nPlayer, long *x, long *y, long *z, short *sect) {
    short hitSect, hitSprite, hitWall;
    long hitX, hitY, hitZ;
    short spr = PlayerList[nPlayer].nSprite;
    short angle = sprite[spr].ang;
    short dx = sintable[(angle + 512) & 2047];
    short dy = sintable[angle & 2047];
    short range;
    unsigned long xDiff, yDiff;

    hitscan(*x, *y, *z, *sect, dx, dy, 0, &hitSect, &hitWall, &hitSprite,
            &hitX, &hitY, &hitZ);
    range = sintable[150] >> 3;
    /* Build uses the low 32 bits of the squared distance. */
    xDiff = (unsigned long)hitX - *x;
    yDiff = (unsigned long)hitY - *y;
    if (ksqrt((int)(xDiff * xDiff + yDiff * yDiff)) >= range) {
        return 0;
    }
    *x = hitX;
    *y = hitY;
    *z = hitZ;
    *sect = hitSect;
    if ((int)hitSprite > -1) {
        return hitSprite | 0xc000;
    }
    if ((int)hitWall > -1) {
        return hitWall | 0x8000;
    }
    return 0;
}

void CheckClip(short nPlayer) {
    /* Refill only an empty M60 clip. Existing rounds carry over. */
    if (nPlayerClip[nPlayer] <= 0) {
        nPlayerClip[nPlayer] = PlayerList[nPlayer].nAmmo[2];
        if ((int)nPlayerClip[nPlayer] > 99) {
            nPlayerClip[nPlayer] = 99;
        }
    }
}

void FreeRa(short nPlayer) {
    short nSprite = Ra[nPlayer].nSprite;
    SubRunRec(Ra[nPlayer].nRun);
    DoSubRunRec(sprite[nSprite].owner);
    FreeRun((short)sprite[nSprite].lotag - 1);
    mydeletesprite(nSprite);
}

void HideRa(short nPlayer) {
    int nSprite = Ra[nPlayer].nSprite;
    sprite[nSprite].cstat = (short)0x8000;
    Ra[nPlayer].field_2 = 0;
    Ra[nPlayer].field_0 = 0;
    Ra[nPlayer].field_8 = -1;
    Ra[nPlayer].field_c = 0;
}
