#include "build95.h"

typedef struct {
    short nHealth;
    short field_02;
    short field_04;
    short nSprite;
    short field_08;
    short field_0a;
    short invincibility;
    short nAir;
    short field_10;
    short nMaskAmount;
    short field_14;
    short nMagic;
    signed char items[6];
    char pad[34];
} Player;

typedef struct {
    char pad0[15];
    signed char nItem;
    char pad1[16];
} PlayerInput;

typedef struct {
    short a;
    short repeat;
} AnimInfo;

extern AnimInfo nItemAnimInfo[];
extern short nItemMagic[];
extern Player PlayerList[];
extern PlayerInput sPlayerInput[];
extern int nLocalPlayer;
extern int lFinaleStart;
extern short levelnum;
extern short nPlayerItem[];
extern short nPlayerInvisible[];
extern short nPlayerFloorSprite[];
extern short nPlayerTorch[];
extern short nPlayerDouble[];
extern unsigned short StaticSound[];
extern short nRegenerates;
extern short nFirstRegenerate;
extern short nMagicCount;

extern int BuildAnim(int a, int b, int c, int x, int y, int z, int sect, int rep, int d);
extern short GetAnimSprite(int nAnim);
extern void DestroyAnim(int nAnim);
extern void TintPalette(int r, int g, int b);
extern void SetMagicFrame(void);
extern void SetPlayerItem(int nPlayer, int nItem);
extern void D3PlayFX(int nSound, int nSprite);
extern void SetAirFrame(void);
extern void SetTorch(int nPlayer, int val);
extern void SetHealthFrame(int val);
extern void BuildStatusAnim(int nAnim, int b);
extern void AddFlash(int sect, int x, int y, int z, int val);

void BuildItemAnim(short nSprite) {
    short nItem = sprite[nSprite].statnum - 906;

    if (nItemAnimInfo[nItem].a >= 0) {
        int nAnim = BuildAnim(
            nSprite, 41, nItemAnimInfo[nItem].a,
            sprite[nSprite].x, sprite[nSprite].y, sprite[nSprite].z,
            sprite[nSprite].sectnum, nItemAnimInfo[nItem].repeat, 20
        );
        short nAnimSprite = GetAnimSprite(nAnim);

        if (nItem == 44) {
            sprite[nAnimSprite].cstat |= 2;
        }

        changespritestat(nAnimSprite, sprite[nSprite].statnum);
        sprite[nAnimSprite].owner = nAnim;
        sprite[nAnimSprite].hitag = sprite[nSprite].hitag;
    } else {
        sprite[nSprite].owner = -1;
        sprite[nSprite].yrepeat = nItemAnimInfo[nItem].repeat;
        sprite[nSprite].xrepeat = nItemAnimInfo[nItem].repeat;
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

    if (nPlayerFloorSprite[nPlayer] >= 0) {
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
        case 0:
            UseHeart(nPlayer);
            break;
        case 1:
            UseScarab(nPlayer);
            break;
        case 2:
            UseTorch(nPlayer);
            break;
        case 3:
            UseHand(nPlayer);
            break;
        case 4:
            UseEye(nPlayer);
            break;
        case 5:
            UseMask(nPlayer);
            break;
    }

    PlayerList[nPlayer].items[nItem]--;
    nItemCount = PlayerList[nPlayer].items[nItem];
    nMagic = nItemMagic[nItem];

    if (nPlayer == nLocalPlayer) {
        BuildStatusAnim(156 + nItemCount * 2, 0);
    }

    if (!nItemCount) {
        for (nItem = 0; nItem < 6; nItem++) {
            if (PlayerList[nPlayer].items[nItem] > 0) {
                break;
            }
        }
        if (nItem == 6) {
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
    short nItem = nPlayerItem[nPlayer];

    if (nItem >= 0) {
        if (PlayerList[nPlayer].items[nItem] > 0) {
            if (nItemMagic[nItem] <= PlayerList[nPlayer].nMagic) {
                sPlayerInput[nPlayer].nItem = nItem;
            }
        }
    }
}

int GrabItem(short nPlayer, short nItem) {
    if (PlayerList[nPlayer].items[nItem] >= 5) {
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

    if (lFinaleStart) {
        return;
    }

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
    int i = 0;

    while (1) {
        if (i >= nRegenerates) {
            pSprite->xvel = pSprite->xrepeat;
            pSprite->zvel = pSprite->shade;
            pSprite->yvel = pSprite->pal;
            break;
        }
        if (nReg != nSprite) {
            prev = nReg;
            nReg = sprite[nReg].ang;
            i++;
            continue;
        }
        if (prev == -1) {
            nFirstRegenerate = pSprite->ang;
        } else {
            sprite[prev].ang = sprite[nSprite].ang;
        }
        nRegenerates--;
        break;
    }

    pSprite->extra = 1350;
    pSprite->ang = nFirstRegenerate;

    if (levelnum <= 20) {
        pSprite->extra /= 5;
    }

    pSprite->cstat = (short)0x8000;
    pSprite->pal = 1;
    pSprite->xrepeat = 1;
    pSprite->yrepeat = 1;

    nRegenerates++;
    nFirstRegenerate = nSprite;
}

void DoRegenerates(void) {
    short nSprite = nFirstRegenerate;
    int i;

    for (i = nRegenerates; i > 0; i--, nSprite = sprite[nSprite].ang) {
        spritetype *pSprite = &sprite[nSprite];

        if (pSprite->extra > 0) {
            pSprite->extra--;
            if (pSprite->extra <= 0) {
                BuildAnim(-1, 38, 0, pSprite->x, pSprite->y, pSprite->z, pSprite->sectnum, 64, 4);
                D3PlayFX(StaticSound[12], i);
            } else {
                continue;
            }
        } else if (pSprite->xrepeat < pSprite->xvel) {
            pSprite->xrepeat += 2;
            pSprite->yrepeat += 2;
            continue;
        }

        pSprite->zvel = 0;
        pSprite->yrepeat = pSprite->xvel;
        pSprite->xrepeat = pSprite->xvel;
        pSprite->pal = pSprite->yvel;
        pSprite->yvel = pSprite->zvel;
        pSprite->xvel = pSprite->zvel;
        nRegenerates--;

        if (pSprite->statnum == 141) {
            pSprite->cstat = 0x101;
        } else {
            pSprite->cstat = 0;
        }

        if (nRegenerates == 0) {
            nFirstRegenerate = -1;
        }
    }
}
