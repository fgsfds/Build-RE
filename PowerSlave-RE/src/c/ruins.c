#include <string.h>
#include "build95.h"
#include "sound.h"
#include "sequence.h"

extern int _toupper(int c);

typedef struct {
    short field_0;
    short field_2;
    short nRun;
    short nSprite;
    short field_8;
    short field_a;
    short field_c;
    short field_e;
} RaStruct;

extern int moveframes;
extern int totalclock;
extern short bInMove;
extern void *debugfp;
extern short fps;
extern short lastfps;
extern short nCDTrackLength;
extern void *vcrfp;
extern short bPlayback;
extern short besttarget;
extern short nFirstPassword, nPasswordCount;
extern short nCodeMin, nCodeMax, nCodeIndex;
extern long visibility;
extern int deletesprite(short spr);
extern RaStruct Ra[];
extern int nLocalPlayer;
extern char sPlayerInput[];
extern short nScreenWidth;
extern short nScreenHeight;
extern short nViewLeft;
extern short nViewTop;
extern short nViewRight;
extern short nViewBottom;
extern short bHiRes;
extern unsigned char loadtilelockmode;
extern short overscanindex;
extern int numpages;
extern short tilesizx[];
extern short tilesizy[];
extern long waloff[];
extern unsigned char cinemapal[];
extern unsigned char kenpal[];

extern int fwrite(const void *ptr, int size, int n, void *fp);
extern int fread(void *ptr, int size, int n, void *fp);
extern int fclose(void *fp);
extern void loadtile(int tilenum);
extern void DoKenTest(void);
extern void changespritesect(short spr, short sect);
extern void clearview(int color);
extern void nextpage(void);
extern void PlayerInterruptKeys(void);
extern void setview(long x1, long y1, long x2, long y2);
extern void BlackOut(void);
extern void overwritesprite(long x, long y, short tilenum, signed char shade, unsigned char stat, unsigned char dapalnum);
extern void FadeIn(void);
extern void PlayGameOverSound(void);
extern void ClearAllKeys(void);
extern void WaitAnyKey(int nSeconds);
extern void FadeOut(int bWait);
extern void DoPlasma(void);
extern int LoadCinemaPalette(int nPal);
extern void SetOverscan(unsigned char *pal);
extern void NoClip(void);
extern void Clip(void);
extern void CinemaFadeIn(void);
extern short levelnum;
extern short nBestLevel;
extern short levelnew;
extern short bCamera;
extern short bMapMode;
extern short nPlayerLives[];
extern void WaitTicks(int n);
extern void WaitVBL(void);
extern void RefreshBackground(void);
extern void RefreshStatus(void);
extern void DrawView(void);
extern void DoAfterCinemaScene(int nLevel);
extern void DoCredits(void);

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

void timerhandler(void) {
    totalclock++;
    if ((totalclock & 3) == 0 && bInMove == 0 && moveframes < 4) {
        moveframes++;
    }
    PlayerInterruptKeys();
    (*((short *)&debugfp + 2))++;
    if (*((short *)&debugfp + 2) == 120) {
        *((short *)&debugfp + 2) = 0;
        lastfps = fps;
        fps = 0;
        if (nCDTrackLength > 0) {
            nCDTrackLength--;
        }
    }
}

int ReadPlaybackInputs(void) {
    if (!fread(&moveframes, 1, 4, vcrfp)) {
        fclose(vcrfp);
        vcrfp = 0;
        bPlayback = 0;
        return 0;
    }
    fread(sPlayerInput + nLocalPlayer * 32, 1, 32, vcrfp);
    besttarget = *(short *)(sPlayerInput + nLocalPlayer * 32 + 12);
    Ra[nLocalPlayer].field_8 = besttarget;
    return 1;
}

void DoEndTitle(void) {
    short pic = GetSeqPicnum(0x3b, 0, 0);
    setview(0, 0, nScreenWidth - 1, nScreenHeight - 1);
    BlackOut();
    overwritesprite(0, 0, pic, 0, 2, 0);
    nextpage();
    FadeIn();
    PlayGameOverSound();
    ClearAllKeys();
    WaitAnyKey(0x3c);
    FadeOut(0);
    nextpage();
    setview(nViewLeft, nViewTop, nViewRight, nViewBottom);
}

