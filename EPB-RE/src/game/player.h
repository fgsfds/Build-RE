#ifndef EPB_GAME_PLAYER_H
#define EPB_GAME_PLAYER_H

/* Known fields of the 1,014-byte EPB record. Avoid host padding and
 * keep each unmodelled span until another caller identifies its fields. */
#pragma pack(push, 1)
struct Player {
    unsigned char before_posx[532];
    long posx, posy, posz;
    unsigned char before_oposx[24];
    long oposx, oposy, oposz;
    unsigned char before_posxv[8];
    long posxv, posyv;
    unsigned char before_ang[68];
    short ang, oang;
    unsigned char before_cursectnum[2];
    short cursectnum;
    unsigned char before_wackedbyactor[40];
    short wackedbyactor;
    unsigned char before_newowner[84];
    short newowner;
    unsigned char before_knee_incs[8];
    short knee_incs;
    unsigned char before_fta[2];
    short fta, ftq;
    unsigned char before_on_crane[14];
    short on_crane, i;
    unsigned char before_dummyplayersprite[12];
    short dummyplayersprite;
    unsigned char before_actorsqu[6];
    short actorsqu;
    unsigned char before_jetpack_amount[48];
    short jetpack_amount;
    unsigned char before_holoduke_on[4];
    short holoduke_on;
    unsigned char before_weapon_pos[2];
    short weapon_pos, frag_ps;
    unsigned char before_gm[12];
    unsigned char gm, on_warping_sector;
    unsigned char before_on_ground[4];
    unsigned char on_ground;
    unsigned char before_palette[60];
    unsigned char *palette;
    unsigned char after_palette[13];
};
#pragma pack(pop)
typedef char player_size[sizeof(struct Player) == 1014 ? 1 : -1];
extern struct Player ps[];

#endif
