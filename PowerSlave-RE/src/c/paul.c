#include "build95.h"
#include "keyboard.h"
#include "sound.h"
#include "player.h"
#include "cache1d.h"

extern char *strcpy(char *dest, const char *src);
#pragma intrinsic(strcpy)
extern char *cinpalfname[16];
extern unsigned char cinemapal[768], curpal[768];
extern unsigned char *cur, *dest;
extern void MySetPalette(unsigned char *pal);

extern void *memcpy(void *dst, const void *src, unsigned int size);
#pragma intrinsic(memcpy)
extern int fread(void *ptr, int size, int n, void *fp);
extern int fwrite(const void *ptr, int size, int n, void *fp);
extern void loadtile(short tile);
extern int RandomLong(void);
extern int RandomBit(void);
extern void SetPlayerItem(int player, short item);
extern void CheckClip(short player);
extern short myprintext(short x, short y, const char *s, short shade);

extern long waloff[];
extern short nButtonColor, nSmokeSparks;
extern short nCDTrackLength;
extern long nextclock;
extern short nPlayerWeapons[], nPlayerClip[], nPistolClip[];
extern short nPlayerItem[], nPlayerLives[];
extern int nLocalPlayer;
extern short levelnew;

extern void *memset(void *dst, int c, unsigned int n);
extern void *fopen(const char *path, const char *mode);
extern int fclose(void *fp);
extern int fseek(void *fp, long offset, int whence);

extern void BlackOut(void);
extern void WaitTicks(int ticks);
extern int MyGetStringWidth(const char *s);
extern void ClearAllKeys(void);
extern short FindGString(const char *str);
extern void ComputeCinemaText(short nLine);
extern void setview(int x1, int y1, int x2, int y2);
extern int CDplaying(void);
extern int fadecdaudio(void);
/* This cinema call also sets EDX. The playback entry accepts the
 * track in AX and saves EDX without reading the extra argument. */
extern int playCinemaTrack(short track, int loop);
#ifdef RELEASE_SEPT
#pragma aux playCinemaTrack "playcdtrack_";
#else
#pragma aux playCinemaTrack "playCDtrack_";
#endif
extern void FadeToWhite(void);
extern void GoToTheCinema(int nScene);
extern short cinematile;
extern void WaitVBL(void);
extern void nextpage(void);
extern void overwritesprite(long x, long y, short tilenum, signed char shade,
                            unsigned char stat, unsigned char dapalnum);

extern int strcmp(const char *s1, const char *s2);

typedef struct {
    unsigned char nMap;
    short nWeapons;
    short nCurrentWeapon;
    short clip;
    short items;
    Player player;
    short nLives;
} GameStat;

