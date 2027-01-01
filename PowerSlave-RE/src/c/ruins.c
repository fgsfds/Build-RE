#include <string.h>
#include "build95.h"
#include "sound.h"
#include "sequence.h"
#include "player.h"

extern void MySetView(int x1, int y1, int x2, int y2);
extern void MySetPalette(unsigned char *pal);
extern void RestorePalette(void);
extern void drawline256(long x1, long y1, long x2, long y2, int color);
extern int Query(int lines, int choices, ...);
extern void DoFailedFinalScene(void);
extern short PlayFX2(int sound, int spr);
extern short headspritestat[], nextspritestat[];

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
extern volatile unsigned int totalclock;
extern short bInMove;

/* The timer's private tick count follows the debug file pointer.
 * September labels this pair from the preceding player count. */
#ifdef RELEASE_SEPT
extern struct {
    short players;
    void *file;
    short ticks;
} nCfgNetPlayers;
#define frameTicks nCfgNetPlayers.ticks
#define FRAME_LIMIT 8
#else
extern struct {
    void *file;
    short ticks;
} debugfp;
#define frameTicks debugfp.ticks
#define FRAME_LIMIT 4
#endif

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
extern void overwritesprite(long x, long y, short tilenum, signed char shade,
                            signed char stat, unsigned char dapalnum);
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

#ifndef RELEASE_SEPT
void DebugOut(const char *fmt, ...) {
}
#endif

int GetStringWidth(const char *s) {
    return strlen(s) << 3;
}

#ifndef RELEASE_SEPT
void LockEnergyTiles(void) {
    loadtilelockmode = 1;
    loadtile(3603);
    loadtile(3604);
    loadtile(3605);
    loadtilelockmode = 0;
}
#endif

