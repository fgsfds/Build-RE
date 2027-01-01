#include "build95.h"
#include "cache1d.h"

extern short nScreenWidth, nScreenHeight;
extern short headspritestat[];
extern short nextspritestat[];
extern unsigned char cSectorUsed[];
extern unsigned char kenpal[];
extern volatile long totalclock;
extern int ototalclock;
extern int localclock;
extern int numframes;
extern int SectBelow[];
extern int SectAbove[];
extern short SectSoundSect[];
extern short SectSound[];
extern int SectDepth[];
extern short SectFlag[];
extern short SectSpeed[];
extern short SectDamage[];

extern void *_nmalloc(int size);
extern void _nfree(void *ptr);
extern void *memset(void *dst, int c, unsigned int n);
extern void precache(void);
extern void loadtile(short tile);
extern void MySetPalette(unsigned char *pal);
extern void SetOverscan(unsigned char *pal);
extern void EraseScreen(short color);
extern void resettiming(void);
extern void initengine(signed char mode, int width, int height);
extern int loadpics(const char *name);
extern void LoadPaletteLookups(void);
extern void MyLoadPalette(void);
extern void uninitengine(void);

int USRHOOKS_GetMem(void **ptr, int size) {
    void *p = _nmalloc(size);
    if (!p) {
        return -1;
    }
    *ptr = p;
    return 0;
}

int USRHOOKS_FreeMem(void *ptr) {
    if (!ptr) {
        return -1;
    }
    _nfree(ptr);
    return 0;
}

void DeleteAllSprites(void) {
    short i;
    for (i = 0; (int)i < 1024; i++) {
        short spr = headspritestat[i];
        while (spr != -1) {
            short next = nextspritestat[spr];
            mydeletesprite(spr);
            spr = next;
        }
    }
}

void ClearSectorsUsed(void) {
    memset(cSectorUsed, 0, 128);
}

/* Keep the sector number in CX across both loadtile calls. */
#ifdef __WATCOMC__
extern short sectorBitIndex(short);
#pragma aux sectorBitIndex = "" parm nomemory [cx] value [cx] modify exact nomemory [];
#else
#define sectorBitIndex(v) (v)
#endif

void precachesect(short sectorNo, short depth) {
    sectortype *sect = &sector[sectorNo];
    walltype *w;
    int i;
    short pos = sectorBitIndex(sectorNo);

    loadtile(sect->ceilingpicnum);
    loadtile(sect->floorpicnum);
    cSectorUsed[sectorNo >> 3] |= 1 << (pos & 7);
    w = &wall[sect->wallptr];
    for (i = 0; i < sect->wallnum; i++, w++) {
        loadtile(w->picnum);
        if (w->overpicnum > 0) {
            loadtile(w->overpicnum);
        }
        if ((int)depth < 30) {
            short next = w->nextsector;
            if ((int)next > -1 && !(cSectorUsed[next >> 3] & (1 << (short)(next & 7)))) {
                precachesect(next, depth + 1);
            }
        }
    }
}

/* The recursive sector loader falls through to this empty entry. */
void BuildWallCenters(void) {
}

void myprecache(void) {
    precache();
}

void ResetEngine(void) {
    unsigned char pal[768];
    memset(pal, 0, 768);
    MySetPalette(pal);
    SetOverscan(kenpal);
    EraseScreen(-1);
    resettiming();
    /* The timer interrupt can advance the clock between the store and the read. */
    totalclock = 0;
    localclock = ototalclock = totalclock;
    numframes = 0;
}

void InstallEngine(void) {
    signed char highRes;

    initgroupfile("stuff.dat");
    highRes = (int)nScreenWidth > 320 || (int)nScreenHeight > 200;
    initengine(highRes, nScreenWidth, nScreenHeight);
    loadpics("tiles000.art");
    LoadPaletteLookups();
    MyLoadPalette();
}

void RemoveEngine(void) {
    uninitengine();
    uninitgroupfile();
}

void SetBelow(short nSect, short nBelow) {
    SectBelow[nSect] = nBelow;
}

void SetAbove(short nSect, short nAbove) {
    SectAbove[nSect] = nAbove;
}

/* Keep the sector index in EAX and the no-sound marker in DX. */
#ifdef __WATCOMC__
extern short silentSector(short);
#pragma aux silentSector = "" parm nomemory [dx] value [dx] modify exact nomemory [];
extern int flagIndex(int);
#pragma aux flagIndex = "" parm nomemory [eax] value [eax] modify exact nomemory [];
#else
#define silentSector(v) (v)
#define flagIndex(v) (v)
#endif

void InitSectFlag(void) {
    short i;
    for (i = 0; (int)i < 1024; i++) {
        short silent = silentSector(-1);
        int sector = flagIndex(i);
        SectSound[sector] = SectSoundSect[sector] = silent;
        SectBelow[sector] = SectAbove[sector] = -1;
        SectFlag[sector] = 0;
        SectSpeed[sector] = 0;
        SectDamage[sector] = 0;
        SectDepth[sector] = 0;
    }
}