extern short nCinemaSeen[30];
extern struct {
    unsigned long state, remaining;
    short cooldown;
} nRandom;
extern unsigned char energytile[];
extern volatile long totalclock;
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
    unsigned long bit = nRandom.state & 1;
    nRandom.remaining--;
    if ((long)nRandom.remaining <= 0) {
        nRandom.state ^= (nRandom.state >> 4);
        nRandom.remaining = 31;
    } else {
        nRandom.state >>= 1;
        nRandom.state |= (bit << 31);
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

#ifdef RELEASE_SEPT
#define ENERGY_TILE 3604
#define STATIC_TILE 764
#else
#define ENERGY_TILE 3605
#define STATIC_TILE 3623
#endif

#define BRIGHTER(a, b) ((a) > (b) ? (a) : (b))

void DoEnergyTile(void) {
    int i, j;
    unsigned char *dst, *src;
    unsigned color;
    int x, y;
#ifndef RELEASE_SEPT
    unsigned long left, right;
    int stripe;
#endif

    loadtile(3604);
#ifndef RELEASE_SEPT
    loadtile(ENERGY_TILE);
    if (nButtonColor < 0)
        nButtonColor += 8;
    left = (unsigned long)waloff[3604] + 31 * 64;
    right = (unsigned long)waloff[3604] + 32 * 64;
    stripe = nButtonColor + 161;
    for (i = 0; i < 32; i++) {
        memset((void *)left, stripe, 64);
        memset((void *)right, stripe, 64);
        left -= 64;
        right += 64;
        stripe++;
        if (stripe >= 168)
            stripe = 160;
    }
    if (!nSmokeSparks)
        return;
#endif
    src = energytile + 67;
    dst = (unsigned char *)waloff[ENERGY_TILE];
    for (i = 0; i < 64; i++) {
        for (j = 0; j < 64; j++, src++, dst++) {
            if ((int)*src == 96) {
                if (RandomBit2()) {
                    *dst = *src;
                } else {
                    color = BRIGHTER(src[1], src[-1]);
                    color = BRIGHTER(color, src[-66]);
                    /* All three releases sample this neighbor three times. */
                    color = BRIGHTER(color, src[66]);
                    color = BRIGHTER(color, src[66]);
                    color = BRIGHTER(color, src[66]);
                    color = BRIGHTER(color, src[-65]);
                    color = BRIGHTER(color, src[-67]);
                    if (color > 159) {
                        if (RandomBit2())
                            *dst = color;
                        else
                            *dst = color - 1;
                    } else {
                        *dst = 96;
                    }
                }
            } else {
                if ((int)*src <= 158)
                    *dst = 96;
                else
                    *dst = *src - 1;
            }
        }
        src += 2;
    }

    src = energytile + 67;
    dst = (unsigned char *)waloff[ENERGY_TILE];
    for (i = 0; i < 64; i++) {
        memcpy(src, dst, 64);
        src += 66;
        dst += 64;
    }
#ifndef RELEASE_SEPT
    dst = (unsigned char *)waloff[ENERGY_TILE];
    for (i = 0; i < 4096; i++, dst++) {
        if ((int)*dst == 96)
            *dst = 255;
    }
#endif
    if (--nRandom.cooldown <= 0) {
#ifdef RELEASE_SEPT
        x = (RandomSize(6) & 47) + 8;
        y = (RandomSize(6) & 47) + 8;
#else
        x = (RandomSize(5) & 31) + 16;
        y = (RandomSize(5) & 31) + 16;
#endif
        src = &energytile[x * 66 + y];
        *src = 175;
        nRandom.cooldown = 1;
    }
}

void ResetKeyTimer(void) {
    keytimer = (long)((unsigned long)totalclock + 0x960);
}

void GameLoad2(void *fp) {
    int ammo;
    fread(&GameStats, sizeof(GameStats), 1, fp);
    nPlayerWeapons[nLocalPlayer] = GameStats.nWeapons;
    PlayerList[nLocalPlayer].nCurrentWeapon = GameStats.nCurrentWeapon;
    nPlayerClip[nLocalPlayer] = GameStats.clip;
    /* The clip uses the live ammo count before the saved player replaces it. */
    ammo = PlayerList[nLocalPlayer].nAmmo[1];
    nPistolClip[nLocalPlayer] = ammo < 6 ? ammo : 6;
    memcpy(&PlayerList[nLocalPlayer], &GameStats.player, sizeof(Player));
    nPlayerItem[nLocalPlayer] = GameStats.items;
    nPlayerLives[nLocalPlayer] = GameStats.nLives;
    SetPlayerItem(nLocalPlayer, nPlayerItem[nLocalPlayer]);
    CheckClip(nLocalPlayer);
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

void GameSave2(void *fp) {
    memset(&GameStats, 0, sizeof(GameStats));
    GameStats.nMap = levelnew;
    GameStats.nWeapons = nPlayerWeapons[nLocalPlayer];
    GameStats.nCurrentWeapon = PlayerList[nLocalPlayer].nCurrentWeapon;
    GameStats.clip = nPlayerClip[nLocalPlayer];
    GameStats.items = nPlayerItem[nLocalPlayer];
    GameStats.nLives = nPlayerLives[nLocalPlayer];
    memcpy(&GameStats.player, &PlayerList[nLocalPlayer], sizeof(Player));
    fwrite(&GameStats, sizeof(GameStats), 1, fp);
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

int LoadCinemaPalette(int index) {
    char name[16];
    long handle;
    index = (int)((unsigned)index - 1);
    if (index >= 0 && index < 16) {
        strcpy(name, cinpalfname[index]);
        handle = kopen4load(name, 1);
        if (handle >= 0) {
            kread(handle, cinemapal, 768);
            kclose(handle);
            return index;
        }
    }
    return -2;
}

void StartCinemaFadeIn(void) {
    BlackOut();
}

int IncrementCinemaFadeIn(void) {
    int i;
    int changed;
    dest = cinemapal;
    cur = curpal;
    changed = 0;
    for (i = 0; i < 768; i++, cur++, dest++) {
        changed++;
        if (*cur < *dest)
            (*cur)++;
        else if (*cur > *dest)
            (*cur)--;
        else
            changed--;
    }
    MySetPalette(curpal);
    return changed;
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

short FindGString(const char *text) {
    int i;
    for (i = 0; ; i++) {
        if (!strcmp(gString[i], text))
            return i + 1;
        if (!strcmp(gString[i], "EOF"))
            return -1;
    }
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

short AdvanceCinemaText(void) {
    short track = nCDTrackLength;
    /* The visibility test and line position share one local. */
    int y = nCrawlY + nHeight > 0;
    int i;

    if (!y && (!track || nCDTrackLength <= 0))
        goto done;
    nextclock = (long)((unsigned long)totalclock + 14);
    if (y > 0) {
        y = nCrawlY;
        for (i = 0; i < linecount && y <= 199; i++, y += 10) {
            if (y >= -10)
                myprintext(nLeft[i], y, gString[line + i], 0);
        }
        nCrawlY--;
    }
    do {
        if (KB_KeyDown[1] || KB_KeyDown[28] || KB_KeyDown[57])
            goto done;
        if (track && !nCDTrackLength)
            return 1;
    } while (nextclock > totalclock);
    return 1;
done:
    return 0;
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

void DoStatic(int width, int height) {
    int x, y, right, bottom, top;
    unsigned long column;
    unsigned char *pixel;
    RandomLong();
    loadtile(STATIC_TILE);
#ifdef RELEASE_SEPT
    x = (320 - width) / 2;
    top = (200 - height) / 2;
#else
    x = 160 - width / 2;
    top = 81 - height / 2;
#endif
    right = x + width;
    bottom = top + height;
    column = (unsigned long)waloff[STATIC_TILE] + x * 200 + top;
    for (; x < right; x++) {
        pixel = (unsigned char *)column;
        column += 200;
        for (y = top; y < bottom; y++)
            *pixel++ = RandomBit() << 4;
    }
    overwritesprite(0, 0, STATIC_TILE, 0, 2, 0);
    nextpage();
}
