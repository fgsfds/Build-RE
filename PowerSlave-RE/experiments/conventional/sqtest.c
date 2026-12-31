/* Synthetic sequence metadata and capture callbacks. No game data or devices. */
#include "build95.h"
#include "sequence.h"
#include "sound.h"
#include "trigdat.h"

extern int puts(const char *);
extern void exit(int);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

enum { FILES = 78, SLOTS = 80 };
const char *SeqNames[FILES];
short chunks, sequences;
short SeqBase[SLOTS], SeqOffsets[SLOTS], SeqSize[SLOTS];
short FrameBase[SLOTS], FrameSize[SLOTS], FrameFlag[SLOTS], FrameSound[SLOTS];
short ChunkPict[SLOTS], ChunkXpos[SLOTS], ChunkYpos[SLOTS], ChunkFlag[SLOTS];
short nPilotLightBase, nPilotLightFrame, nPilotLightCount;
short nShadowPic, nShadowWidth, nFlameHeight, nBackgroundPic, nFontFirstChar;
short tilesizx[SLOTS], tilesizy[SLOTS];
long picanm[SLOTS];
int laststatusx, laststatusy;
short laststatustile, bHiRes;
int nLocalPlayer, initx, inity;
short nPlayerViewSect[2], nPlayerInvisible[2];
unsigned short SectFlag[2];
long nPlayerDAng, windowx1, windowy1, windowx2, windowy2;
spritetype tsprite[6], sprite[3];
sectortype sector[2];
int initz, nCamerax, nCameray, spritesortcnt, nNetPlayerCount;
short eyelevel[2];

static char names[FILES][2];
static int loaded, draws, rotations, local, spatial;
static int px, py, tile, shade, stat, pal;

short ReadSequence(const char *name)
{
    int i = sequences;
    CHECK(i < FILES && name == names[i]);
    CHECK(SeqOffsets[i] == i);
    SeqBase[i] = FrameBase[i] = i;
    SeqSize[i] = FrameSize[i] = 1;
    ChunkPict[i] = i + 1;
    ++sequences;
    return 1;
}

void loadtile(int pic)
{
    CHECK(pic == loaded + 1);
    ++loaded;
}

void overwritesprite(int x, int y, int pic, int color, int flags, int palette)
{
    ++draws;
    px = x;
    py = y;
    tile = pic;
    shade = color;
    stat = flags;
    pal = palette;
}

void rotatesprite(int x, int y, int zoom, short angle, short pic,
                  signed char color, char palette, int flags,
                  int x1, int y1, int x2, int y2)
{
    CHECK(x == (151L << 16) && y == (111L << 16) && zoom == 65536);
    CHECK(angle == 2040 && color == -127 && palette == 1 && flags == 2);
    CHECK(pic == 8 && x1 == 1 && y1 == 2 && x2 == 318 && y2 == 197);
    ++rotations;
}

short D3PlayFX(int sound, int who)
{
    CHECK(sound == 0x820f && who == 5);
    ++spatial;
    return 0;
}

void PlayLocalSound(int sound, short pitch)
{
    CHECK(sound == 0x820f && pitch == 0);
    ++local;
}

/* The base frame controls lighting, even when a different direction
 * supplies the tile and the chunk list. The shadow reuses the input. */
static short plot(short angle, short flags, short ownerStatus, short cstat,
                  int players, long floor, long z)
{
    spritetype *s = &tsprite[1];
    nCamerax = 143;
    nCameray = -37;
    s->x = 43;
    s->y = -37;
    s->z = z;
    s->owner = 2;
    s->sectnum = 1;
    s->statnum = 37;
    s->ang = angle;
    s->cstat = cstat;
    s->xrepeat = 51;
    s->yrepeat = 28;
    s->shade = 7;
    s->pal = 13;
    s->picnum = 19;
    sprite[2].statnum = ownerStatus;
    sector[1].floorz = floor;
    nNetPlayerCount = players;
    spritesortcnt = 3;
    return PlotSequence(1, 10, 2, flags);
}

