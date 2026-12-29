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
spritetype tsprite[2];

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
    puts("Sequence loading, drawing and sound passed");
    return 0;
}
