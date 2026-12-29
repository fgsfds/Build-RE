/* Standalone Build tests. The rasterizer is assembled by TASM.
 * The arrays and callbacks below provide a small map and a linear display. */
#include "build95.h"
#include "engvideo.h"
#include "cache1d.h"

extern int puts(const char *);
extern void exit(int);
extern int open(const char *, int, ...);
extern int write(int, const void *, unsigned);
extern int close(int);
extern int remove(const char *);
extern long raytrace(long, long, long *, long *);
extern void loadtables(void);
extern long krecip(long value);
extern int ksqrt(int value);
extern void resettiming(void);
extern unsigned long krand(void);
extern long animateoffs(short, short);
extern int getangle(int, int);
extern void getmousevalues(short *, short *, short *);
extern int lastwall(short);
extern int inside(long, long, short);
extern int sectorofwall(short);
extern int nextsectorneighborz(short, long, short, short);
extern void dragpoint(short, long, long);
extern int setsprite(short, long, long, long);
extern int deletesprite(short);
extern void initspritelists(void);
extern void rotatepoint(long, long, long, long, short, long *, long *);
extern void clearallviews(unsigned long);
extern void initksqrt(void);
extern void squarerotatetile(short);
extern long getceilzofslope(short, long, long);
extern long getflorzofslope(short, long, long);
extern long clipmove(long *, long *, long *, short *, long, long, long, long, long, unsigned char);
extern long clippoly4(long, long, long, long);
extern int clipinsidebox(long, long, short, long);
extern void addclipline(long, long, long, long, short);
extern long allocatepermanenttile(short, long, long);
extern void copytilepiece(long, long, long, long, long, long, long, long);
extern void precache(void);
extern void clearview(unsigned long);
extern void setview(long, long, long, long);
extern void plotpixel(long, long, unsigned char);
extern unsigned char getpixel(long, long);
extern void printext256(long, long, short, short, const char *, unsigned char);

sectortype sector[2];
walltype wall[8];
spritetype sprite[4096];
short headspritesect[1025], prevspritesect[4096], nextspritesect[4096];
short headspritestat[1025], prevspritestat[4096], nextspritestat[4096];
unsigned char vidoption, vesapageshift;
long stereopage;
VisibilityAndFrame showinvisibility;
short numsectors, numwalls, clipnum, clipobjectval[1];
long rx1[16], ry1[16], rx2[16], ry2[16];
long clipx1[1], clipy1[1], clipx2[1], clipy2[1];
short bunchfirst[2], bunchlast[2], p2[2], radarang[321];
long xb1[2], xb2[2], numframes, totalclocklock;
volatile long totalclock;
unsigned short sqrtable[2048];
long stereopixelwidth, page, reciptable[1024];
short sintable[2048];
long curbrightness, ooption0;
unsigned char *palookup[1], palette[768];
unsigned char tablesloaded, britable[16][64];
short radarang2[16], clipsectorlist[2], clipsectnum, hitwalls[4];
long xyaspect, yxaspect, xdimenscale, xdimscale, horizycent;
static long horizon[24], scaled[24];
long *horizlookup, *horizlookup2;
unsigned long randomseed;
unsigned char moustat;
short tilesizx[4096], tilesizy[4096];
long waloff[4096], picanm[4096], pic, cachesize;
unsigned char picsiz[4096], textfont[2048], smalltextfont[2048];
long ylookup[8], chainplace, frameplace, chainnumpages;
long xdim, ydim, screen, stereofps, qsetmode, pageoffset, ydim16;
long windowx1, windowx2, windowy1, windowy2, wx1, wx2, wy1, wy2;
long xdimen, ydimen, halfxdimen, viewoffset;
short startumost[16], startdmost[16];

static unsigned char arena[0x40010], pixels[16 * 8];
static int timer;

/* Supply only the collision inputs. clipmove and raytrace do the tracing
 * and projection. This test wall leaves the projected point inside. */
static int traces, nudges;

void getcliplines(long x, long y, long z, long gx, long gy, short sector_id,
                  long wall_gap, long ceiling_gap, long floor_gap, unsigned char mode) {
    traces++;
    if (x != 40 || y != 50 || z != 120 || sector_id != 0 ||
        wall_gap != 1 || ceiling_gap != 2 || floor_gap != 3)
        exit(82);
    clipnum = 0;
    clipsectnum = mode != 2;
    clipsectorlist[0] = 0;
    if (mode == 3) {
        if (gx != 56 || gy != 18) exit(83);
        addclipline(0, 32, 128, 32, 1209);
    }
}

void keepaway(long *x, long *y, short line) {
    if (line || *x != 56 || *y != 33) exit(84);
    nudges++;
}

