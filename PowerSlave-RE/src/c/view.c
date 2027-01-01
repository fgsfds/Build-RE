#include "build95.h"
#include "player.h"
#include "runlist.h"

extern int nLocalPlayer;
extern short besttarget;
extern short nCreepyTimer;
extern short sintable[];
extern int GetSpriteHeight(int nSprite);
extern long cansee(long x1, long y1, long z1, short sect1,
                   long x2, long y2, long z2, short sect2);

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

/* Both background routines share the register pops at the end of
 * analyzesprites. Target selection is still outside C coverage. */
void analyzesprites(void) {
    short player = PlayerList[nLocalPlayer].nSprite;
    int bestError = 20;
    int bestDistance = 30000;
    spritetype *s = &sprite[player];
    short i = spritesortcnt;
    short index, sectorNum;
    int x, y, z;
    short angle;

    besttarget = -1;
    x = s->x;
    y = s->y;
    z = (int)((unsigned)s->z - GetSpriteHeight(player) / 2);
    sectorNum = s->sectnum;
    angle = (2048 - s->ang) & 2047;

    while (--i >= 0) {
        index = tsprite[i].owner;
        s = &sprite[index];
        if (s->statnum > 0) {
            SignalRun((short)(s->lotag - 1), 0x90000 | i);
            if (s->statnum < 150 && (s->cstat & 0x101) && index != player) {
                int dx = (int)((unsigned)s->x - x);
                int dy = (int)((unsigned)s->y - y);
                int cosine = sintable[(angle + 512) & 2047];
                int sine = sintable[angle];
                int depth = (int)((unsigned)dx * cosine - (unsigned)dy * sine) >> 14;
                int offset = (int)((unsigned)dy * cosine + (unsigned)dx * sine) >> 14;
                int error;

                /* Rank targets by forward distance and lateral error. */
                if (depth < 0)
                    depth = -depth;
                if (depth) {
                    if (offset < 0)
                        offset = -offset;
                    error = (offset << 5) / depth;
                    if (depth < 1000 && depth < bestDistance && error < 10) {
                        besttarget = index;
                        bestError = error;
                        bestDistance = depth;
                    } else if (depth < 30000) {
                        int diff = bestError - error;
                        if (diff > 3 || (depth < bestDistance && (diff < 0 ? -diff : diff) < 5)) {
                            bestError = error;
                            bestDistance = depth;
                            besttarget = index;
                        }
                    }
                }
            }
        }
    }

    if (besttarget != -1) {
        s = &sprite[besttarget];
        nCreepyTimer = 450;
        if (!(short)cansee(x, y, z, sectorNum, s->x, s->y,
                           (int)((unsigned)s->z - GetSpriteHeight(besttarget)), s->sectnum))
            besttarget = -1;
    }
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
    short nTileOffset = 0;
    int xPos;

    for (xPos = 0; xPos < nScreenWidth; xPos += tileX) {
        overwritesprite(xPos, 0, (short)(nBackgroundPic + nTileOffset), -32, 0, 0);
        nTileOffset = (nTileOffset == 0);
    }
}

void RefreshBackground(void) {
    short nTileOffset = 0;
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
