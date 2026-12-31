/* Exercise the HUD with a four-column mask and a synthetic two-player session. */
#include "build95.h"
#include "cache1d.h"
#include "player.h"
#include "sequence.h"
#include "status.h"
#include "hud.h"

extern int puts(const char *);
extern void exit(int);
extern int strcmp(const char *, const char *);
#define CHECK(test) do { if (!(test)) { puts(#test); exit(1); } } while (0)

StatusAnimEntry StatusAnim[50];
StatusItems nItemSeqOffset;
unsigned char StatusAnimsFree[50], StatusAnimFlags[50];
short nAnimsFree, nFirstAnim, nLastAnim, numpages;
short nStatusSeqOffset, nMagicLevel, nHealthLevel, nMeterRange;
int magicperline, healthperline, airperline, nAirFrames;
short airframe, airpages;
int nCounter, nCounterDest;
short nDigit[3], ammopages, ammodelay;
short nItemSeq, nItemAltSeq, nItemFrame, nItemFrames;
short nScreenHeight, startdmost[12], statusmask[12];
short nItemMagic[8], nPlayerItem[8], nPlayerLives[8];
int nLocalPlayer;
short message_timer, screensize, nScreenWidth, textpages, barpages;
char message_text[80];
short nHealthFrames, nMagicFrames, nHealthFrame, nMagicFrame;
short tilesizy[16], statusx, statusy, nMaskY, bHiRes;
int totalmoves;
short bFullScreen, bCoordinates, lastfps, inita;
short nViewLeft, nViewTop, nViewRight, nViewBottom;
int nNetTime, nNetPlayerCount;
short nTotalPlayers, nPlayerScore[8];
volatile long totalclock;
short bHolly, nSnakeCam;
char sHollyStr[] = "PC";
Player PlayerList[8];
spritetype sprite[3];
short SeqOffsets[27], SeqSize[256];

static int opened, reads, moves, draws, clips, writes, prints, texts;

void bail2dos(const char *fmt, ...) {
    puts(fmt);
    exit(1);
}

long kopen4load(const char *name, char search) {
    CHECK(search == 1 && !strcmp(name, "status.msk"));
    CHECK(!reads);
    return opened ? 28 : 0;
}

long kread(long handle, void *buffer, long length) {
    short *out = buffer;
    CHECK(handle == 28 && reads < 3);
    if (reads < 2) {
        CHECK(length == 2);
        *out = reads ? 99 : 8;
    } else {
        CHECK(length == 8);
        out[0] = 200;
        out[1] = 130;
        out[2] = 69;
        out[3] = 199;
    }
    ++reads;
    return length;
}

void kclose(long handle) {
    CHECK(handle == 28 && reads == 3);
    ++reads;
}

static void mask(void) {
    int i, scale;
    nScreenWidth = 10;
    nScreenHeight = 300;
    statusmask[10] = 77;
    LoadStatus();
    CHECK(!reads && nMaskY == 300);
    for (i = 0; i < 10; i++)
        CHECK(statusmask[i] == 300);
    opened = 1;
    for (scale = 1; scale <= 2; ++scale) {
        bHiRes = scale - 1;
        reads = 0;
        LoadStatus();
        CHECK(reads == 4 && nMaskY == 103 && statusmask[10] == 77);
        for (i = 0; i < 10; ++i) {
            int ix = i / scale;
            CHECK(statusmask[i] == (ix == 1 ? 195 : ix == 2 ? 103 : ix == 3 ? 298 : 300));
        }
    }
}

short GetSeqPicnum(short seq, short offset, short frame) {
    CHECK(seq == 26 && offset == 1 && frame == 0);
    return 5;
}

void MoveSequence(short spr, short seq, short frame) {
    CHECK(spr == -1 && seq == 60 + moves && frame == 1);
    ++moves;
}

void DrawStatusSequence(short seq, short frame, short y) {
    static const unsigned char order[] = { 10, 11, 10, 11, 0, 128, 127, 1, 129, 125,
                                          130, 131, 5, 133, 35, 44, 45, 46 };
    CHECK(draws < sizeof(order) && seq == order[draws] + 50);
    switch (draws++) {
    case 0: case 2: CHECK(!frame && !y); break;
    case 1: case 3: CHECK(frame == 1 && !y); break;
    case 7: CHECK(frame == 2 && y == 18); break;
    case 8: CHECK(frame == 1 && y == 15); break;
    case 12: CHECK(frame == 3 && !y); break;
    case 13: CHECK(frame == 6 && !y); break;
    case 14: CHECK(frame == 7 && !y); break;
    case 15: CHECK(frame == 21 && !y); break;
    case 16: CHECK(frame == 9 && !y); break;
    case 17: CHECK(frame == 27 && !y); break;
    default: CHECK(!frame && !y);
    }
}

