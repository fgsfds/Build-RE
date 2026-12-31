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
extern void MySetPalette(unsigned char *pal);
extern void SetOverscan(unsigned char *pal);
extern void EraseScreen(short color);
extern void resettiming(void);
extern void initengine(signed char mode, int width, int height);
extern int loadpics(const char *name);
extern void LoadPaletteLookups(void);
extern void MyLoadPalette(void);
extern void uninitengine(void);

/* Keep the empty entry separate from ClearSectorsUsed, which has its own RET. */
void BuildWallCenters(void) {
}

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

void InitSectFlag(void) {
    short i;
    for (i = 0; i < 1024; i++) {
        SectSoundSect[i] = -1;
        SectSound[i] = -1;
        SectAbove[i] = -1;
        SectBelow[i] = -1;
        SectDepth[i] = 0;
        SectFlag[i] = 0;
        SectSpeed[i] = 0;
        SectDamage[i] = 0;
    }
}
