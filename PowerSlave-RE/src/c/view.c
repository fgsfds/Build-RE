#include "build95.h"

extern short xdim;
extern short screensize;
extern short overscanindex;
extern unsigned char kenpal[];
extern short numpages;
extern short screenpage;
extern short nBackgroundPic;
extern short tilesizx[];
extern short tilesizy[];
extern short nScreenWidth;
extern short nScreenHeight;
extern short nViewLeft;
extern short nViewTop;
extern short nViewRight;
extern short nViewBottom;
extern short nViewy;
extern short bFullScreen;
extern short nOldViewLeft;
extern short nOldViewTop;
extern short nOldViewRight;
extern short nOldViewBottom;
extern short bOldFullScreen;
extern short barpages;
extern short bgpages;
extern short bClip;

extern int spritesortcnt;
extern spritetype tsprite[];
extern long waloff[];
extern int printf(const char *fmt, ...);

extern void *memset(void *dst, int c, unsigned int n);
extern void MySetPalette(void *pal);
extern void EraseScreen(int color);
extern void setgamemode(void);
extern void DoOverscanSet(int idx);
extern void LoadStatus(void);
extern void overwritesprite(int x, int y, int tilenum, int shade, int stat, int dapalnum);
extern void setview(int x1, int y1, int x2, int y2);
extern void MaskStatus(void);

void InitView(void) {
    screensize = xdim;
}

void ResetView(void) {
    unsigned char pal[768];
    memset(pal, 0, 768);
    MySetPalette(pal);
    EraseScreen(0);
    setgamemode();
    MySetPalette(pal);
    DoOverscanSet(overscanindex);
    EraseScreen(overscanindex);
    MySetPalette(kenpal);
    LoadStatus();
    screenpage = numpages;
}

void SetView1(void) {
    if (screenpage > 0) {
        screenpage--;
    }
}

void SetView2(void) {
}

void FlushMessageLine(void) {
    short tileX = tilesizx[nBackgroundPic];
    int nTileOffset = 0;
    int xPos = 0;

    while (xPos < nScreenWidth) {
        overwritesprite(xPos, 0, (short)(nBackgroundPic + nTileOffset), -32, 0, 0);
        nTileOffset = (nTileOffset == 0);
        xPos += tileX;
    }
}

void RefreshBackground(void) {
    int nTileOffset = 0;
    short tileX = tilesizx[nBackgroundPic];
    short tileY = tilesizy[nBackgroundPic];
    int y;

    setview(0, 0, nScreenWidth - 1, nScreenHeight - 1);
    MaskStatus();

    for (y = 0; y < nScreenHeight; y += tileY) {
        int x;
        for (x = 0; x < nScreenWidth; x += tileX) {
            overwritesprite(x, y, (short)(nBackgroundPic + nTileOffset), -32, 0, 0);
            nTileOffset = (nTileOffset == 0);
        }
    }

    setview(nViewLeft, nViewTop, nViewRight, nViewBottom);
}

void PushScreenSettings(void) {
    nOldViewLeft = nViewLeft;
    nOldViewRight = nViewRight;
    nOldViewTop = nViewTop;
    nOldViewBottom = nViewBottom;
    bOldFullScreen = bFullScreen;
}

void PopScreenSettings(void) {
    nViewLeft = nOldViewLeft;
    nViewRight = nOldViewRight;
    nViewTop = nOldViewTop;
    nViewBottom = nOldViewBottom;
    bFullScreen = bOldFullScreen;
}

void MySetView(int x1, int y1, int x2, int y2) {
    if (!bFullScreen) {
        MaskStatus();
    }

    nViewLeft = x1;
    nViewTop = y1;
    nViewRight = x2;
    nViewBottom = y2;

    setview(x1, y1, x2, y2);

    nViewy = y1;
    barpages = numpages;
    bgpages = numpages;
}

void NoClip(void) {
    setview(0, 0, nScreenWidth - 1, nScreenHeight - 1);
    bClip = 0;
}

void Clip(void) {
    setview(nViewLeft, nViewTop, nViewRight, nViewBottom);
    if (!bFullScreen) {
        MaskStatus();
    }
    bClip = 1;
}

void TestLava(const char *where) {
    int i;
    short n;

    if (!spritesortcnt) {
        n = 5;
    } else {
        n = (short)spritesortcnt;
    }
    /* The diagnostic examines one more slot for every lava sprite it
     * logs. The sorted list needs space for those trailing slots. */
    for (i = 0; i < (int)n; i++) {
        short pic = tsprite[i].picnum;
        if ((int)pic == 2651) {
            printf("%s: Lava sprite on screen (picnum=%d loc=%d)\n", where, pic, (int)waloff[pic]);
            n++;
        }
    }
}