void KeyFn1(void) {
    DoPlasma();
    overwritesprite(0xa0, 0x64, 0xdfe, 0, 3, 0);
    overwritesprite(0xa1, 0x82, 0xd6d, 0, 3, 0);
    nextpage();
}

void DoGameOverScene(void) {
    FadeOut(0);
    ClearAllKeys();
    if (LoadCinemaPalette(0x10) >= 0) {
        SetOverscan(cinemapal);
        NoClip();
        overwritesprite(0, 0, 0xe07, 0, 2, 0);
        Clip();
        nextpage();
        CinemaFadeIn();
        PlayGameOverSound();
        WaitAnyKey(3);
        FadeOut(0);
        SetOverscan(kenpal);
    }
}

void CopyTileToBitmap(short nTile, short nDstTile, int x, int y) {
    unsigned char *dst;
    unsigned char *src;
    short nStride;
    short nH;
    int i;
    int j;

    loadtile(nTile);
    nStride = tilesizy[nDstTile];
    dst = (unsigned char *)waloff[nDstTile] + x * nStride + y;
    src = (unsigned char *)waloff[nTile];
    nH = tilesizy[nTile];
    for (i = 0; i < tilesizx[nTile]; i++) {
        dst += nStride;
        for (j = 0; j < nH; j++) {
            unsigned char c = *src;
            if (c != 0xff) {
                *dst = c;
            }
            dst++;
            src++;
        }
    }
}

int CopyCharToBitmap(int ch, short nDstTile, int x, int y) {
    int pic;
    if (ch == ' ') {
        return 4;
    }
    pic = GetSeqPicnum(0x45, 0, (short)(_toupper(ch) - ' ')) + 0x66;
    CopyTileToBitmap((short)pic, nDstTile, x, y);
    return tilesizx[pic] + 1;
}

int myprintext(short x, short y, const char *s, signed char shade) {
    if (y >= -15 && y < 200) {
        while (*s != 0) {
            int pic = GetSeqPicnum(0x45, 0, (short)(*s - ' '));
            overwritesprite(x, y, (short)pic, shade, 2, 0);
            x += tilesizx[pic] + 1;
            s++;
        }
    }
    return x;
}

void FinishLevel(void) {
    if (levelnum > nBestLevel) {
        nBestLevel = levelnum - 1;
    }
    levelnew = levelnum + 1;
    StopAllSounds();
    bCamera = 0;
    bMapMode = 0;
    if ((int)levelnum != 20) {
        EraseScreen(4);
        SetLocalChan(1);
        PlayLocalSound(StaticSound[59], 0);
        SetLocalChan(0);
        nextpage();
        WaitTicks(12);
        WaitVBL();
        RefreshBackground();
        RefreshStatus();
        DrawView();
        nextpage();
    }
    FadeOut(1);
    EraseScreen(overscanindex);
    if (levelnum == 0) {
        nPlayerLives[0] = 0;
        levelnew = 100;
        return;
    }
    DoAfterCinemaScene(levelnum);
    if ((int)levelnum == 20) {
        DoCredits();
        nPlayerLives[0] = 0;
    }
}

void ResetPassword(void) {
    nCodeMin = nFirstPassword;
    nCodeMax = nFirstPassword + nPasswordCount - 1;
    nCodeIndex = 0;
}

/* Only retail exposes this brightness control. */
void mysetbrightness(signed char brightness) {
    visibility = 2048 - 512 * brightness;
}

void mydeletesprite(short spr) {
    /* The original check uses a strict upper comparison. */
    if (spr < 0 || (int)spr > 4096) {
        bail2dos("bad sprite value %d handed to mydeletesprite\n", spr);
    }
    deletesprite(spr);
    if (spr == besttarget) {
        besttarget = -1;
    }
}