static int movement(void) {
    long x, y, z = 120;
    short s;

    x = 40; y = 50; s = 0;
    if (clipmove(&x, &y, &z, &s, 0, 0, 1, 2, 3, 1) || traces) return 85;
    if (clipmove(&x, &y, &z, &s, -65536, 131072, 1, 2, 3, 1) ||
        x != 36 || y != 58 || s != 0) return 86;
    x = 40; y = 50;
    if (clipmove(&x, &y, &z, &s, 128L << 14, 0, 1, 2, 3, 2) ||
        x != 168 || y != 50 || s != 1) return 87;
    x = 40; y = 50; s = 0;
    if (clipmove(&x, &y, &z, &s, 16L << 14, -524288, 1, 2, 3, 3) != 1209 ||
        x != 56 || y != 33 || s != 0 || z != 120 || traces != 3 || nudges != 1)
        return 88;
    return 0;
}

static int heights(void) {
    sector[0].ceilingz = 1000;
    sector[0].floorz = 4000;
    if (getceilzofslope(0, 4, 7) != 1000 || getflorzofslope(0, 4, 7) != 4000) return 89;
    sector[0].ceilingstat = sector[0].floorstat = 2;
    sector[0].ceilingheinum = 128;
    sector[0].floorheinum = -64;
    /* Restore the horizontal baseline after the geometry test dragged it. */
    wall[1].x = 128;
    wall[1].y = 0;
    if (getceilzofslope(0, 4, 7) != 1112 || getflorzofslope(0, 4, 7) != 3944)
        return 90;
    sector[0].ceilingstat = sector[0].floorstat = 0;
    return 0;
}

static int transpose(void) {
    unsigned char data[25];
    int i;

    for (i = 0; i < 25; ++i) data[i] = i;
    tilesizx[7] = 5;
    tilesizy[7] = 4;
    waloff[7] = (long)data;
    squarerotatetile(7);
    for (i = 0; i < 25; ++i)
        if (data[i] != i) return 91;
    tilesizy[7] = 5;
    squarerotatetile(7);
    for (i = 0; i < 25; ++i)
        if (data[i] != 5 * (i % 5) + i / 5) return 92;
    waloff[7] = tilesizx[7] = tilesizy[7] = 0;
    return 0;
}

static int sprite_lists(void) {
    int i;

    initspritelists();
    for (i = 0; i < 1024; i++)
        if (headspritesect[i] != -1 || headspritestat[i] != -1) return 70;
    if (headspritesect[1024] || headspritestat[1024]) return 71;
    if (deletesprite(0) != -1 || insertsprite(1024, 1024) != -1) return 72;
    for (i = 0; i < 4096; i++)
        if (insertsprite(1, 8) != i) return 73;
    if (insertsprite(1, 8) != -1 || headspritesect[1024] != -1 ||
        headspritestat[1024] != -1 || headspritesect[1] != 4095 || headspritestat[8] != 4095)
        return 74;
    if (deletesprite(13) || nextspritesect[14] != 12 || prevspritesect[12] != 14 ||
        nextspritestat[14] != 12 || prevspritestat[12] != 14) return 75;
    if (insertsprite(0, 7) != 13 || headspritesect[0] != 13 || headspritestat[7] != 13)
        return 76;
    if (deletesprite(4095) || headspritesect[1] != 4094 || headspritestat[8] != 4094 ||
        prevspritesect[4094] != -1 || prevspritestat[4094] != -1) return 77;
    return 0;
}

static int rotation(void) {
    long x, y;

    sintable[1536] = -16384;
    rotatepoint(7, -3, 10, 2, -512, &x, &y);
    if (x != 12 || y != -6) return 78;
    /* The negative product sum rounds down only after addition. */
    sintable[256] = sintable[768] = 11585;
    rotatepoint(7, -3, 10, 2, 256, &x, &y);
    if (x != 5 || y != 2) return 79;
    return 0;
}

extern void loadtile(short);
extern unsigned char *cachelock[];
long artfil, artfilnum, artfilplc, tilefileoffs[4096];
unsigned char tilefilenum[4096], loadtilelockmode, zerochar, onechar;
char artfilename[13] = "tiles000.art";

/* Claim each fixture exclusively inside the disposable test directory. */
static int fixture(const char *name, const void *data, unsigned size) {
    int file = open(name, 0x621, 0x180);
    int written;
    if (file < 0) return -1;
    written = write(file, data, size);
    return close(file) || written != size;
}

