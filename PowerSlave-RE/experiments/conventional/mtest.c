/* The map owns the visibility rules and coordinates. Capture line calls
 * instead of selecting a video mode or loading a game level. */
#include "build95.h"
#include "player.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(expr) do { if (!(expr)) { puts(#expr); exit(1); } } while (0)

extern void InitMap(void);
extern void GrabMap(void);
extern void MarkSectorSeen(int);
extern void UpdateMap(void);
extern void DrawMap(void);
extern int lMapZoom, ldMapZoom;

signed char show2dsector[128], show2dwall[1024], show2dsprite[512];
int initx, inity, nLocalPlayer;
short initsect, inita, numsectors, nFreeze, nPlayerTorch[2];
short sintable[2048], tilesizx[3], tilesizy[3];
long xdim = 320, ydim = 200, yxaspect = 65536;
sectortype sector[10];
walltype wall[10];
spritetype sprite[5];
Player PlayerList[2];
#ifdef RELEASE_SEPT
short headspritesect[10], nextspritesect[5];
#else
short headspritestat[407], nextspritestat[5];
extern short bShowTowers;
#endif

typedef struct {
    long x1, y1, x2, y2;
    int color;
} MapLine;

static MapLine lines[16];
static int count;

void drawline256(long x1, long y1, long x2, long y2, int col) {
    MapLine *p;
    CHECK(count < 16);
    p = &lines[count++];
    p->x1 = x1 - (320L << 11);
    p->y1 = y1 - (200L << 11);
    p->x2 = x2 - (320L << 11);
    p->y2 = y2 - (200L << 11);
    p->color = col;
}

static void expect(int i, long x1, long y1, long x2, long y2, int color) {
    MapLine *p = &lines[i];
    CHECK(i < count && p->color == color);
    CHECK(p->x1 == x1 && p->y1 == y1 && p->x2 == x2 && p->y2 == y2);
}

static void visibility(void) {
    show2dsector[127] = show2dwall[1023] = show2dsprite[511] = -1;
    InitMap();
    CHECK(!show2dsector[127] && !show2dwall[1023] && !show2dsprite[511]);
    CHECK(lMapZoom == 1000 && ldMapZoom == 64);

    nLocalPlayer = 1;
    initsect = 7;
    sector[7].ceilingpal = 3;
    sector[7].wallptr = 7;
    sector[7].wallnum = 2;
    UpdateMap();
    CHECK(!show2dsector[0] && !show2dwall[0]);
    nPlayerTorch[1] = 1;
    UpdateMap();
    CHECK(show2dsector[0] == -128 && show2dwall[0] == -128 && show2dwall[1] == 1);
    show2dwall[1] = 0;
    MarkSectorSeen(7);
    CHECK(!show2dwall[1]);
    numsectors = 9;
    GrabMap();
    CHECK(show2dsector[0] == -1 && show2dsector[1] == 1);
}

static void scene(void) {
    InitMap();
    lMapZoom = 4;
    sintable[512] = 16384;
    inita = 1536;
    initx = 503;
    inity = 1024;
    PlayerList[1].nSprite = 2;
    sprite[2].z = 65536;
    numsectors = 2;
    sector[0].wallnum = 2;
    sector[0].floorz = sprite[2].z + (13L << 13);
    sector[1].wallptr = 2;
    sector[1].wallnum = 1;
    sector[1].floorz = sprite[2].z + (18L << 13);
    wall[0].nextsector = 1;
    wall[0].nextwall = 2;
    wall[0].point2 = 1;
    wall[0].x = initx - 3;
    wall[0].y = inity + 7;
    wall[1].nextwall = -1;
    wall[1].point2 = 0;
    wall[1].x = initx + 7;
    wall[1].y = inity - 3;
    wall[1].picnum = 2;
    tilesizx[2] = tilesizy[2] = 8;
    wall[2].nextwall = 0;
    wall[2].nextsector = 0;
    wall[2].point2 = 0;
    wall[2].x = wall[1].x;
    wall[2].y = wall[1].y;
    MarkSectorSeen(0);

    sprite[4].x = initx + 500;
    sprite[4].y = inity + 300;
#ifdef RELEASE_SEPT
    headspritesect[0] = 3;
    headspritesect[1] = -1;
    nextspritesect[3] = 4;
    nextspritesect[4] = -1;
    sprite[3].statnum = 119;
    sprite[4].statnum = 120;
#else
    CHECK(!bShowTowers);
    headspritestat[406] = 4;
    nextspritestat[4] = -1;
    bShowTowers = 1;
#endif
}

static void drawing(void) {
    int marker, x;
    nFreeze = 1;
    DrawMap();
    CHECK(!count);
    nFreeze = 0;
    DrawMap();
    CHECK(count == 8);
    expect(0, 0, -20480, 0, 20480, 24);
    expect(1, -20480, 0, 0, -20480, 24);
    expect(2, 20480, 0, 0, -20480, 24);
#ifdef RELEASE_SEPT
    expect(3, -3, 7, 7, -3, 98);
    marker = 152;
    sprite[4].statnum = 119;
#else
    expect(3, -3, 7, 7, -3, 99);
    marker = 170;
    bShowTowers = 0;
#endif
    expect(4, 7, -3, -3, 7, 98);
    for (x = -1; x <= 1; ++x) {
        expect(6 + x, 500 + x * 2048, 300 - 2048, 500 + x * 2048, 300 + 2048, marker);
    }

    /* At this angle summing the two products before shifting would
     * produce 5 for the first y coordinate instead of 4. */
    count = 0;
    inita = 1792;
    sintable[256] = 11585;
    sintable[1792] = -11585;
    lMapZoom = 3;
    DrawMap();
    CHECK(count == 5);
    expect(4, 2, -6, 2, 4, 98);

    count = 0;
    MarkSectorSeen(1);
    tilesizy[2] = 0;
    DrawMap();
#ifdef RELEASE_SEPT
    CHECK(count == 3);
#else
    CHECK(count == 4);
    expect(3, 2, -6, 2, 4, 99);
#endif
    count = 0;
    sector[1].floorz = sector[0].floorz;
    DrawMap();
    CHECK(count == 3);
    count = 0;
    wall[0].cstat = 16;
    DrawMap();
    CHECK(count == 4);
}

int main(void) {
    visibility();
    scene();
    drawing();
    puts("Map visibility, projection and markers passed");
    return 0;
}
