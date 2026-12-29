#ifndef EPB_GAME_PLAYER_H
#define EPB_GAME_PLAYER_H

/* Known fields of the 1,014-byte EPB record. Avoid host padding and
 * keep each unmodelled span until another caller identifies its fields. */
#pragma pack(push, 1)
struct Player {
    unsigned char before_ang[664];
    short ang;
    unsigned char before_fta[146];
    short fta, ftq;
    unsigned char before_mode[114];
    unsigned char gm;
    unsigned char before_palette[66];
    unsigned char *palette;
    unsigned char after_palette[13];
};
#pragma pack(pop)
typedef char player_size[sizeof(struct Player) == 1014 ? 1 : -1];
extern struct Player ps[];

#endif
