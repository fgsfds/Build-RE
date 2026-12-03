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

extern PlayerGun PlayerList[];
extern Weapon WeaponInfo[];
extern short nPlayerGrenade[];
extern short nGrenadePlayer[];
extern int nLocalPlayer;
extern short nCounterBullet;

extern void *memset(void *dst, int c, unsigned int n);
extern void SetNewWeapon(int nPlayer, short nWeapon);
extern void SetCounterImmediate(short nVal);

void InitWeapons(void) {
    memset(nPlayerGrenade, 0, 16);
    memset(nGrenadePlayer, 0, 100);
}

void SetNewWeaponImmediate(short nPlayer, short nWeapon) {
    SetNewWeapon(nPlayer, nWeapon);
    PlayerList[nPlayer].nCurrentWeapon = nWeapon;
    PlayerList[nPlayer].nNewWeapon = -1;
    PlayerList[nPlayer].nWeaponFrame = 0;
    PlayerList[nPlayer].nWeaponState = 0;
}

void SetNewWeaponIfBetter(short nPlayer, short nWeapon) {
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
