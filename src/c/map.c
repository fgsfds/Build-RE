#include <string.h>
#include "build95.h"

extern unsigned char show2dsector[];
extern unsigned char show2dwall[];
extern unsigned char show2dsprite[];
extern int ldMapZoom;
extern int lMapZoom;
extern short numsectors;
extern short initsect;
extern int nLocalPlayer;
extern short nPlayerTorch[];
extern short nFreeze;
extern int initx;
extern int inity;
extern short inita;

extern void drawoverheadmap(int x, int y, int zoom, int ang);

void InitMap(void) {
    memset(show2dsector, 0, 128);
    memset(show2dwall, 0, 1024);
    memset(show2dsprite, 0, 512);
    ldMapZoom = 64;
    lMapZoom = 1000;
}

void MarkSectorSeen(int nSector) {
    short s = (short)nSector;
    if (!(show2dsector[s >> 3] & (1 << (s & 7)))) {
        int w;
        int endw;
        show2dsector[s >> 3] |= (unsigned char)(1 << (s & 7));
        w = sector[s].wallptr;
        endw = w + sector[s].wallnum;
        for (; w < endw; w++) {
            show2dwall[w >> 3] |= (unsigned char)(1 << (w & 7));
        }
    }
}

void GrabMap(void) {
    int i;
    for (i = 0; i < numsectors; i++) {
        MarkSectorSeen(i);
    }
}

void UpdateMap(void) {
    if (sector[initsect].ceilingpal != 3 || nPlayerTorch[nLocalPlayer] != 0) {
        MarkSectorSeen(initsect);
    }
}

void DrawMap(void) {
    if (!nFreeze) {
        drawoverheadmap(initx, inity, lMapZoom, inita);
    }
}