static int tile_file(void) {
    static const unsigned char tiles[] = {3, 0, 41, 42, 43, 4, 5};
    int i;

    if (initgroupfile("absent.grp") != -1 ||
        fixture("tiles123.art", tiles, sizeof(tiles))) return 95;
    artfil = artfilnum = -1;
    onechar = 1;
    loadtile(-1);
    loadtile(4096);
    loadtile(3);
    if (timer || artfil != -1 || waloff[3]) return 96;
    for (i = 0; i < 6; ++i) {
        if (i == 1 || i == 2) continue;
        tilefilenum[i] = 123;
        tilesizx[i] = tilesizy[i] = 1;
    }
    tilefileoffs[3] = 0;
    tilefileoffs[0] = 1;
    tilefileoffs[4] = 5;
    tilefileoffs[5] = 6;
    sector[0].ceilingpicnum = 3;
    wall[1].picnum = 4;
    sprite[0].picnum = 5;
    precache();
    precache();
    if (artfil < 0 || artfilnum != 123 || artfilplc != 7 || timer != 6 ||
        waloff[3] != pic || waloff[0] != pic + 1 || waloff[4] != pic + 2 ||
        waloff[5] != pic + 3 || cachelock[3] != &zerochar ||
        arena[0] != 3 || arena[1] || arena[2] != 4 || arena[3] != 5) return 18;

    /* An explicit reload seeks backwards without allocating again. */
    arena[1] = 9;
    loadtile(0);
    if (artfilplc != 2 || timer != 8 || arena[1] || waloff[0] != pic + 1) return 97;
    kclose(artfil);
    artfil = artfilnum = -1;
    timer = 0;
    return remove("tiles123.art") ? 98 : 0;
}

void faketimerhandler(void) { timer++; }

/* Depth sorting is outside these tests. */
long wallfront(long a, long b) { exit(52); return -1; }

static int geometry(void) {
    int i;
    numsectors = 2;
    numwalls = 8;
    for (i = 0; i < numsectors; i++) {
        sector[i].wallptr = i * 4;
        sector[i].wallnum = 4;
    }
    for (i = 0; i < numwalls; i++) {
        wall[i].x = ((i >> 2) + ((i & 3) == 1 || (i & 3) == 2)) * 128;
        wall[i].y = (i & 2) ? 128 : 0;
        wall[i].point2 = (i & 4) + ((i + 1) & 3);
        wall[i].nextsector = wall[i].nextwall = -1;
    }
    wall[1].nextsector = 1;
    wall[1].nextwall = 7;
    wall[7].nextsector = 0;
    wall[7].nextwall = 1;
    sector[1].floorz = 4096;
    if (inside(40, 50, 0) != 1 || inside(180, 50, 0) || inside(40, 50, -1) != -1) return 1;
    if (sectorofwall(7) != 1 || lastwall(0) != 3 || nextsectorneighborz(0, 0, 1, 1) != 1) return 2;
    addclipline(10, -11, 12, -13, 7);
    if (clipnum != 1 || clipobjectval[0] != 7 || clipy2[0] != -13) return 3;
    if (!clipinsidebox(127, 64, 1, 5) || clipinsidebox(30, 64, 1, 5)) return 4;
    initspritelists();
    if (insertsprite(0, 8) || changespritestat(0, 1) || sprite[0].statnum != 1) return 5;
    if (setsprite(0, 160, 40, 123) || sprite[0].sectnum != 1 || sprite[0].z != 123) return 6;
    if (setsprite(0, 300, 50, 0) != -1 || sprite[0].sectnum != 1) return 7;
    dragpoint(1, 112, 4);
    if (wall[4].x != 112 || wall[4].y != 4) return 8;
    return 0;
}

/* A diamond crossing all four edges. Both passes must interpolate in
 * 16.16 and preserve winding, including the edge back to vertex zero. */
static int clipquad(void) {
    static const short xs[] = {0, 2, 6, 8, 8, 6, 2, 0};
    static const short ys[] = {2, 0, 0, 2, 6, 8, 8, 6};
    int i;

    rx1[0] = -2L * 65536; ry1[0] = 4L << 16;
    rx1[1] = 4L << 16;    ry1[1] = -2L * 65536;
    rx1[2] = 10L << 16;   ry1[2] = 4L << 16;
    rx1[3] = 4L << 16;    ry1[3] = 10L << 16;
    if (clippoly4(11, 0, 19, 8) != 0) return 54;
    if (clippoly4(-3, -3, 11, 11) != 4) return 55;
    if (clippoly4(0, 0, 8, 8) != 8) return 56;
    for (i = 0; i < 8; i++)
        if (rx1[i] != (long)xs[i] << 16 || ry1[i] != (long)ys[i] << 16) return 57;
    return 0;
}

static int tiles(void) {
    unsigned char *src, *dst;
    unsigned char lock = 0;
    long block = 0;
    int result;
    pic = (long)arena;
    cachesize = sizeof(arena);
    picanm[1] = -1;
    src = (unsigned char *)allocatepermanenttile(1, 2, 3);
    if (src != arena + sizeof(arena) - 6 || picsiz[1] != 0x11 || picanm[1]) return 11;
    allocache(&block, 32, &lock);
    if (block != pic) return 12;
    dst = (unsigned char *)allocatepermanenttile(2, 2, 2);
    if (block || dst != src - 4 || cachesize != 0x40006) return 13;
    if (allocatepermanenttile(3, 4, 4) != -1 || waloff[3] || cachesize != 0x40006) return 14;
    src[0] = 11; src[1] = 12; src[2] = 13;
    src[3] = 14; src[4] = 255; src[5] = 16;
    copytilepiece(1, 1, 2, 2, 2, 2, 0, 0);
    if (dst[0] != 16 || dst[1] != 14 || dst[2] != 13 || dst[3] != 11) return 15;
    copytilepiece(1, 1, 1, 1, 1, 2, 0, 0);
    if (dst[0] != 16) return 16;
    copytilepiece(1, 0, 0, 2, 1, 2, -1, 0);
    if (dst[0] != 14 || dst[2] != 13) return 17;
    result = tile_file();
    if (result) return result;
    if (deletesprite(0) || sprite[0].statnum != 1024 || sprite[0].sectnum != 1024) return 19;
    return 0;
}

