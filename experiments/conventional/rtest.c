/* Isolated synthetic world for the recording and save subsystems. */
#include <stdio.h>
#include "build95.h"
#include "record.h"
#include "save.h"

sectortype sector[1];
walltype wall[1];
spritetype sprite[4096];
short numsectors, numwalls, pskybits, inita, initsect, levelnum, brightness;
unsigned char parallaxtype;
long parallaxyoffs, visibility, initx, inity, initz;
long lPlayerXVel, lPlayerYVel, nPlayerDAng;
short headspritesect[1025], prevspritesect[4096], nextspritesect[4096];
short headspritestat[1025], prevspritestat[4096], nextspritestat[4096];
short startumost[1600], startdmost[1600], pskyoff[256];

#define TEST_LENGTH (RECORD_SIZE + 37)
static unsigned char samples[TEST_LENGTH];

static unsigned char sample(int i) {
    return (unsigned char)((i * 37) ^ 0xa5);
}

int main(void) {
    short count = 3;
    int i;

    numsectors = numwalls = 1;
    sector[0].floorz = 8192;
    wall[0].x = -1024;
    sprite[4095].extra = 17;
    initx = 0x01020304;
    levelnum = 7;

    for (i = 0; i < TEST_LENGTH; i++) samples[i] = sample(i);
    if (!OpenRecord("test.rec", &count)) return 1;
    if (!ExecRecord(samples, TEST_LENGTH) || !CloseRecord()) return 2;

    count = 0;
    for (i = 0; i < TEST_LENGTH; i++) samples[i] = 0;
    if (!OpenRecord("test.rec", &count) || count != 3) return 3;
    if (!ExecRecord(samples, TEST_LENGTH)) return 4;
    for (i = 0; i < TEST_LENGTH; i++) if (samples[i] != sample(i)) return 5;
    if (ExecRecord(samples, 1) || !CloseRecord()) return 6;

    initx = sector[0].floorz = wall[0].x = 0;
    sprite[4095].extra = 0;
    lPlayerXVel = lPlayerYVel = nPlayerDAng = 10;
    if (!loadgame(0) || initx != 0x01020304 || sector[0].floorz != 8192 ||
        wall[0].x != -1024 || sprite[4095].extra != 17) return 7;
    if (lPlayerXVel || lPlayerYVel || nPlayerDAng) return 8;
    if (loadgame(-1) || savegame(10)) return 9;
    puts("Recording and save round trip passed");
    return 0;
}
