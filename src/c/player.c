#include "build95.h"
#include "player.h"
#include "status.h"

typedef struct {
    int x;
    int y;
    int z;
    short nSector;
    short nAngle;
} PlayerSave;

extern PlayerSave sPlayerSave[];
extern short PlayerCount;
extern int nLocalPlayer;
extern short nCounterBullet;
extern short nPistolClip[];
extern unsigned short StaticSound[];

extern void PlayLocalSound(int nSound, int b);

void RestoreSavePoint(short nPlayer, int *x, int *y, int *z, short *nSector, short *nAngle) {
    PlayerSave *p = &sPlayerSave[nPlayer];
    *x = p->x;
    *y = p->y;
    *z = p->z;
    *nSector = p->nSector;
    *nAngle = p->nAngle;
}

void SetSavePoint(short nPlayer, int x, int y, int z, short nSector, short nAngle) {
    PlayerSave *p = &sPlayerSave[nPlayer];
    p->x = x;
    p->y = y;
    p->z = z;
    p->nSector = nSector;
    p->nAngle = nAngle;
}

void InitPlayerKeys(short nPlayer) {
    PlayerList[nPlayer].keys = 0;
}

short GetPlayerFromSprite(short nSprite) {
    return RunData[sprite[nSprite].owner].nVal;
}

int GrabPlayer(void) {
    if ((int)PlayerCount < 8) {
        return PlayerCount++;
    }
    return -1;
}

int AddAmmo(short nPlayer, short nWeapon, short nAmmo) {
    short cur;

    if (!nAmmo) {
        nAmmo = 1;
    }

    cur = PlayerList[nPlayer].nAmmo[nWeapon];
    if ((int)cur >= 300 && nAmmo > 0) {
        return 0;
    }

    cur += nAmmo;
    if ((int)cur > 300) {
        cur = 300;
    }

    PlayerList[nPlayer].nAmmo[nWeapon] = cur;
    if (nPlayer == nLocalPlayer && nWeapon == nCounterBullet) {
        SetCounter(cur);
    }

    if ((int)nWeapon == 1 && nPistolClip[nPlayer] == 0) {
        nPistolClip[nPlayer] = 6;
    }

    return 1;
}

void SetPlayerMummified(short nPlayer, short bMummified) {
    short nSprite = PlayerList[nPlayer].nSprite;
    PlayerList[nPlayer].bMummified = bMummified;
    sprite[nSprite].xvel = sprite[nSprite].yvel = 0;

    if (bMummified) {
        PlayerList[nPlayer].nAction = 13;
        PlayerList[nPlayer].nSeq = 10;
    } else {
        PlayerList[nPlayer].nAction = 0;
        PlayerList[nPlayer].nSeq = 25;
    }

    PlayerList[nPlayer].nFrame = 0;
}

void ShootStaff(short nPlayer) {
    PlayerList[nPlayer].nAction = 15;
    PlayerList[nPlayer].nFrame = 0;
    PlayerList[nPlayer].nSeq = 25;
}

void PlayAlert(const char *str) {
    StatusMessage(300, str);
    PlayLocalSound(StaticSound[63], 0);
}

void InitPlayer(void) {
    int i;
    for (i = 0; i < 8; i++) {
        PlayerList[i].nSprite = -1;
    }
}