static int display(void) {
    int i;
    frameplace = (long)pixels;
    xdim = 16;
    ydim = 8;
    for (i = 0; i < 8; i++) ylookup[i] = i * 16;
    horizlookup = horizon;
    horizlookup2 = scaled;
    horizycent = 12;
    radarang[0] = 1234;
    radarang[26] = 640;
    radarang[27] = 832;
    radarang2[12] = -1;
    setview(2, 1, 13, 7);
    if (radarang2[0] != 19 || radarang2[1] != 11 || radarang2[12] != -1 ||
        yxaspect != 52428 || xyaspect != 81921 || viewoffset != 18) return 41;
    if (xdimenscale != 1966 || xdimscale != 2184560 ||
        horizon[10] != -268435456 || horizon[12] != 268435456 ||
        scaled[10] != 671080 || scaled[11] != 1342160 || scaled[12] != 671080)
        return 93;
    if (xdimen != 12 || halfxdimen != 6 || ydimen != 7 || wx2 != (14L << 12)) return 42;
    for (i = 0; i < 16; i++) {
        if (startumost[i] != 1 || startdmost[i] != (i < 2 || i > 13 ? 0 : 8)) return 43;
    }
    radarang2[0] = -1;
    scaled[11] = -1;
    setview(1, 0, 12, 6);
    if (radarang2[0] != -1 || scaled[11] != -1 || startumost[1] || startdmost[12] != 7 || startdmost[13]) return 44;
    clearallviews(9);
    clearview(3);
    if (timer || pixels[0]) return 21;
    qsetmode = 200;
    clearview(7);
    if (timer != 1 || pixels[0] != 7 || pixels[127] != 7) return 22;
    plotpixel(9, 7, 253);
    if (pixels[121] != 253 || getpixel(9, 7) != 253) return 23;
    textfont[8 * 'A'] = 0x81;
    printext256(0, 0, 13, -1, "A", 0);
    if (pixels[0] != 13 || pixels[1] != 7 || pixels[7] != 13 || pixels[16] != 7) return 24;
    smalltextfont[8 * 'B'] = 0x48;
    printext256(9, 0, 21, 22, "B", 1);
    if (pixels[8] != 21 || pixels[9] != 22 || pixels[11] != 21 || pixels[121] != 22) return 25;

    vidoption = 1;
    clearallviews(9);
    if (timer != 2) return 80;
    for (i = 0; i < sizeof(pixels); i++)
        if (pixels[i]) return 81;
    vidoption = 0;
    return 0;
}

static int trace(void) {
    long x = 5, y = -5;
    clipnum = 0;
    if (raytrace(5, 5, &x, &y) != -1 || x != 5 || y != -5) return 36;
    addclipline(0, 0, 10, 0, 0);
    if (raytrace(5, 5, &x, &y) != 0 || x != 5 || y != 1) return 37;
    y = 5;
    if (raytrace(5, -5, &x, &y) != -1 || x != 5 || y != 5) return 38;
    return 0;
}

static int tables(void) {
    static unsigned char samples[4096 + 4096 + 640 + 3 * 1024];
    int file;

    /* Initialize the cache file slots, then exercise the loose file path.
     * O_WRONLY | O_CREAT | O_BINARY | O_EXCL preserves any existing file. */
    if (initgroupfile("absent.grp") != -1) return 39;
    file = open("tables.dat", 0x621, 0x180);
    if (file < 0) return 40;
    samples[0] = 17;
    samples[4096] = 42;
    samples[8192] = 23;
    samples[8192 + 638] = 31;
    samples[8832] = 5;
    samples[9856] = 7;
    samples[sizeof(samples) - 1] = 9;
    if (write(file, samples, sizeof(samples)) != sizeof(samples) || close(file)) return 41;
    sqrtable[1] = 0;
    loadtables();
    if (remove("tables.dat") || !tablesloaded || sqrtable[1] != 1024) return 42;
    if (reciptable[0] != 0x7fffffff || reciptable[1] != 0x40000000 ||
        reciptable[1023] != 0x40000000 / 1023) return 43;
    /* The 386 masks the zero exponent's shift count to 24. */
    if (krecip(0) != 127 || krecip(1) != 0x40000000 ||
        krecip(-1) != -0x40000000 || krecip(1023) != reciptable[1023] ||
        krecip(1024) != 1048576 || krecip(-4096) != -262144) return 68;
    if (sintable[0] != 17 || radarang[0] != 23 || radarang[319] != 31 ||
        radarang[320] != 16384) return 44;
    if (textfont[0] != 5 || smalltextfont[0] != 7 || britable[15][63] != 9) return 45;
    sqrtable[1] = 17;
    loadtables();
    if (sqrtable[1] != 17) return 46;
    return 0;
}

