/* Scale the screen coordinates to 16.16 fixed point. Bit 2
 * requests a half turn. The palette comes from the local player's
 * current sector in each release. */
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
extern void rotatesprite(long, long, long, short, short, signed char,
                         unsigned char, unsigned char, long, long, long, long);
#pragma aux rotatesprite modify exact [eax edx ebx ecx];

/* Register constraints only. Keep the palette in AL at argument
 * setup so the window loads can straddle the palette lookup. */
extern unsigned x_edi(unsigned);
#pragma aux x_edi = parm nomemory [edi] value [edi] modify exact nomemory [];
extern short angle_ecx(short);
#pragma aux angle_ecx = parm [ecx] value [cx] modify exact [];
extern unsigned char palette_al(unsigned char);
#pragma aux palette_al = parm nomemory [al] value [al] modify exact nomemory [];

void draw_sprite_tile(unsigned x, unsigned y, short tile, signed char shade,
                      unsigned char flags)
{
    short angle;
    unsigned char palette;

    if (flags & 4)
        angle = angle_ecx(1024);
    else
        angle = angle_ecx(0);

    palette = ((Sector *)((unsigned)sectors +
                (unsigned)player_sectors[my_index].sector * sizeof(Sector)))->palette;
    rotatesprite((long)(x_edi(x) << 16), (long)(y << 16), 65536, angle,
                 tile, shade, palette_al(palette), (unsigned char)(flags | 2),
                 window_x1, window_y1, window_x2, window_y2);
}
