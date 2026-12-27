#ifndef PS_PLAYER_H
#define PS_PLAYER_H

/* The DOS releases use one 64-byte player record in network, inventory,
 * animation and weapon code. Only six item slots are used by the HUD. */
typedef struct {
    short nHealth;
    short nFrame;
    short nAction;
    short nSprite;
    short bMummified;
    short someNetVal;
    short invincibility;
    short nAir;
    short nSeq;
    short nMaskAmount;
    unsigned short keys;
    short nMagic;
    signed char items[6];
    short pad1e;
    short nAmmo[7];
    short field_2e[2];
    short nCurrentWeapon;
    short nWeaponFrame;
    short bIsFiring;
    short nNewWeapon;
    short nWeaponState;
    short nLastWeapon;
    short nRun;
} Player;

typedef char PlayerSize[sizeof(Player) == 64 ? 1 : -1];
extern Player PlayerList[];

typedef struct {
    unsigned char pad0[10];
    unsigned char buttons;
    unsigned char pad1[4];
    signed char nItem;
    unsigned char pad2[16];
} PlayerInput;

typedef char PlayerInputSize[sizeof(PlayerInput) == 32 ? 1 : -1];
extern PlayerInput sPlayerInput[];

#endif