/* Exercise the engine's six-register calls into the real rasterizer. */
extern void transmaskvline(long);
extern void setvlinebpl(long);
#pragma aux setvlinebpl parm [eax];
extern void fixtransluscence(long);
#pragma aux fixtransluscence parm [eax];
extern int raster_tests(unsigned char *);

long fpuasm, swall[4], lwall[4], globvis, globalshade, globalpal;
long globalyscale, globalzd, globalhoriz, globalxpanning;
short globalpicnum, globalshiftval, numpalookups;
short uwall[4], dwall[4];
unsigned char translucloaded;
static unsigned char shades[4 * 256], blend[65536];

static int masked_column(void) {
    int i;
    setvlinebpl(9);
    fixtransluscence((long)blend);
    for (i = 0; i < sizeof(pixels); i++) pixels[i] = arena[i] = 99;
    xdimen = 4;
    windowx1 = 2;
    windowy1 = 3;
    uwall[1] = 1;
    dwall[1] = 7;
    startumost[3] = 5;
    startdmost[3] = 9;
    transmaskvline(-1);
    transmaskvline(xdimen);
    swall[1] = 4;
    transmaskvline(1);
    swall[1] = 256;
    dwall[1] = 2;
    transmaskvline(1);
    for (i = 0; i < sizeof(pixels); i++)
        if (pixels[i] != 99 || arena[i] != 99) return 56;

    /* The table test initialized the actual reciprocal table. Exercise
     * both lookup paths, both shade limits and both display layouts. */
    dwall[1] = 7;
    numpalookups = 4;
    palookup[0] = shades;
    globvis = 2;
    globalshade = 5;
    globalyscale = 2;
    globalzd = 19;
    globalhoriz = 2;
    globalshiftval = 25;
    globalxpanning = 3;
    lwall[1] = 6 << 6;
    globalpicnum = 2;
    tilesizx[2] = 5;
    tilesizy[2] = 8;
    waloff[2] = (long)pixels;
    viewoffset = 7;
    ylookup[2] = 32;
    frameplace = (long)pixels;
    chainplace = (long)arena;
    chainnumpages = 1;
    /* Phases at steps 2^25 and 2^23 sample texels 1..4 in both
     * layouts. Texel 255 leaves the existing background untouched. */
    shades[2] = 2;
    shades[7] = 7;
    shades[8] = 8;
    shades[768 + 2] = 50;
    shades[768 + 7] = 55;
    shades[768 + 8] = 56;
    pixels[33] = 2;
    pixels[34] = 255;
    pixels[35] = 7;
    pixels[36] = 8;
    transmaskvline(1);
    for (i = 40; i < sizeof(pixels); i++) {
        int expected = i == 40 ? 50 : i == 58 ? 55 : i == 67 ? 56 : 99;
        if (pixels[i] != expected) return 57;
    }

    swall[1] = 1024;
    chainnumpages = 2;
    globalshade = -6;
    globalshiftval = 23;
    translucloaded = 1;
    setvlinebpl(5);
    arena[44] = 33;
    blend[99 * 256 + 2] = 63;
    blend[33 * 256 + 7] = 64;
    blend[99 * 256 + 8] = 65;
    transmaskvline(1);
    for (i = 0; i < sizeof(pixels); i++) {
        int expected = i == 34 ? 63 : i == 44 ? 64 : i == 49 ? 65 : 99;
        if (arena[i] != expected) return 58;
    }
    return 0;
}

/* The linear test observes dispatch without touching VGA ports. */
extern void transmaskwallscan(long, long);
long globalorientation;
unsigned char gotpic[512];
static int opaque, pairs;

void maskwallscan(long left, long right, short *top, short *bottom,
                  long *scale, long *column) {
    if (left != 1 || right != 3 || top != uwall || bottom != dwall ||
        scale != swall || column != lwall) exit(59);
    opaque++;
}

void transmaskvline2(long x) {
    if (x != 1) exit(60);
    pairs++;
}

