#ifndef EPB_GAME_PLAYER_H
#define EPB_GAME_PLAYER_H

/* Known fields of the 1,014-byte EPB record. Avoid host padding and
 * keep each unmodelled span until another caller identifies its fields. */
#pragma pack(push, 1)
struct Player {
    long zoom;
    long exitx, exity;
    long loogiex[64], loogiey[64], numloogs;
    long loogcnt;
    long posx, posy, posz;
    long horiz;
    long ohoriz;
    unsigned char before_invdisptime[4];
    long invdisptime, bobposx, bobposy;
    long oposx, oposy, oposz;
    long pyoff, opyoff;
    long posxv, posyv, poszv;
    long last_pissed_time;
    long truefz;
    unsigned char before_player_par[4];
    long player_par, visibility, bobcounter;
    long weapon_sway;
    long pals_time;
    unsigned char before_crack_time[4];
    long crack_time;
    long aim_mode;
    long roster_index, initial_status;
    struct PlayerRoster *roster;
    long team_slot;
    unsigned char before_ang[4];
    short ang, oang;
    short angvel;
    short cursectnum;
    short look_ang;
    short last_extra;
    short subweapon;
    /* Slots through 19 are also read by draw_weapon_amounts. The upper
     * slots overlap existing fields in these packed images. Watcom's
     * anonymous unions expose both layouts without indexing past either
     * array or moving the following fields. */
    union {
        short ammo_amount[20];
        struct {
            unsigned char before_wackedbyactor[34];
            short wackedbyactor, frag, fraggedself;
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
    short hurt_delay, hbomb_hold_delay;
    short jumping_counter;
    short airleft;
    short knee_incs;
    short access_incs;
    short fta, ftq;
    short access_wallnum;
    short access_spritenum;
    short kickback_pic;
    short got_access;
    short weapon_ang;
    short firstaid_amount;
    short somethingonplayer;
    short on_crane, i;
    short one_parallax_sectnum;
    short over_shoulder_on;
    short random_club_frame;
    short fist_incs;
    short one_eighty_count, cheat_phase;
    short dummyplayersprite;
    short extra_extra8;
    short quick_kick;
    short heat_amount;
    short actorsqu;
    short timebeforeexit, customexitsound;
    unsigned char before_weapreccnt[32];
    short weapreccnt;
    short interface_toggle_flag;
    short rotscrnang;
    short dead_flag, show_empty_weapon;
    short scuba_amount, jetpack_amount, steroids_amount;
    short shield_amount;
    short holoduke_on;
    short pycount;
    short weapon_pos, frag_ps, transporter_hold;
    short last_full_weapon, footprintshade;
    short boot_amount;
    long scream_voice;
    unsigned char gm, on_warping_sector;
    unsigned char footprintcount, hbomb_on;
    unsigned char jumping_toggle;
    unsigned char rapid_fire_hold;
    unsigned char on_ground;
    unsigned char before_inven_icon[32];
    unsigned char inven_icon;
    unsigned char buttonpalette;
    unsigned char jetpack_on;
    unsigned char spritebridge, lastrandomspot;
    unsigned char scuba_on;
    unsigned char footprintpal;
    unsigned char heat_on;
    unsigned char holster_weapon;
    /* A zero weapon request reads the preceding byte. This view
     * lets the unsigned index wrap before the array access. */
    union {
        unsigned char selection_flags[21];
        struct {
            unsigned char falling_counter;
            /* The update clears slot 18 in resetweapons and sets 19 on the
             * first grant of weapon 14. They alias palette bytes 0 and 1. */
            union {
                unsigned char gotweapon[20];
                struct {
                    unsigned char before_refresh_inventory[17], refresh_inventory;
                    unsigned char *palette;
                };
            };
        };
    };
    unsigned char toggle_key_flag;
    unsigned char knuckle_incs;
    unsigned char walking_snd_toggle;
    unsigned char palookup, hard_landing;
    unsigned char max_secret_rooms, secret_rooms;
    unsigned char pals[3];
    unsigned char max_actors_killed, actors_killed;
    unsigned char return_to_center;
};
#pragma pack(pop)
typedef char player_size[sizeof(struct Player) == 1014 ? 1 : -1];
extern struct Player ps[];

#endif
