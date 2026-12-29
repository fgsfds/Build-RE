#ifndef TILEABI_H
#define TILEABI_H

/* Relative to the sector word, both releases store the score words
 * at +44 and +46 and the sprite index at +162. */
typedef struct {
    short sector;
    unsigned char before_score[42];
    short frags, self_frags;
    unsigned char before_sprite[114];
    short sprite;
    unsigned char rest[850];
} PlayerSector;

typedef struct {
    unsigned char before_palette[29];
    unsigned char palette;
    unsigned char rest[10];
} Sector;

typedef char PlayerWidthCheck[sizeof(PlayerSector) == 1014 ? 1 : -1];
typedef char SectorWidthCheck[sizeof(Sector) == 40 ? 1 : -1];

extern short my_index;
extern PlayerSector player_sectors[];
extern Sector sectors[];
extern int window_x1, window_y1, window_x2, window_y2;

#endif