static void testPlot(void)
{
    spritetype *first = &tsprite[3];
    spritetype *last = &tsprite[4];
    spritetype *shadow = &tsprite[1];
    int i;

    nLocalPlayer = 1;
    eyelevel[1] = -100;
    initz = 9000;
    nShadowPic = 33;
    nShadowWidth = 10;
    tsprite[2].picnum = 287;
    tsprite[5].owner = 143;

    for (i = 0; i < 8; ++i) {
        SeqBase[10 + i] = 20 + 2 * i;
        FrameBase[22 + 2 * i] = 40 + 2 * i;
        FrameSize[22 + 2 * i] = 1;
        FrameFlag[22 + 2 * i] = 0;
        ChunkPict[40 + 2 * i] = 50 + i;
        tilesizx[50 + i] = 30;
    }
    FrameFlag[22] = 4;
    FrameSize[24] = 2;
    ChunkPict[43] = 67;
    ChunkFlag[42] = 1;
    ChunkXpos[42] = -9;
    ChunkYpos[42] = 11;
    ChunkXpos[43] = 10;
    ChunkYpos[43] = -3;
    CHECK(plot(128, 0, 108, 257, 0, 9000, 6952) == 51);
    CHECK(spritesortcnt == 5 && first->statnum == 102 && last->statnum == 101);
    CHECK(first->picnum == 51 && first->shade == -93 && first->pal == 13);
    CHECK(first->cstat == 389 && first->xoffset == -9 && first->yoffset == -11);
    CHECK(last->picnum == 67 && last->cstat == 385 && last->shade == -93);
    CHECK(last->xoffset == -10 && last->yoffset == 3 && last->owner == 2);
    CHECK(last->ang == 128 && last->sectnum == 1 && last->pal == 13);
    CHECK(last->x == 43 && last->y == -37 && last->z == 6952);
    CHECK(last->xrepeat == 51 && last->yrepeat == 28);
    CHECK(shadow->owner == 2 && shadow->statnum == -3 && shadow->picnum == 33);
    CHECK(shadow->z == 9001 && shadow->cstat == 34 && !shadow->pal);
    CHECK(shadow->xrepeat == 94 && shadow->yrepeat == 94);

    CHECK(plot(127, 0x100, 108, 1, 0, 8900, 0) == 50);
    CHECK(first->statnum == -2 && spritesortcnt == 4 && shadow->owner == -1);
    CHECK(plot(1919, 0, 108, 0, 0, 9000, 0) == 57);
    CHECK(shadow->owner == -1 && shadow->picnum == 19);
    CHECK(plot(1920, 0, 100, 256, 1, 9000, 0) == 50 && shadow->owner == -1);
    CHECK(plot(512, 1, 100, 256, 0, 8901, -200000) == 50);
    CHECK(shadow->xrepeat == 1 && shadow->yrepeat == 1 && shadow->z == 8902);
    for (i = 0; i < 8; ++i)
        CHECK(plot((short)(i * 256), 0, 108, 0, 0, 9000, 0) == 50 + i);

    FrameSize[22] = 0;
    first->statnum = 78;
    CHECK(plot(0, 1, 108, 0, 0, 9000, 0) == 50);
    CHECK(spritesortcnt == 3 && first->statnum == 78 && shadow->owner == -1);
    CHECK(tsprite[2].picnum == 287 && tsprite[5].owner == 143);
}

int main(void)
{
    int i;
    for (i = 0; i < FILES; ++i) {
        names[i][0] = i + 1;
        SeqNames[i] = names[i];
    }
    tilesizx[33] = 45;
    tilesizy[39] = 70;
    picanm[70] = picanm[71] = 0x12345678;
    LoadSequences();
    CHECK(sequences == FILES && nShadowPic == 33 && nShadowWidth == 45);
    CHECK(nFlameHeight == 70 && nBackgroundPic == 59 && nFontFirstChar == 70);
    CHECK(picanm[70] == 0x12000078 && picanm[71] == 0x12345678);
    CHECK(nPilotLightBase == 7 && nPilotLightCount == 1 && nPilotLightFrame == 0);
    chunks = FILES;
    precacheanims();
    CHECK(loaded == FILES);

    SeqOffsets[1] = 3;
    CHECK(GetFirstSeqPicnum(1) == 4 && GetSeqPicnum(1, 1, 2) == 7);
    CHECK(GetSeqPicnum2(4, 2) == 7);
    initx = inity = 100;
    tsprite[1].ang = 512;
    ChunkXpos[5] = 6;
    ChunkYpos[5] = 9;
    CHECK(SpriteSequence(1, 4, 0) == 6);
    CHECK(tsprite[1].xoffset == -6 && tsprite[1].yoffset == -9);
    ChunkFlag[5] = 1;
    CHECK(SpriteSequence(1, 4, 0) == 6);
    CHECK(tsprite[1].xoffset == 6 && tsprite[1].cstat == 4);

    nLocalPlayer = 1;
    FrameSize[5] = 2;
    FrameFlag[5] = 4;
    ChunkFlag[6] = 3;
    ChunkXpos[6] = -3;
    ChunkYpos[6] = 2;
    bHiRes = 1;
    DrawStatusSequence(4, 1, -7);
    CHECK(draws == 2 && px == 157 && py == 95 && stat == 27 && tile == 7);
    CHECK(laststatusx == px && laststatusy == py && laststatustile == tile);
    DrawSequenceT(4, 1);
    CHECK(draws == 4 && py == 102 && stat == 29 && shade == 0);
    FillSequence(4, 1);
    CHECK(draws == 6 && stat == 25 && shade == -63);
    nPlayerInvisible[1] = 1;
    CHECK(GetFrameFlag(4, 1) == 4);
    CHECK(DrawGunSequence(4, 1, 10, -10, 2, 5) == 4);
    CHECK(draws == 8 && px == 167 && py == 92 && shade == -100 && stat == 31 && pal == 5);
    FrameSize[5] = 0;
    DrawStatusSequence(4, 1, 0);
    CHECK(draws == 8);

    nPlayerViewSect[1] = 1;
    SectFlag[1] = 0x2000;
    DrawPilotLightSeq(3, 4);
    CHECK(!rotations);
    SectFlag[1] = 0;
    nPlayerDAng = 1;
    windowx1 = 1;
    windowy1 = 2;
    windowx2 = 318;
    windowy2 = 197;
    ChunkXpos[7] = -12;
    ChunkYpos[7] = 7;
    DrawPilotLightSeq(3, 4);
    CHECK(rotations == 1);

    FrameSound[5] = -1;
    MoveSequence(5, 4, 1);
    MoveSequence(-1, 4, 1);
    CHECK(!local && !spatial);
    FrameSound[5] = (short)0x820f;
    CHECK(GetFrameSound(4, 1) == (short)0x820f);
    MoveSequence(5, 4, 1);
    MoveSequence(-1, 4, 1);
    CHECK(local == 1 && spatial == 1);
    testPlot();
    puts("Sequence loading, drawing, shadows and sound passed");
    return 0;
}
