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

/* Item behavior and tables adapted from PCExhumed items.cpp (NBlood 6f382f3).
 * See licenses/GPL-2.0.txt and docs/ITEM-DATA-NOTICE.txt. */
#include "build95.h"
#include "player.h"
#include "status.h"
#include "anims.h"

typedef struct {
    short sequence;
    short repeat;
} AnimInfo;

AnimInfo nItemAnimInfo[60] = {
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 },
    {  6, 64 }, { -1, 48 }, {  0, 64 }, {  1, 64 }, { -1, 32 },
    {  4, 64 }, {  5, 64 }, { 16, 64 }, { 10, 64 }, { -1, 32 },
    {  8, 64 }, {  9, 64 }, { -1, 40 }, { -1, 32 }, {  7, 64 },
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 },
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 },
    { -1, 32 }, { 14, 64 }, { 15, 32 }, { -1, 32 }, { -1, 32 },
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { 17, 48 },
    { 18, 48 }, { 19, 48 }, { 20, 48 }, { 24, 64 }, { 21, 64 },
    { 23, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 },
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { 11, 30 }, { -1, 32 },
    { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 }, { -1, 32 },
};
short nItemMagic[8] = { 500, 1000, 100, 500, 400, 200, 700, 0 };

extern int nLocalPlayer;
#ifndef RELEASE_SEPT
extern int lFinaleStart;
#endif
extern short levelnum;
extern short nPlayerItem[];
extern short nPlayerInvisible[];
extern short nPlayerFloorSprite[];
extern short nPlayerTorch[];
extern short nPlayerDouble[];
extern unsigned short StaticSound[];

#pragma data_seg("_BSS", "BSS")
short nLastRegenerate = 0;
short nRegenerates = 0;
short nFirstRegenerate = 0;
short nMagicCount = 0;
#pragma data_seg()

extern void TintPalette(int r, int g, int b);
extern void D3PlayFX(int nSound, int nSprite);
extern void SetTorch(short nPlayer, short val);
extern void AddFlash(short sect, int x, int y, int z, int val);

void BuildItemAnim(short nSprite) {
    short nItem = sprite[nSprite].statnum - 906;
    short nAnim, nAnimSprite;

    if (nItemAnimInfo[nItem].sequence >= 0) {
        nAnim = BuildAnim(
            nSprite, 41, nItemAnimInfo[nItem].sequence,
            sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z,
            sprite[nSprite].sectnum, nItemAnimInfo[nItem].repeat, 20
        );
        nAnimSprite = GetAnimSprite(nAnim);

        if ((int)nItem == 44) {
            sprite[nAnimSprite].cstat |= 2;
        }

        changespritestat(nAnimSprite, sprite[nSprite].statnum);
        sprite[nAnimSprite].owner = nAnim;
        sprite[nAnimSprite].hitag = sprite[nSprite].hitag;
    } else {
        sprite[nSprite].owner = -1;
        sprite[nSprite].xrepeat = sprite[nSprite].yrepeat = nItemAnimInfo[nItem].repeat;
    }
}

void DestroyItemAnim(short nSprite) {
    short nAnim = sprite[nSprite].owner;

    if (nAnim >= 0) {
        DestroyAnim(nAnim);
    }
}

void ItemFlash(void) {
    TintPalette(4, 4, 4);
}

void FillItems(short nPlayer) {
    int i;
    for (i = 0; i < 6; i++) {
        PlayerList[nPlayer].items[i] = 5;
    }

    PlayerList[nPlayer].nMagic = 1000;

    if (nPlayer == nLocalPlayer) {
        ItemFlash();
        SetMagicFrame();
    }

    if (nPlayerItem[nPlayer] == -1) {
        SetPlayerItem(nPlayer, 0);
    }
}

void UseEye(short nPlayer) {
    short nSprite = PlayerList[nPlayer].nSprite;

    if (nPlayerInvisible[nPlayer] >= 0) {
        nPlayerInvisible[nPlayer] = 900;
    }

    sprite[nSprite].cstat |= 0x8000;

    if ((int)nPlayerFloorSprite[nPlayer] > -1) {
        sprite[nPlayerFloorSprite[nPlayer]].cstat |= 0x8000;
    }

    if (nPlayer == nLocalPlayer) {
        ItemFlash();
        D3PlayFX(StaticSound[31], nSprite);
    }
}

void UseMask(short nPlayer) {
    PlayerList[nPlayer].nMaskAmount = 1350;
    PlayerList[nPlayer].nAir = 100;

    if (nPlayer == nLocalPlayer) {
        SetAirFrame();
        D3PlayFX(StaticSound[31], PlayerList[nPlayer].nSprite);
    }
}

void UseTorch(short nPlayer) {
    if (!nPlayerTorch[nPlayer]) {
        SetTorch(nPlayer, 1);
    }

    nPlayerTorch[nPlayer] = 900;
}

void UseHeart(short nPlayer) {
    if ((int)PlayerList[nPlayer].nHealth < 800) {
        PlayerList[nPlayer].nHealth = 800;
    }

    if (nPlayer == nLocalPlayer) {
        ItemFlash();
        SetHealthFrame(1);
        D3PlayFX(StaticSound[31], PlayerList[nPlayer].nSprite);
    }
}

void UseScarab(short nPlayer) {
    if ((int)PlayerList[nPlayer].invincibility < 900) {
        PlayerList[nPlayer].invincibility = 900;
    }

    if (nPlayer == nLocalPlayer) {
        ItemFlash();
        D3PlayFX(StaticSound[31], PlayerList[nPlayer].nSprite);
    }
}

