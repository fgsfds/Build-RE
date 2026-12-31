#include "build95.h"
#include "keyboard.h"
#include "sound.h"

extern void *memset(void *dst, int c, unsigned int n);
extern void *fopen(const char *path, const char *mode);
extern int fclose(void *fp);
extern int fseek(void *fp, long offset, int whence);

extern void GameLoad2(void *fp);
extern void GameSave2(void *fp);
extern void BlackOut(void);
extern int IncrementCinemaFadeIn(void);
extern void WaitTicks(int ticks);
extern int MyGetStringWidth(const char *s);
extern void ClearAllKeys(void);
extern int FindGString(const char *str);
extern void ComputeCinemaText(short nLine);
extern void setview(int x1, int y1, int x2, int y2);
extern int CDplaying(void);
extern int fadecdaudio(void);
/* This cinema call also sets EDX. The playback entry accepts the
 * track in AX and saves EDX without reading the extra argument. */
extern int playCinemaTrack(short track, int loop);
#pragma aux playCinemaTrack "playCDtrack_";
extern void FadeToWhite(void);
extern void GoToTheCinema(int nScene);
extern short cinematile;
extern short AdvanceCinemaText(void);
extern void WaitVBL(void);
extern void nextpage(void);
extern void overwritesprite(long x, long y, short tilenum, signed char shade,
                            unsigned char stat, unsigned char dapalnum);

extern int strcmp(const char *s1, const char *s2);

typedef struct {
    unsigned char raw[64];
} Player64;

typedef struct {
    unsigned char nMap;
    short nWeapons;
    short nCurrentWeapon;
    short clip;
    short items;
    Player64 player;
    short nLives;
} GameStat;

extern short nCinemaSeen[30];
extern unsigned long nRandom[2];
extern unsigned char energytile[];
extern long totalclock;
extern long keytimer;
extern GameStat GameStats;
extern int zoomsize;
extern int linecount;
extern char *gString[];
extern short nLeft[];
extern short nCrawlY;
extern short nHeight;
extern int line;
extern short nScreenHeight;
extern short nScreenWidth;
extern short nBeforeScene[], nAfterScene[];
extern short overscanindex;

extern void DoLastLevelCinema(void);
extern void FadeOut(short cd);
extern void EraseScreen(short color);
extern void GrabPalette(void);
extern short DrawTheMap(short from, short to, short state);

void ClearCinemaSeen(void) {
    memset(nCinemaSeen, 0, 0x3c);
}

unsigned long RandomBit2(void) {
    unsigned long bit = nRandom[0] & 1;
    nRandom[1]--;
    if ((long)nRandom[1] <= 0) {
        nRandom[0] ^= (nRandom[0] >> 4);
        nRandom[1] = 31;
    } else {
        nRandom[0] >>= 1;
        nRandom[0] |= (bit << 31);
    }
    return bit;
}

unsigned long RandomLong2(void) {
    unsigned long r = 0;
    int i;
    for (i = 0; i < 32; i++) {
        r = r + r;
        r |= RandomBit2();
    }
    return r;
}

void InitEnergyTile(void) {
    memset(energytile, 0x60, 0x1104);
}

void ResetKeyTimer(void) {
    keytimer = totalclock + 0x960;
}

short GameLoad(short slot) {
    void *fp;
    memset(&GameStats, 0, sizeof(GameStats));
    fp = fopen("savgamea.sav", "rb");
    if (fp == 0) {
        return 0;
    }
    fseek(fp, 0x7d, 0);
    fseek(fp, (int)slot * sizeof(GameStats), 1);
    GameLoad2(fp);
    fclose(fp);
    return (signed char)GameStats.nMap;
}

void GameSave(short slot) {
    void *fp;
    if (slot < 0) {
        return;
    }
    fp = fopen("savgamea.sav", "rb+");
    if (fp != 0) {
        fseek(fp, 0x7d, 0);
        fseek(fp, (int)slot * sizeof(GameStats), 1);
        GameSave2(fp);
        fclose(fp);
    }
}

void StartCinemaFadeIn(void) {
    BlackOut();
}

void CinemaFadeIn(void) {
    int rem;
    BlackOut();
    do {
        rem = IncrementCinemaFadeIn();
        WaitTicks(2);
    } while ((short)rem != 0);
}

void ComputeCinemaText(short nLine) {
    linecount = 0;
    while (strcmp(gString[linecount + nLine], "END") != 0) {
        nLeft[linecount] = 160 - MyGetStringWidth(gString[linecount + nLine]) / 2;
        linecount++;
    }
    nCrawlY = 199;
    nHeight = (short)(linecount * 10);
    ClearAllKeys();
}

void ReadyCinemaText(short nVal) {
    line = (short)FindGString("CINEMAS");
    if (line < 0) {
        return;
    }
    while (nVal != 0) {
        while (strcmp(gString[line], "END") != 0) {
            line++;
        }
        line++;
        nVal--;
    }
    ComputeCinemaText((short)line);
}

/* Map levels are one-based. Level 20 has its own cinema sequence. */
void CheckBeforeScene(short level) {
    int scene;
    if ((int)level == 20) {
        DoLastLevelCinema();
        return;
    }
    scene = nBeforeScene[level - 1];
    if (scene && !nCinemaSeen[scene]) {
        GoToTheCinema(scene);
        nCinemaSeen[scene] = 1;
    }
}

short showmap(short from, short to, short state) {
    short level;
    FadeOut(0);
    EraseScreen(overscanindex);
    GrabPalette();
    BlackOut();
    /* Defer level 11 until the map returns the chosen destination. */
    if ((int)to != 11)
        CheckBeforeScene(to);
    level = DrawTheMap(from, to, state);
    if ((int)level == 11)
        CheckBeforeScene(level);
    return level;
}

void DoAfterCinemaScene(short nLevel) {
    short scene = nAfterScene[nLevel - 1];
    if (scene) {
        GoToTheCinema(scene);
    }
}

void DoFailedFinalScene(void) {
    setview(0, 0, nScreenWidth - 1, nScreenHeight - 1);
    if (CDplaying()) {
        fadecdaudio();
    }
    playCinemaTrack(9, 1);
    FadeToWhite();
    GoToTheCinema(nAfterScene[20]);
}

int CheckForEscape(void) {
    if (KB_KeyWaiting() && (int)(signed char)KB_Getch() == 27)
        return 1;
    return 0;
}

void ResetZoom(void) {
    zoomsize = 0;
    PlayLocalSound(StaticSound[31], 0);
}

void DoCinemaText(short screen) {
    int more;

    ReadyCinemaText(screen);
    do {
        overwritesprite(0, 0, cinematile, 0, 2, 0);
        more = AdvanceCinemaText();
        WaitVBL();
        nextpage();
    } while (more);
}