static int masked_wall(void) {
    static const unsigned char tile[64] = {6, 5, 4, 3};
    int ticks = timer;
    translucloaded = 0;
    transmaskwallscan(1, 3);
    if (opaque != 1 || timer != ticks || gotpic[0]) return 61;
    translucloaded = 1;
    globalpicnum = 6;
    tilesizx[6] = 0;
    transmaskwallscan(0, 2);
    if (gotpic[0] != 64 || timer != ticks) return 62;

    chainnumpages = 1;
    windowx1 = 0;
    startumost[0] = 4;
    startdmost[0] = 3;
    startumost[1] = 0;
    startdmost[1] = 4;
    globalorientation = 256;
    globalyscale = 3;
    globalzd = -12;
    tilesizx[6] = 8;
    tilesizy[6] = 8;
    waloff[6] = 0;
    if (fixture("tiles007.art", tile, sizeof(tile))) return 99;
    tilefilenum[6] = 7;
    loadtilelockmode = 1;
    transmaskwallscan(0, 2);
    if (pairs != 1 || timer != ticks + 3 || !waloff[6] || artfilnum != 7 ||
        artfilplc != 64 || cachelock[4] != &onechar ||
        *(unsigned char *)waloff[6] != 6) return 63;
    kclose(artfil);
    artfil = artfilnum = -1;
    if (remove("tiles007.art")) return 100;
    if (globalyscale != -3 || globalzd != 12) return 64;
    return 0;
}

extern void printext(long, long, const unsigned char *, short, unsigned char);
long chainsiz, numpages;

static int tile_text(void) {
    static const unsigned char text[] = { 0x11, 0x72, 0 };
    int i, j;
    chainnumpages = numpages = 1;
    vidoption = 0;
    xdim = 16;
    ylookup[0] = 0;
    frameplace = (long)pixels;
    gotpic[0] = 1;
    waloff[4] = (long)arena;
    for (i = 0; i < 8; i++) {
        for (j = 0; j < 8; j++) {
            arena[512 + 64 * i + 8 + j] = i + 8 * j;
            arena[1024 + 64 * i + 56 + j] = 64 + i + 8 * j;
        }
    }
    arena[512 + 8] = arena[1024 + 7 * 64 + 63] = 255;
    pixels[0] = pixels[127] = 200;
    printext(0, 0, text, 4, 255);
    if (gotpic[0] != (1 | 16) || pixels[0] != 200 || pixels[127] != 200 ||
        pixels[1] != 1 || pixels[8] != 64) return 65;
    printext(0, 0, text, 4, 201);
    if (pixels[0] != 201 || pixels[127] != 201) return 66;
    for (i = 1; i < 127; i++) {
        j = (i & 7) + (i / 16) * 8 + ((i & 8) ? 64 : 0);
        if (pixels[i] != j) return 67;
    }
    return 0;
}

extern int loadboard(const char *, long *, long *, long *, short *, short *);
extern int saveboard(const char *, long *, long *, long *, short *, short *);
extern long cansee(long, long, long, short, long, long, long, short);
extern long filelength(int);
long mapversion;
unsigned char show2dsector[128], show2dsprite[512], show2dwall[1024];

/* Until the general intersection routine is linked, supply only this
 * fixture's horizontal, level ray and its vertical portal at x = 128. */
static int intersections;

long lintersect(long x1, long y1, long z1, long x2, long y2, long z2,
                long ax, long ay, long bx, long by, long *x, long *y, long *z) {
    if (y1 != 50 || y2 != y1 || z1 != z2 || x1 != 40 || x2 != 180) exit(101);
    if (ax != 128 || bx != ax || (ay < y1) == (by < y1)) return 0;
    *x = ax;
    *y = y1;
    *z = z1;
    intersections++;
    return 1;
}

static int visibility(void) {
    wall[4].x = 128;
    wall[4].y = 0;
    sector[1].ceilingz = 1200;
    sector[1].floorz = 3800;
    if (!cansee(40, 50, 1, 0, 40, 50, 2, 0) || intersections) return 102;
    if (!cansee(40, 50, 2000, 0, 180, 50, 2000, 1) || intersections != 2 ||
        clipsectorlist[0] != 0 || clipsectorlist[1] != 1) return 103;
    if (cansee(40, 50, 1200, 0, 180, 50, 1200, 1) ||
        cansee(40, 50, 3800, 0, 180, 50, 3800, 1)) return 104;
    sector[1].ceilingz = 0;
    sector[1].floorz = 4096;
    if (cansee(40, 50, 1000, 0, 180, 50, 1000, 1) ||
        cansee(40, 50, 4000, 0, 180, 50, 4000, 1)) return 105;
    wall[1].nextsector = -1;
    if (cansee(40, 50, 2000, 0, 180, 50, 2000, 1)) return 106;
    wall[1].nextsector = 1;
    return 0;
}

