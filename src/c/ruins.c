#include <string.h>
#include "build95.h"

extern int moveframes;
extern void *vcrfp;
extern int nLocalPlayer;
extern char sPlayerInput[];
extern short nScreenWidth;
extern short nScreenHeight;
extern short bHiRes;
extern unsigned char loadtilelockmode;
extern short overscanindex;
extern int numpages;

extern int fwrite(const void *ptr, int size, int n, void *fp);
extern void loadtile(int tilenum);
extern void DoKenTest(void);
extern void changespritesect(short spr, short sect);
extern void clearview(int color);
extern void nextpage(void);

void DebugOut(const char *fmt, ...) {
}

int GetStringWidth(const char *s) {
    return strlen(s) << 3;
}

void WritePlaybackInputs(void) {
    fwrite(&moveframes, 1, 4, vcrfp);
    fwrite(sPlayerInput + nLocalPlayer * 32, 1, 32, vcrfp);
}

void SetHiRes(void) {
    nScreenWidth = 640;
    nScreenHeight = 400;
    bHiRes = 1;
}

void LockEnergyTiles(void) {
    loadtilelockmode = 1;
    loadtile(3603);
    loadtile(3604);
    loadtile(3605);
    loadtilelockmode = 0;
}

void mychangespritesect(short spr, short sect) {
    DoKenTest();
    changespritesect(spr, sect);
    DoKenTest();
}

void EraseScreen(short color) {
    int i;
    if (color == -1) {
        color = overscanindex;
    }
    for (i = 0; i < numpages; i++) {
        clearview(color);
        nextpage();
    }
}
