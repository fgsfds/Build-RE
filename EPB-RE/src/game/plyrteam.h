#ifndef EPB_GAME_PLYRTEAM_H
#define EPB_GAME_PLYRTEAM_H

#pragma pack(push, 1)
/* This roster uses 46-byte members. The launcher uses a separate
 * 71-byte layout. Number stats by source column. Only the ten reserve
 * members receive the sixth column, and names copy ten bytes verbatim. */
struct Member {
    char name[10];
    unsigned char before_stats[12];
    long stat0, stat2, stat5, stat1, stat3, stat4;
};

struct RosterGun {
    long id;
    unsigned char unknown[8];
};

struct PlayerRoster {
    long balance, gun_count;
    long surplus[2]; /* paint, air */
    struct RosterGun guns[10];
    struct Member members[8];
};
#pragma pack(pop)
typedef char member_size[sizeof(struct Member) == 46 ? 1 : -1];

typedef char roster_size[sizeof(struct PlayerRoster) == 504 ? 1 : -1];

extern struct PlayerRoster starting_roster[];
extern struct Member reserve_members[10];

#endif