static void animations(void) {
    int a, b;
    nScreenWidth = 640;
    nScreenHeight = 480;
    numpages = 2;
    SeqOffsets[26] = 50;
    tilesizy[5] = 20;
    SeqSize[51] = 3;
    SeqSize[179] = 4;
    SeqSize[183] = 10;
    SeqSize[60] = SeqSize[61] = 2;
    InitStatus();
    CHECK(nAnimsFree == 50 && nItemSeq == -1);
    CHECK(nHealthFrames == 3 && nMagicFrames == 4 && airperline == 10);
    a = BuildStatusAnim(10, 16);
    b = BuildStatusAnim(11, 0);
    CHECK(a == 49 && b == 48 && nFirstAnim == a && nLastAnim == b);
    StatusAnim[a].nFrame = StatusAnim[b].nFrame = 1;
    MoveStatusAnims();
    CHECK(moves == 2 && !StatusAnim[a].nFrame && StatusAnim[b].nFrame == 1);
    DrawStatusAnims();
    CHECK(nAnimsFree == 48 && StatusAnim[b].nPage == 1);
    DrawStatusAnims();
    CHECK(draws == 4 && nLastAnim == a && nAnimsFree == 49);
    CHECK(StatusAnim[a].nPrevAnim == -1 && StatusAnim[a].nPage == 2);
    DestroyStatusAnim(a);
    CHECK(nFirstAnim == -1 && nLastAnim == -1 && nAnimsFree == 50);
}

static void counters(void) {
    SetCounterImmediate(100);
    SetCounter(130);
    ammodelay = 2;
    ammopages = 0;
    StatusMessage(7, "test %d", 8);
    textpages = 0;
    screensize = 200;
    MoveStatus();
    CHECK(message_timer == 3 && !textpages && !ammopages && ammodelay == 1);
    MoveStatus();
    CHECK(!message_timer && textpages == 2 && ammopages == 2);
    CHECK(nDigit[0] == 1 && nCounter == 100 && ammodelay == 1);
    MoveStatus();
    MoveStatus();
    CHECK(nDigit[0] == 3 && nCounter == 101);
    SetCounter(300);
    MoveStatus();
    CHECK(nCounter == 200 && nDigit[2] == 6 && !nDigit[1] && !nDigit[0]);
    SetCounter(99);
    MoveStatus();
    CHECK(nCounter == 149 && nDigit[0] == 27);
    SetCounterImmediate(100);
    SetCounter(99);
    ammodelay = 1;
    MoveStatus();
    CHECK(nCounter == 100 && nDigit[0] == 29 && nDigit[1] == 29 && nDigit[2] == 2);
    SetCounterImmediate(99);
    SetCounter(100);
    ammodelay = 1;
    MoveStatus();
    CHECK(nCounter == 99 && nDigit[0] == 28 && nDigit[1] == 28 && nDigit[2] == 1);
    SetCounterImmediate(739);
    nItemSeq = 5;
    SeqSize[55] = 5;
    SeqSize[56] = 1;
    nItemFrames = 1;
    totalmoves = 32;
    MoveStatus();
    CHECK(nItemSeq == 6 && nItemAltSeq == 1 && !nItemFrame && ammodelay == 3);
    MoveStatus();
    CHECK(nItemSeq == 5 && !nItemAltSeq && nItemFrames == 5);
    nItemSeq = 67;
    nItemFrame = 4;
    nPlayerItem[0] = -1;
    MoveStatus();
    CHECK(nItemSeq == -1);
}

void NoClip(void) {
    CHECK(!(clips & 1));
    ++clips;
}

void Clip(void) {
    CHECK(clips & 1);
    ++clips;
}

void overwritesprite(int x, int y, int tile, int shade, int stat, int pal) {
    int i = writes++ & 1;
    CHECK(x == (i + 1) * 106 && y == 7 && tile == 3593 + i);
    CHECK(!shade && stat == 3 && !pal);
}

