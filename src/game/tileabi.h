#ifndef TILEABI_H
#define TILEABI_H

/* Player and sector views used by the tile helpers in both releases. */
typedef struct {
    short sector;
    unsigned char rest[1012];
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
