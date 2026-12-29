/* Direct register and pixel tests for the linked Build rasterizer.
 * All inputs are synthetic. Each test writes into a local memory buffer. */
extern void setvlinebpl(long);
#pragma aux setvlinebpl parm [eax];
extern void fixtransluscence(long);
#pragma aux fixtransluscence parm [eax];
extern long mvlineasm4(long *, long *, long, unsigned char **, unsigned char **, unsigned char *);
#pragma aux mvlineasm4 parm [eax][ebx][ecx][edx][esi][edi];
extern long vlineasm4(long *, long *, long, unsigned char **, unsigned char **, unsigned char *);
#pragma aux vlineasm4 parm [eax][ebx][ecx][edx][esi][edi];
extern long prevlineasm1(long, unsigned char *, long, long, unsigned char *, unsigned char *);
#pragma aux prevlineasm1 parm [eax][ebx][ecx][edx][esi][edi];

long asm1, asm2, asm3;
static unsigned char shades[4 * 256], pixels[16 * 8];

static int columns(void) {
    static unsigned char texture[4][16];
    unsigned char *sources[4], *palettes[4];
    long position[4], step[4], end;
    int i, row, x, masked;

    /* Each row requests one of the sixteen store masks. Check row
     * padding too, then repeat with opaque draws, including color 255. */
    for (x = 0; x < 4; x++) {
        sources[x] = texture[x];
        palettes[x] = shades + 256 * x;
        step[x] = 1L << 24;
        for (i = 0; i < 256; i++) palettes[x][i] = (unsigned char)(16 * x + i);
        for (row = 0; row < 16; row++)
            texture[x][row] = (row & (1 << x)) ? row : 255;
    }
    setvlinebpl(8);
    for (masked = 1; masked >= 0; masked--) {
        for (x = 0; x < 4; x++) position[x] = 0;
        for (i = 0; i < sizeof(pixels); i++) pixels[i] = 99;
        if (masked)
            end = mvlineasm4(position, step, (15 << 8) + 24, sources, palettes, pixels);
        else
            end = vlineasm4(position, step, (15 << 8) + 24, sources, palettes, pixels);
        if (end != (long)(pixels + sizeof(pixels))) return 69;
        for (x = 0; x < 4; x++)
            if ((position[x] >> 24) != 16) return 70;
        for (row = 0; row < 16; row++) {
            for (x = 0; x < 8; x++) {
                int expected = 99;
                if (x < 4 && (!masked || texture[x][row] != 255))
                    expected = palettes[x][texture[x][row]];
                if (pixels[row * 8 + x] != expected) return 71;
            }
        }
    }
    /* Single texel fast path and the near branch into vlineasm1. */
    if (prevlineasm1(step[0], shades, 24, 0, texture[0], pixels) != step[0]
        || pixels[0] != 255) return 72;
    if (prevlineasm1(step[0], shades, 256 + 24, step[0], texture[0], pixels) != 3 * step[0]
        || pixels[0] != 1 || pixels[8] != 255) return 73;
    return 0;
}

extern void setuptvlineasm2(long, unsigned char *, unsigned char *);
#pragma aux setuptvlineasm2 parm [eax][ebx][ecx];
extern void tvlineasm2(long, long, unsigned char *, unsigned char *, long, unsigned char *);
#pragma aux tvlineasm2 parm [eax][ebx][ecx][edx][esi][edi];

static int paired_columns(void) {
    static unsigned char left[] = {255, 1, 255, 3}, right[] = {255, 255, 2, 4};
    int i;

    /* Neither, left, right, then both. Each side has a different palette. */
    setuptvlineasm2(24, shades, shades + 256);
    asm1 = 1L << 24;
    asm2 = (long)(pixels + 3 * 8 + 1);
    tvlineasm2(0, asm1, left, right, 0, pixels);
    if (asm1 != (4L << 24) || asm2 != asm1) return 74;
    for (i = 0; i < 32; i++) {
        int expected = i == 8 ? 101 : i == 17 ? 118 : i == 24 ? 103 : i == 25 ? 120 : 99;
        if (pixels[i] != expected) return 75;
    }
    return 0;
}

extern void setupspritevline(unsigned char *, long, long, long, long);
#pragma aux setupspritevline parm [eax][ebx][ecx][edx][esi];
extern void tsetupspritevline(unsigned char *, long, long, long, long);
#pragma aux tsetupspritevline parm [eax][ebx][ecx][edx][esi];
extern void spritevline(long, long, long, long, unsigned char *, unsigned char *);
#pragma aux spritevline parm [eax][ebx][ecx][edx][esi][edi];
extern void tspritevline(long, long, long, long, unsigned char *, unsigned char *);
#pragma aux tspritevline parm [eax][ebx][ecx][edx][esi][edi];
extern void setupslopevlin(long, long, unsigned char *, unsigned char *, long);
#pragma aux setupslopevlin parm [eax][ebx][edx][esi][edi];
extern long slopevlin(long, long, long, long, unsigned char *);
#pragma aux slopevlin parm [eax][ebx][ecx][edx][edi] modify [esi];