int MyGetStringWidth(const char *s) {
    int n = 0;
    while (*s++)
        ++n;
    return n * 6;
}

#ifdef RELEASE_EU
#define WIDTH 320
#define TIMER_Y 25
#define OVER_Y 100
#else
#define WIDTH 640
#define OVER_Y 205
#ifdef RELEASE_SEPT
#define TIMER_Y 22
#else
#define TIMER_Y 36
#endif
#endif

int myprintext(short x, short y, const char *s, short shade) {
    switch (prints++) {
    case 0: case 3: case 6:
        CHECK(x == 100 && y == 4 && !strcmp(s, "-7"));
#ifdef RELEASE_SEPT
        CHECK(shade == 127);
#else
        CHECK(shade == -100);
#endif
        break;
    case 1: case 4: case 7:
        CHECK(x == 206 && y == 4 && !strcmp(s, "91"));
        CHECK(shade == (totalclock == 120 ? -100 : 127));
        break;
    case 2:
        CHECK(x == WIDTH / 2 - 12 && y == TIMER_Y && !strcmp(s, "1.01") && !shade);
        break;
    case 5:
        CHECK(x == WIDTH / 2 - 27 && y == OVER_Y && !strcmp(s, "GAME OVER") && !shade);
        break;
    default: CHECK(0);
    }
    return 0;
}

void printext(long x, long y, const unsigned char *buffer, short tile, unsigned char color) {
    const char *s = (const char *)buffer;
    CHECK(tile == 159 && color == 255);
    switch (texts++) {
    case 0: CHECK(x == 620 && y == 21 && !strcmp(s, "32")); break;
    case 1: CHECK(x == 305 && y == 22 && !strcmp(s, "X -64")); break;
    case 2: CHECK(x == 305 && y == 31 && !strcmp(s, "Y 65320")); break;
    case 3: CHECK(!x && !y && !strcmp(s, "HOLLY: PC")); break;
    case 4: CHECK(!x && !y && !strcmp(s, "S E R P E N T   C A M")); break;
    case 5: CHECK(!x && !y && !strcmp(s, "test 8")); break;
    default: CHECK(0);
    }
}

static void display(void) {
    barpages = airpages = ammopages = 2;
    nNetTime = 1802;
    nHealthFrame = 2;
    nHealthLevel = 18;
    nMagicFrame = 1;
    nMagicLevel = 15;
    nItemSeq = 5;
    nItemFrame = 3;
    airframe = 6;
    inita = 1701;
    bCoordinates = bHolly = 1;
    nViewLeft = 11;
    nViewRight = 600;
    nViewTop = 21;
    nViewBottom = 399;
    lastfps = 32;
    nLocalPlayer = 1;
    PlayerList[1].nSprite = 2;
    sprite[2].x = -64;
    sprite[2].y = 65320;
    nNetPlayerCount = nTotalPlayers = 2;
    nPlayerScore[0] = -7;
    nPlayerScore[1] = 91;
    DrawStatus();
    CHECK(draws == 18 && texts == 4 && clips == 4 && prints == 3 && writes == 2);
    CHECK(!nHealthFrame && nMagicFrame == 2 && airpages == 1 && barpages == 1 && ammopages == 1);
    CHECK(nNetTime == 1802 && nItemSeqOffset.score[0] == -7 && nItemSeqOffset.score[1] == 91);
    CHECK(nItemSeqOffset.expires[0] == 30 && nItemSeqOffset.expires[1] == 30);

    nNetTime = bHolly = bCoordinates = 0;
    totalclock = 30;
    nItemSeqOffset.expires[1] = 31;
    DrawStatus();
    CHECK(!nItemSeqOffset.expires[0] && nItemSeqOffset.expires[1] == 31);
    CHECK(draws == 18 && texts == 5 && clips == 6 && prints == 6 && writes == 4);

    bFullScreen = 1;
    totalclock = 120;
    nSnakeCam = nNetTime = -1;
    StatusMessage(20, "test %d", 8);
    DrawStatus();
    CHECK(!nItemSeqOffset.expires[1]);
    CHECK(draws == 18 && texts == 6 && clips == 8 && prints == 8 && writes == 6);
}

int main(void) {
    mask();
    animations();
    counters();
    display();
    puts("HUD mask, animations, inventory, counter and scoreboard checks passed");
    return 0;
}
