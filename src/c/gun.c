#include "build95.h"

typedef struct {
    char pad0[32];
    short nAmmo[7];
    short field_2e;
    short nNewWeapon;
    short nCurrentWeapon;
    short nWeaponFrame;
    short bIsFiring;
    short nWeaponState;
    short field_3a;
    short nLastWeapon;
    short nRun;
} PlayerGun;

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

extern PlayerGun PlayerList[];
extern Weapon WeaponInfo[];
extern RaStruct Ra[];
#ifdef RELEASE_SEPT
extern short nPlayerGrenade[16];
#else
extern short nPlayerGrenade[8];
#endif
extern short nGrenadePlayer[50];
extern int nLocalPlayer;
extern short nCounterBullet;

extern void *memset(void *dst, int c, unsigned int n);
extern void SetNewWeapon(short nPlayer, int nWeapon);
extern void SetCounterImmediate(short nVal);
extern void SetPlayerMummified(short nPlayer, int bMummified);
extern short nPlayerOldWeapon[];

void InitWeapons(void) {
    memset(nPlayerGrenade, 0, sizeof(nPlayerGrenade));
    memset(nGrenadePlayer, 0, sizeof(nGrenadePlayer));
}

void SetNewWeaponImmediate(short nPlayer, int nWeapon) {
    SetNewWeapon(nPlayer, nWeapon);
    PlayerList[nPlayer].nCurrentWeapon = (short)nWeapon;
    PlayerList[nPlayer].nWeaponState = -1;
    PlayerList[nPlayer].nWeaponFrame = 0;
    PlayerList[nPlayer].field_3a = 0;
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
    short nWeapon;
    if (nPlayer != nLocalPlayer) {
        return;
    }

    nWeapon = PlayerList[nPlayer].nCurrentWeapon;
    if (nWeapon < 0) {
        nCounterBullet = -1;
        SetCounterImmediate(0);
    } else {
        nCounterBullet = WeaponInfo[nWeapon].nAmmoType;
        SetCounterImmediate(PlayerList[nPlayer].nAmmo[nCounterBullet]);
    }
}

void ResetSwordSeqs(void) {
    WeaponInfo[0].nFrames[2] = 3;
    WeaponInfo[0].nFrames[3] = 7;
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
    Ra[nPlayer].field_2 = 0;
    Ra[nPlayer].field_0 = 0;
    Ra[nPlayer].field_8 = -1;
    Ra[nPlayer].field_c = 0;
    sprite[nSprite].cstat = -0x8000;
}