static int sprites_and_slope(void) {
    static unsigned char strip[] = {1, 255, 3, 4};
    static unsigned char tile[16];
    int i;

    setupspritevline(shades, 1, 0, 0, 0);
    spritevline(0, 0, 5, 0, strip, pixels);
    tsetupspritevline(shades, 1, 0, 0, 0);
    tspritevline(0, 0, 5, 0, strip, pixels + 1);
    for (i = 0; i < 4; i++) {
        if (pixels[8 * i] != (i == 1 ? 99 : strip[i]) ||
            pixels[8 * i + 1] != (i == 1 ? 99 : strip[i] + 100)) return 76;
    }
    /* Top bytes select x * 4 and y. BL holds the count. */
    for (i = 0; i < 16; i++) tile[i] = (unsigned char)i;
    setupslopevlin(0x1818, 12, tile, shades + 256, 8);
    asm1 = 1L << 24;
    if (slopevlin(0, 4, 4L << 24, 0, pixels + 2) != (long)(pixels + 34)) return 77;
    for (i = 0; i < 4; i++)
        if (pixels[8 * i + 2] != 16 + 5 * i) return 78;
    return 0;
}

extern void sethlinesizes(long, long, unsigned char *);
#pragma aux sethlinesizes parm [eax][ebx][ecx] modify [edx];
extern void setpalookupaddress(unsigned char *);
#pragma aux setpalookupaddress parm [eax];
extern void hlineasm64(long, long, long, long, long, unsigned char *);
#pragma aux hlineasm64 parm [eax][ebx][ecx][edx][esi][edi];
extern void msethlineshift(long, long);
#pragma aux msethlineshift parm [eax][ebx];
extern void tsethlineshift(long, long);
#pragma aux tsethlineshift parm [eax][ebx];
extern void mhline(unsigned char *, long, long, long, long, unsigned char *);
#pragma aux mhline parm [eax][ebx][ecx][edx][esi][edi];
extern void mhlineskipmodify(unsigned char *, long, long, long, long, unsigned char *);
#pragma aux mhlineskipmodify parm [eax][ebx][ecx][edx][esi][edi];
extern void thline(unsigned char *, long, long, long, long, unsigned char *);
#pragma aux thline parm [eax][ebx][ecx][edx][esi][edi];
extern void thlineskipmodify(unsigned char *, long, long, long, long, unsigned char *);
#pragma aux thlineskipmodify parm [eax][ebx][ecx][edx][esi][edi];

static int spans(void) {
    static unsigned char tile[16];
    int i;

    /* Step one column of a 4 by 4 tile for each output pixel. */
    for (i = 0; i < 16; i++) tile[i] = (unsigned char)i;
    asm1 = 1L << 30;
    asm2 = 0;
    asm3 = (long)shades;
    sethlinesizes(2, 2, tile);
    setpalookupaddress(shades);
    hlineasm64(7, 0, 0, 0, 0, pixels);
    hlineasm64(4, -1, 0, 0, 0, pixels + 8);
    for (i = 0; i < 16; i++) {
        int expected = i < 7 || (i >= 8 && i < 12) ? 4 * (i & 3) : 99;
        if (pixels[i] != expected) return 79;
    }
    /* Masked and translucent spans take the last pixel in 16.16 format.
     * The second row reuses the first row's texture, palette and steps. */
    tile[4] = 255;
    msethlineshift(2, 2);
    mhline(tile, 0, 6L << 16, 0, 0, pixels + 16);
    mhlineskipmodify(tile, 0, 3L << 16, 0, 0, pixels + 24);
    tsethlineshift(2, 2);
    thline(tile, 0, 6L << 16, 0, 0, pixels + 32);
    thlineskipmodify(tile, 0, 3L << 16, 0, 0, pixels + 40);
    for (i = 0; i < 16; i++) {
        int draw = (i < 7 || (i >= 8 && i < 12)) && (i & 3) != 1;
        int color = 4 * (i & 3);
        if (pixels[i + 16] != (draw ? color : 99) ||
            pixels[i + 32] != (draw ? color + 100 : 99)) return 80;
    }
    return 0;
}

int raster_tests(unsigned char *blend) {
    int i, result;
    if ((result = columns()) != 0) return result;
    for (i = 0; i < 256; i++) blend[99 * 256 + i] = (unsigned char)(i + 100);
    fixtransluscence((long)blend);
    for (i = 0; i < sizeof(pixels); i++) pixels[i] = 99;
    if ((result = paired_columns()) != 0) return result;
    for (i = 0; i < sizeof(pixels); i++) pixels[i] = 99;
    if ((result = sprites_and_slope()) != 0) return result;
    for (i = 0; i < sizeof(pixels); i++) pixels[i] = 99;
    return spans();
}
