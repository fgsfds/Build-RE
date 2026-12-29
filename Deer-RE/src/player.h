/*
 * Adapted from NBlood/Redneck-Rampage-RE premap.c and DUKE3D.H, player and level helpers.
 * Copyright (C) 1996, 2003 - 3D Realms Entertainment
 * Copyright (C) 2017-2019 Nuke.YKT
 * Original source: 1996 - Todd Replogle.
 * Prepared for public release: 03/21/2003 - Charlie Wiederhold, 3D Realms.
 *
 * This file is free software under the GNU General Public License,
 * version 2 or (at your option) any later version.
 * Distributed without any warranty, including MERCHANTABILITY or FITNESS
 * FOR A PARTICULAR PURPOSE. See GPL-2.0.TXT for the license.
 *
 * Reference: https://github.com/NBlood/Redneck-Rampage-RE/blob/main/premap.c
 */
#ifndef DEER_PLAYER_H
#define DEER_PLAYER_H

/* Packed player records use a 0x623-byte stride. */
struct player_record {
    int zoom;
    char reserved_004[524];
    int loogcnt;
    long posx, posy, posz;
    long horiz;
    int ohoriz;
    long ohorizoff;
    int invdisptime;
    long bobposx, bobposy;
    long oposx, oposy, oposz;
    long pyoff;
    int opyoff;
    int posxv;
    int posyv;
    int poszv;
    int last_pissed_time;
    long truefz, truecz;
    int player_par;
    int visibility;
    int bobcounter;
    int weapon_sway;
    int pals_time;
    char reserved_278[4];
    int crack_time;
    int at280;
    short fogtype;
    int noise_x;
    int noise_y;
    short noise;
    int radius;
    short ang, oang;
    short angvel;
    short cursectnum;
    short look_ang;
    short last_extra;
    short ammo_amount[17];
    short wackedbyactor;
    short frag, fraggedself;
    short curr_weapon;
    short last_weapon;
    short tipincs;
    short horizoff;
    short wantweaponfire;
    short holoduke_amount;
    short newowner;
    short hurt_delay;
    short hurt_delay2;
    short hbomb_hold_delay;
    short jumping_counter;
    short airleft;
    short knee_incs;
    short access_incs;
    short fta;
    short ftq;
    char reserved_2e8[2];
    short access_spritenum;
    short kickback_pic;
    short got_access;
    short weapon_ang;
    short firstaid_amount;
    short somethingonplayer;
    short on_crane;
    short i;
    short one_parallax_sectnum, over_shoulder_on;
    short random_club_frame;
    short fist_incs;
    short one_eighty_count;
    short cheat_phase;
    short dummyplayersprite;
    short extra_extra8;
    short quick_kick;
    short heat_amount;
    short actorsqu;
    short timebeforeexit, customexitsound;
    short weaprecs[256];
    short weapreccnt;
    char reserved_516[2];
    short rotscrnang;
    short dead_flag;
    short show_empty_weapon;
    short scuba_amount;
    short jetpack_amount;
    short steroids_amount;
    short shield_amount;
    short holoduke_on;
    short pycount;
    short weapon_pos;
    short frag_ps;
    short subweapon;
    short transporter_hold;
    short last_full_weapon;
    short footprintshade;
    short boot_amount;
    char reserved_538[4];
    unsigned char game_mode;
    char on_warping_sector;
    char footprintcount;
    char hbomb_on;
    char jumping_toggle;
    char rapid_fire_hold;
    char on_ground;
    char reserved_543[13];
    char inven_icon;
    char buttonpalette;
    char jetpack_on;
    char spritebridge;
    char lastrandomspot;
    char scuba_on;
    char footprintpal;
    char heat_on;
    char holster_weapon;
    char falling_counter;
    /* SCRIPT_GetNumber writes a dword at the aim byte. The other three
     * bytes overlap the first three weapon flags in the retail layout. */
    union {
        struct {
            char aim_mode;
            char gotweapon[17];
        };
        long setup_aim;
    };
    char refresh_inventory;
    char *palette;
    char toggle_key_flag;
    char knuckle_incs;
    char walking_snd_toggle;
    char palookup;
    char hard_landing;
    char max_secret_rooms, secret_rooms;
    char pals[3];
    short max_actors_killed, actors_killed;
    char return_to_center;
    short keys[5];
    short at57c;
    int at57e;
    int at582;
    short drunkang;
    short eatang;
    short drink_amt;
    short eat;
    int at58e;
    int at592;
    char at596;
    char at597;
    char at598;
    char at599;
    char at59a;
    short at59b;
    short at59d;
    int OnMotorcycle;
    int MotoOnGround;
    int raat5b5;
    int raat5b9;
    short MotoSpeed;
    short TiltStatus;
    short raat5c1;
    short VBumpTarget;
    short VBumpNow;
    int raat5c7;
    short TurbCount;
    short raat5cd;
    short raat5cf;
    int OnBoat;
    int NotOnWater;
    int raat5d9;
    int raat5dd;
    int raat5e1;
    int SeaSick;
    int nocheat;
    int DrugMode;
    short raat5f1;
    short raat5f3;
    short raat5f5;
    int raat5f7;
    short SlotWin;
    int raat5fd, raat601;
    short raat605;
    short raat607, level_exit_ticks;
    int raat60b;
    long active_input;
    long moving, running;
    char reserved_61b[4];
    long range_weapon;
};

typedef char player_stride_check[sizeof(struct player_record) == 1571 ? 1 : -1];
#define PLAYER_OFFSET(field) ((unsigned)&(((struct player_record *)0)->field))
typedef char player_quote_time_check[PLAYER_OFFSET(fta) == 0x2e4 ? 1 : -1];
typedef char player_quote_index_check[PLAYER_OFFSET(ftq) == 0x2e6 ? 1 : -1];
typedef char player_mode_check[PLAYER_OFFSET(game_mode) == 0x53c ? 1 : -1];
typedef char player_records_check[PLAYER_OFFSET(weaprecs) == 0x314 ? 1 : -1];
typedef char player_pals_check[PLAYER_OFFSET(pals) == 0x578 ? 1 : -1];
typedef char player_exit_check[PLAYER_OFFSET(level_exit_ticks) == 0x609 ? 1 : -1];
typedef char player_range_check[PLAYER_OFFSET(range_weapon) == 0x61f ? 1 : -1];
typedef char player_aim_check[PLAYER_OFFSET(aim_mode) == 0x55a ? 1 : -1];
typedef char player_setup_aim_check[PLAYER_OFFSET(setup_aim) == 0x55a ? 1 : -1];
typedef char player_weapon_flags_check[PLAYER_OFFSET(gotweapon) == 0x55b ? 1 : -1];
#undef PLAYER_OFFSET

extern struct player_record players[16];

#endif