static int boards(void) {
    long x = 180, y = 50, z = 2048;
    short angle = 370, s = 0;
    int file;

    if (loadboard("none.map", &x, &y, &z, &angle, &s) != -1 || mapversion != 6) return 107;
    initspritelists();
    if (insertsprite(1, 8) != 0 || insertsprite(0, 3) != 1) return 108;
    sprite[0].picnum = 17;
    sprite[1].picnum = 18;
    file = open("pair.map", 0x621, 0x180);
    if (file < 0 || close(file) || saveboard("pair.map", &x, &y, &z, &angle, &s)) return 109;
    file = open("pair.map", 0x200);
    if (file < 0 || filelength(file) != 26 + 2 * 37 + 8 * 32 + 2 * 43 || close(file))
        return 110;
    x = y = z = 0;
    numsectors = numwalls = angle = 0;
    sector[1].floorz = wall[7].nextsector = -1;
    sprite[0].picnum = sprite[1].picnum = 0;
    show2dsector[127] = show2dsprite[511] = show2dwall[1023] = 255;
    if (loadboard("pair.map", &x, &y, &z, &angle, &s) || remove("pair.map")) return 111;
    if (x != 180 || y != 50 || z != 2048 || angle != 370 || s != 1 ||
        numsectors != 2 || numwalls != 8 || sector[1].floorz != 4096 ||
        wall[7].nextsector || show2dsector[127] || show2dsprite[511] || show2dwall[1023])
        return 112;
    /* Status 3 was serialized first. Both intrusive lists must be rebuilt. */
    if (sprite[0].picnum != 18 || sprite[1].picnum != 17 || headspritestat[3] != 0 ||
        headspritestat[8] != 1 || headspritesect[0] != 0 || headspritesect[1] != 1 ||
        headspritestat[1024] != 2 || headspritesect[1024] != 2) return 113;
    return 0;
}

extern void setviewtotile(short, long, long);
extern void setviewback(void);
long setviewcnt, bakxsiz[16], bakysiz[16];
long bakwindowx1[16], bakwindowy1[16], bakwindowx2[16], bakwindowy2[16];
long bakvidoption[16], bakchainnumpages[16], bakframeplace[16];
short bakumost[16], bakdmost[16];

static int tile_views(void) {
    int i;
    chainnumpages = 2;
    vidoption = 7;
    setview(2, 1, 12, 6);
    startumost[2] = 5;
    startdmost[3] = 3;
    startumost[9] = 4;
    waloff[7] = (long)arena;
    setviewtotile(7, 6, 5);
    if (setviewcnt != 1 || chainnumpages || vidoption != 1 || frameplace != waloff[7] ||
        tilesizx[7] != 6 || tilesizy[7] != 5 || windowx2 != 4 || windowy2 != 5) return 114;
    for (i = 0; i <= 6; ++i) if (ylookup[i] != 5 * i) return 115;
    setviewback();
    /* Eleven copied bytes retain the first bounds but not column nine. */
    if (setviewcnt || vidoption != 7 || chainnumpages != 2 || frameplace != (long)pixels ||
        windowx1 != 2 || windowy1 != 1 || windowx2 != 12 || windowy2 != 6 ||
        startumost[2] != 5 || startdmost[3] != 3 || startumost[9] != 1 || ylookup[6] != 24)
        return 116;
    chainnumpages = 1;
    vidoption = 0;
    setviewtotile(7, 4, 6);
    setviewtotile(2, 7, 4);
    setviewback();
    if (setviewcnt != 1 || frameplace != waloff[7] || windowx2 != 5 || ylookup[7] != 42)
        return 117;
    setviewback();
    setviewback();
    if (setviewcnt || frameplace != (long)pixels || chainnumpages != 1 || ylookup[4] != 64)
        return 118;
    return 0;
}

extern void loadpalette(void);
extern void _nfree(void *);
unsigned char paletteloaded, *transluc, *globalpalwritten;

static int palettes(void) {
    static unsigned char data[768 + 512 + 255 * 128];
    int i, j, k;

    translucloaded = 0;
    loadpalette();
    if (!paletteloaded || translucloaded) return 119;
    paletteloaded = 0;
    data[0] = 12;
    data[767] = 37;
    data[768] = 123;
    data[1279] = 143;
    if (fixture("palette.dat", data, 1280)) return 120;
    loadpalette();
    if (remove("palette.dat") || numpalookups != 2 || translucloaded ||
        !palookup[0] || palookup[0][0] != 123 || palookup[0][511] != 143) return 121;
    _nfree(palookup[0]);
    palookup[0] = 0;
    for (k = 1280; k < sizeof(data); ++k) data[k] = k * 13 + (k >> 8);
    if (fixture("palette.dat", data, sizeof(data))) return 122;
    /* File availability alone must not bypass the loaded guard. */
    loadpalette();
    if (palookup[0]) return 123;
    paletteloaded = 0;
    globalpal = 3;
    loadpalette();
    if (remove("palette.dat") || !paletteloaded || !translucloaded || numpalookups != 2 ||
        !transluc || globalpal || !palookup[0] || globalpalwritten != palookup[0] ||
        palette[0] != 12 || palette[767] != 37) return 124;
    k = 1280;
    for (i = 0; i < 256; ++i) {
        if (transluc[257 * i] != i) return 125;
        for (j = i + 1; j < 256; ++j) {
            if (transluc[256 * i + j] != data[k] || transluc[256 * j + i] != data[k])
                return 126;
            ++k;
        }
    }
    _nfree(palookup[0]);
    _nfree(transluc);
    return 0;
}