void mychangespritesect(short spr, short sect) {
#ifndef RELEASE_SEPT
    DoKenTest();
#endif
    changespritesect(spr, sect);
#ifndef RELEASE_SEPT
    DoKenTest();
#endif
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
    if (!(totalclock & 3) && !bInMove && moveframes < FRAME_LIMIT)
        moveframes++;
    PlayerInterruptKeys();
    if ((int)++frameTicks == 120) {
        frameTicks = 0;
        lastfps = fps;
        fps = 0;
        if (nCDTrackLength > 0)
            nCDTrackLength--;
    }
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

void DoHelp(void) {
    short page;
    setview(0, 0, nScreenWidth - 1, nScreenHeight - 1);
    BlackOut();
    LoadCinemaPalette(8);
    MySetPalette(cinemapal);
    page = 0;
    while ((int)page < 2) {
        short pic = GetSeqPicnum(0x3b, 0, page + 1);
        overwritesprite(0, 0, pic, 0, 2, 0);
        nextpage();
        ClearAllKeys();
        WaitAnyKey(20);
        page++;
    }
    EraseScreen(overscanindex);
    BlackOut();
    RestorePalette();
    MySetView(nViewLeft, nViewTop, nViewRight, nViewBottom);
}

void MyLine(short x1, short y1, short x2, short y2, short color) {
    if (bHiRes) {
        x1 *= 2;
        y1 *= 2;
        x2 *= 2;
        y2 *= 2;
        drawline256(x1 * 4096, y1 * 4096, x2 * 4096, y2 * 4096, color);
        y1++;
        y2++;
    }
    drawline256(x1 * 4096, y1 * 4096, x2 * 4096, y2 * 4096, color);
}

/* The inner copy matches, but the destination setup remains unverified. */
void CopyTileToBitmap(int nTile, int nDstTile, int x, int y) {
    unsigned char *dst;
    unsigned char *src;
    unsigned long column;
    short nStride;
    short nH;
    int i, j;

    x = (int)((unsigned)x * tilesizy[nDstTile]);
    dst = (unsigned char *)waloff[nDstTile];
    loadtile((short)nTile);
    dst += x;
    dst += y;
    nStride = tilesizy[nDstTile];
    column = (unsigned long)dst;
    src = (unsigned char *)waloff[nTile];
    nH = tilesizy[nTile];
    for (i = 0; i < tilesizx[nTile]; i++) {
        column += nStride;
        for (j = 0; j < nH; j++) {
            if ((int)*src != 255)
                *dst = *src;
            dst++;
            src++;
        }
        dst = (unsigned char *)column;
    }
}

int CopyCharToBitmap(int ch, int nDstTile, int x, int y) {
#ifndef RELEASE_SEPT
    if (ch == ' ')
        return 4;
#endif
    ch = GetSeqPicnum(0x45, 0, (short)(_toupper(ch) - ' '));
#ifndef RELEASE_SEPT
    ch += 0x66;
#endif
    CopyTileToBitmap(ch, nDstTile, x, y);
    return tilesizx[ch] + 1;
}

short myprintext(short x, short y, const char *s, short shade) {
    short flags, c, pic;
    const char *p;

    if ((int)y >= -15 && (int)y < 200) {
        flags = 2;
        p = s;
        while ((c = (signed char)*p) != 0) {
            pic = GetSeqPicnum(0x45, 0, c - ' ');
            overwritesprite(x, y, pic, shade, (signed char)flags, 0);
            x += tilesizx[pic] + 1;
            p++;
        }
    }
    return x;
}

/* DoClockBeep shares the final register pops with FinishLevel. */
void FinishLevel(void) {
    if (levelnum > nBestLevel) {
        nBestLevel = levelnum - 1;
    }
    levelnew = levelnum + 1;
    StopAllSounds();
    bCamera = 0;
    bMapMode = 0;
#ifndef RELEASE_SEPT
    if ((int)levelnum != 20)
#endif
    {
        EraseScreen(4);
        SetLocalChan(1);
#ifdef RELEASE_SEPT
        if ((int)levelnum == 20) {
            DoFailedFinalScene();
        } else
#endif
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
#ifndef RELEASE_SEPT
        levelnew = 100;
#endif
        return;
    }
    DoAfterCinemaScene(levelnum);
    if ((int)levelnum == 20) {
        DoCredits();
#ifdef RELEASE_SEPT
        levelnew = 100;
#else
        nPlayerLives[0] = 0;
#endif
    }
}

void WritePlaybackInputs(void) {
    fwrite(&moveframes, 1, 4, vcrfp);
    fwrite(&sPlayerInput[nLocalPlayer], 1, 32, vcrfp);
}

int ReadPlaybackInputs(void) {
    if (!fread(&moveframes, 1, 4, vcrfp)) {
        fclose(vcrfp);
        vcrfp = 0;
        bPlayback = 0;
        return 0;
    }
    fread(&sPlayerInput[nLocalPlayer], 1, 32, vcrfp);
    Ra[nLocalPlayer].field_8 = sPlayerInput[nLocalPlayer].nTarget;
    besttarget = sPlayerInput[nLocalPlayer].nTarget;
    return 1;
}

void SetHiRes(void) {
    nScreenWidth = 640;
    nScreenHeight = 400;
    bHiRes = 1;
}

void DoClockBeep(void) {
    int spr;
#ifdef RELEASE_SEPT
    spr = headspritestat[405];
#else
    spr = headspritestat[407];
#endif
    while (spr != -1) {
#ifdef RELEASE_SEPT
        PlayFX2((short)StaticSound[74], spr);
#else
        PlayFX2(StaticSound[74], (short)spr);
#endif
        spr = nextspritestat[spr];
    }
}

void ResetPassword(void) {
    nCodeMin = nFirstPassword;
    nCodeMax = nFirstPassword + nPasswordCount - 1;
    nCodeIndex = 0;
}

#ifndef RELEASE_SEPT
void mysetbrightness(signed char brightness) {
    visibility = 2048 - 512 * brightness;
}
#endif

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

void MessageBox(char *message) {
    Query(2, 1, message, "Press any key to continue", 0);
    RefreshBackground();
}
