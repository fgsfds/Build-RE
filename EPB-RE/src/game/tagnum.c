/* Both menu and HUD callers pass four integers. Digits are
 * measured first, then drawn from the units place to the left.
 * The update draws a separate minus sign for negative numbers. */
extern long xdim, ydim;
extern short tilesizx[];
extern int integer_abs(int);
extern void rotatesprite(long, long, long, short, short, short, short, unsigned char, long, long,
                         long, long);

#define DIGIT 1306
#define MINUS 1335
#ifdef GAME_UPDATE
#define MORE(n) ((n) >= 1 || (n) <= -1)
#define VALUE(n) integer_abs((n) % 10)
#else
#define MORE(n) ((n) >= 1)
#define VALUE(n) ((n) % 10)
#endif

#define DRAW(tile, xpos, s, p)                                                                     \
    rotatesprite((unsigned)(xpos) << 16, (unsigned)y << 16, 65536, 0, (tile), s, p, 26, 0, 0,      \
                 xdim - 1, ydim - 1)

int tag_number(int x, int y, int n, int mode)
{
    short tile, width, shade = 0, palette = 0;
    int original = n;

    (void)mode;
    y -= 12u;
    width = 0;
#ifdef GAME_UPDATE
    if (n == 0) {
#else
    if (n <= 0) {
#endif
        DRAW(DIGIT, x, 0, 0);
        return 1;
    }
#ifdef GAME_UPDATE
    if (n < 0)
        DRAW(MINUS, (unsigned)x - 50, 0, 0);
#endif

    while (MORE(n)) {
        tile = VALUE(n) + DIGIT;
        width += tilesizx[tile] - 1;
        n /= 10;
    }

    x -= (unsigned)(width >> 1);
    n = original;

    /* Retail takes the short remainder first. The update adds the
     * tile base directly to the result returned by integer_abs. */
    while (MORE(n)) {
#ifdef GAME_UPDATE
        tile = VALUE(n) + DIGIT;
        n /= 10;
#else
        tile = VALUE(n);
        n /= 10;
        tile += DIGIT;
#endif
        DRAW(tile, x, shade, palette);
        x -= tilesizx[tile] + 2u;
    }
    return x;
}