extern int loadpics(const char *);
long artversion, numtiles, artsize, numtilefiles;

/* Two entries start at tile zero, with a gap before the last possible
 * tile. The second entry begins at an odd offset in the first file. */
static int art_index(void) {
    static const unsigned char first[] = {
        1,0,0,0, 0,16,0,0, 0,0,0,0, 1,0,0,0,
        3,0, 2,0, 1,0, 2,0, 0x12,0x34,0,0, 8,0,0,0,
        31,32,33, 25,26,27,28
    };
    static const unsigned char last[] = {
        1,0,0,0, 0,16,0,0, 255,15,0,0, 255,15,0,0,
        1,0, 5,0, 7,0,0,0, 91,92,93,94,95
    };
    unsigned char *p;
    int i;

    if (fixture("tiles000.art", first, sizeof(first)) ||
        fixture("tiles001.art", last, sizeof(last))) return 126;
    tilesizx[123] = tilesizy[123] = 7;
    picanm[123] = picsiz[123] = 33;
    for (i = 0; i < 512; ++i) gotpic[i] = 255;
    waloff[0] = waloff[1] = waloff[4095] = 0;
    if (loadpics("tiles000.art") || artversion != 1 || numtiles != 4096 ||
        numtilefiles != 2 || artsize != 12 || !pic || cachesize != 1048576 ||
        artfil != -1 || artfilnum != -1 || artfilplc) return 127;
    if (tilesizx[123] || tilesizy[123] || picanm[123] || picsiz[123] ||
        picsiz[0] != 1 || picsiz[1] != 0x11 || picsiz[4095] != 0x20 ||
        tilefilenum[0] || tilefilenum[1] || tilefilenum[4095] != 1 ||
        tilefileoffs[0] != 32 || tilefileoffs[1] != 35 || tilefileoffs[4095] != 24 ||
        picanm[0] != 0x3412 || picanm[1] != 8 || picanm[4095] != 7) return 128;
    for (i = 0; i < 512; ++i) if (gotpic[i]) return 129;

    loadtile(0);
    loadtile(1);
    if (artfilnum != 0 || artfilplc != 39 || !waloff[0] || !waloff[1]) return 130;
    p = (unsigned char *)waloff[0];
    if (p[0] != 31 || p[2] != 33) return 131;
    p = (unsigned char *)waloff[1];
    if (p[0] != 25 || p[3] != 28) return 132;
    loadtile(4095);
    if (artfilnum != 1 || artfilplc != 29 || !waloff[4095]) return 133;
    p = (unsigned char *)waloff[4095];
    if (p[0] != 91 || p[4] != 95) return 134;
    kclose(artfil);
    artfil = -1;
    _nfree((void *)pic);
    return remove("tiles000.art") || remove("tiles001.art") ? 135 : 0;
}

int main(void) {
    short dx = 1, dy = 2, buttons = 3;
    int result;
    numframes = totalclock = totalclocklock = 11;
    resettiming();
    if (numframes || totalclock || totalclocklock) return 31;
    /* Check every Q10 root against the midpoints between neighboring squares. */
    initksqrt();
    for (result = 0; result < 2048; ++result) {
        long root = sqrtable[result];
        long error = (unsigned long)root * root - ((unsigned long)result << 20);
        if (error > root || error < -root) return 94;
    }
    if (ksqrt(9) != 3 || ksqrt(-9) != 3 || ksqrt(4096) != 64) return 35;
    randomseed = 7;
    if (krand() != 148 || krand() != 3109) return 32;
    totalclocklock = 5;
    picanm[0] = 64 + 3;
    if (animateoffs(0, 0) != 1 || getangle(1, -1) != 1792) return 33;
    getmousevalues(&dx, &dy, &buttons);
    if (dx || dy || buttons) return 34;
    if ((result = sprite_lists()) != 0) return result;
    if ((result = rotation()) != 0) return result;
    if ((result = geometry()) != 0) return result;
    if ((result = movement()) != 0) return result;
    if ((result = heights()) != 0) return result;
    if ((result = transpose()) != 0) return result;
    if ((result = clipquad()) != 0) return result;
    if ((result = tiles()) != 0) return result;
    if ((result = display()) != 0) return result;
    if ((result = tile_views()) != 0) return result;
    if ((result = trace()) != 0) return result;
    if ((result = tables()) != 0) return result;
    if ((result = raster_tests(blend)) != 0) return result;
    if ((result = masked_column()) != 0) return result;
    if ((result = masked_wall()) != 0) return result;
    if ((result = tile_text()) != 0) return result;
    if ((result = visibility()) != 0) return result;
    if ((result = boards()) != 0) return result;
    if ((result = palettes()) != 0) return result;
    if ((result = art_index()) != 0) return result;
    puts("Build geometry, tiles, display and rasterizer passed");
    return 0;
}
