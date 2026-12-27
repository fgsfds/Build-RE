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
    /* Only slots 0..6 hold ammunition. FillWeapons indexes the HUD
     * by the current weapon, which can also be 7 while mummified. */
    short nAmmo[8];
    short field_30;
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
extern void SetPlayerMummified(short nPlayer, short bMummified);

typedef struct {
    unsigned char pad0[10];
    unsigned char buttons;
    unsigned char pad0b;
    short nTarget;
    unsigned char horizon;
    signed char nItem;
    unsigned int moveNumber;
    unsigned char pad14[12];
} PlayerInput;

typedef char PlayerInputSize[sizeof(PlayerInput) == 32 ? 1 : -1];
extern PlayerInput sPlayerInput[];

#endif