void UseHand(short nPlayer) {
    nPlayerDouble[nPlayer] = 1350;

    if (nPlayer == nLocalPlayer) {
        ItemFlash();
        D3PlayFX(StaticSound[31], PlayerList[nPlayer].nSprite);
    }
}

void UseItem(short nPlayer, short nItem) {
    short nItemCount;
    short nMagic;

    switch (nItem) {
        case 4:
            UseEye(nPlayer);
            break;
        case 5:
            UseMask(nPlayer);
            break;
        case 0:
            UseHeart(nPlayer);
            break;
        case 2:
            UseTorch(nPlayer);
            break;
        case 1:
            UseScarab(nPlayer);
            break;
        case 3:
            UseHand(nPlayer);
            break;
    }

    PlayerList[nPlayer].items[nItem]--;
    nItemCount = PlayerList[nPlayer].items[nItem];
    nMagic = nItemMagic[nItem];

    if (nPlayer == nLocalPlayer) {
        BuildStatusAnim(156 + nItemCount * 2, 0);
    }

    if (!nItemCount) {
        for (nItem = 0; ; nItem++) {
            if ((int)nItem == 6 || PlayerList[nPlayer].items[nItem] > 0) {
                break;
            }
        }
        if ((int)nItem == 6) {
            nItem = -1;
        }
    }

    PlayerList[nPlayer].nMagic -= nMagic;
    SetPlayerItem(nPlayer, nItem);

    if (nPlayer == nLocalPlayer) {
        SetMagicFrame();
    }
}

void UseCurItem(short nPlayer) {
    short cost;
    short nItem = nPlayerItem[nPlayer];

    if (nItem >= 0 && PlayerList[nPlayer].items[nItem] > 0) {
        cost = nItemMagic[nItem];
        if (cost <= PlayerList[nPlayer].nMagic) {
            sPlayerInput[nPlayer].nItem = nItem;
        }
    }
}

int GrabItem(short nPlayer, short nItem) {
    if ((int)PlayerList[nPlayer].items[nItem] >= 5) {
        return 0;
    }

    PlayerList[nPlayer].items[nItem]++;

    if (nPlayerItem[nPlayer] < 0 || nItem == nPlayerItem[nPlayer]) {
        SetPlayerItem(nPlayer, nItem);
    }

    return 1;
}

void DropMagic(short nSprite) {
    short nAnim;
    short nAnimSprite;

#ifndef RELEASE_SEPT
    if (lFinaleStart) {
        return;
    }
#endif

    nMagicCount--;
    if (nMagicCount <= 0) {
        nAnim = BuildAnim(
            -1, 64, 0,
            sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z,
            sprite[nSprite].sectnum, 48, 4
        );
        nAnimSprite = GetAnimSprite(nAnim);
        sprite[nAnimSprite].owner = nAnim;
        AddFlash(sprite[nAnimSprite].sectnum, sprite[nAnimSprite].x, sprite[nAnimSprite].y, sprite[nAnimSprite].z, 128);
        changespritestat(nAnimSprite, 950);
        nMagicCount = RandomSize(2);
    }
}

void InitItems(void) {
    nRegenerates = 0;
    nFirstRegenerate = -1;
    nMagicCount = 0;
}

void StartRegenerate(short nSprite) {
    spritetype *pSprite = &sprite[nSprite];
    short prev = -1;
    short nReg = nFirstRegenerate;
    int i;

    for (i = 0; i < nRegenerates; i++) {
        if (nReg == nSprite) {
            if ((int)prev != -1) {
                sprite[prev].ang = sprite[nReg].ang;
            } else {
                nFirstRegenerate = pSprite->ang;
            }
            nRegenerates--;
            goto reset;
        }
        prev = nReg;
        nReg = sprite[nReg].ang;
    }
    /* The sprite velocities preserve the original scale, shade and palette
     * while ang links the regeneration list. Save them only on first entry. */
    pSprite->xvel = pSprite->xrepeat;
    pSprite->zvel = pSprite->shade;
    pSprite->yvel = (signed char)pSprite->pal;

reset:
    pSprite->ang = nFirstRegenerate;
    pSprite->extra = 1350;

    if ((int)levelnum <= 20) {
        pSprite->extra /= 5;
    }

    pSprite->cstat = (short)0x8000;
    pSprite->xrepeat = 1;
    pSprite->yrepeat = 1;
    pSprite->pal = 1;

    nRegenerates++;
    nFirstRegenerate = nSprite;
}

void DoRegenerates(void) {
    short nSprite = nFirstRegenerate;
    int i;
    spritetype *pSprite;

    for (i = nRegenerates; i > 0; i--, nSprite = pSprite->ang) {
        pSprite = &sprite[nSprite];

        if (pSprite->extra > 0) {
            pSprite->extra--;
            if (pSprite->extra <= 0) {
                BuildAnim(-1, 38, 0, pSprite->x, pSprite->y, pSprite->z, pSprite->sectnum, 64, 4);
                D3PlayFX(StaticSound[12], nSprite);
            } else {
                continue;
            }
        } else if (pSprite->xrepeat < pSprite->xvel) {
            pSprite->xrepeat += 2;
            pSprite->yrepeat += 2;
            continue;
        }

        pSprite->yrepeat = pSprite->xvel;
        pSprite->xrepeat = pSprite->xvel;
        pSprite->zvel = 0;
        pSprite->pal = pSprite->yvel;
        pSprite->yvel = pSprite->zvel;
        pSprite->xvel = pSprite->zvel;
        nRegenerates--;

        if ((int)pSprite->statnum == 141) {
            pSprite->cstat = 0x101;
        } else {
            pSprite->cstat = 0;
        }

        if (nRegenerates == 0) {
            nFirstRegenerate = -1;
        }
    }
}
