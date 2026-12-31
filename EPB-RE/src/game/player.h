#ifndef EPB_GAME_PLAYER_H
#define EPB_GAME_PLAYER_H

/* Known fields of the 1,014-byte EPB record. Avoid host padding and
 * keep each unmodelled span until another caller identifies its fields. */
#pragma pack(push, 1)
struct Player {
    long zoom;
    unsigned char before_loogiex[8];
    long loogiex[64], loogiey[64], numloogs;
    long loogcnt;
    long posx, posy, posz;
    long horiz;
    unsigned char before_oposx[20];
    long oposx, oposy, oposz;
    unsigned char before_posxv[8];
    long posxv, posyv, poszv;
    unsigned char before_truefz[4];
    long truefz;
    unsigned char before_pals_time[16];
    long weapon_sway;
    long pals_time;
    unsigned char before_team_slot[24];
    long team_slot;
    unsigned char before_ang[4];
    short ang, oang;
    unsigned char before_cursectnum[2];
    short cursectnum;
    short look_ang;
    short last_extra;
    unsigned char before_ammo[2];
    /* Slots through 19 are also read by draw_weapon_amounts. The upper
     * slots overlap existing fields in these packed images. Watcom's
     * anonymous unions expose both layouts without indexing past either
     * array or moving the following fields. */
    union {
        short ammo_amount[20];
        struct {
            unsigned char before_wackedbyactor[34];
            short wackedbyactor;
        };
    };
    /* Reload counters follow seventeen loaded counts. During a switch
     * the picture uses last_weapon but the counters use curr_weapon.
     * Keep the upper slot aliases visible just as for ammo_amount. */
    union {
        short loaded[20];
        struct {
            unsigned char before_reload[34];
            union {
                short reload[20];
                struct {
                    unsigned char before_curr_weapon[34];
                    short curr_weapon, last_weapon;
                    short tipincs;
                };
            };
        };
    };
    short horizoff;
    short wantweaponfire, holoduke_amount;
    short newowner;
    unsigned char before_jumping_counter[4];
    short jumping_counter;
    unsigned char before_knee_incs[2];
    short knee_incs;
    short access_incs;
    short fta, ftq;
    unsigned char before_access_spritenum[2];
    short access_spritenum;
    short kickback_pic;
    unsigned char before_weapon_ang[2];
    short weapon_ang;
    short firstaid_amount;
    unsigned char before_on_crane[2];
    short on_crane, i;
    unsigned char before_over_shoulder[2];
    short over_shoulder_on;
    short random_club_frame;
    short fist_incs;
    unsigned char before_dummyplayersprite[4];
    short dummyplayersprite;
    short extra_extra8;
    unsigned char before_heat_amount[2];
    short heat_amount;
    short actorsqu;
    unsigned char before_rotscrnang[40];
    short rotscrnang;
    unsigned char before_scuba[4];
    short scuba_amount, jetpack_amount, steroids_amount;
    short shield_amount;
    short holoduke_on;
    unsigned char before_weapon_pos[2];
    short weapon_pos, frag_ps, transporter_hold;
    unsigned char before_boot[4];
    short boot_amount;
    unsigned char before_gm[4];
    unsigned char gm, on_warping_sector;
    unsigned char before_jumping_toggle[2];
    unsigned char jumping_toggle;
    unsigned char before_on_ground[1];
    unsigned char on_ground;
    unsigned char before_inven_icon[32];
    unsigned char inven_icon;
    unsigned char before_jetpack_on[1];
    unsigned char jetpack_on;
    unsigned char before_scuba_on[2];
    unsigned char scuba_on;
    unsigned char before_heat_on[1];
    unsigned char heat_on;
    unsigned char holster_weapon;
    unsigned char before_gotweapon[1];
    /* Slot 19 aliases byte 1 of palette. The update writes that byte
     * on the first grant of weapon 14. */
    union {
        unsigned char gotweapon[20];
        struct {
            unsigned char before_palette[18];
            unsigned char *palette;
        };
    };
    unsigned char before_knuckle_incs[1];
    unsigned char knuckle_incs;
    unsigned char before_palookup[1];
    unsigned char palookup, hard_landing;
    unsigned char before_pals[2];
    unsigned char pals[3];
    unsigned char after_pals[2];
    unsigned char return_to_center;
};
#pragma pack(pop)
typedef char player_size[sizeof(struct Player) == 1014 ? 1 : -1];
extern struct Player ps[];

#endif
