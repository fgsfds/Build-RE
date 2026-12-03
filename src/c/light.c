
#include <i86.h>
#include <dos.h>

extern void *memcpy(void *dst, const void *src, unsigned int n);
extern void *memset(void *dst, int c, unsigned int n);
extern int printf(const char *fmt, ...);
extern int kopen4load(const char *name, int a);
extern int kread(int h, void *buf, int len);
extern void kclose(int h);
extern void _nfree(void *p);
extern void makepalookup(int a, int b, int c, int d, int e, int f);
extern int inp(unsigned port);
extern int outp(unsigned port, int val);
extern void StartfadeCDaudio(void);
extern int StepFadeCDaudio(void);
extern void EraseScreen(int idx);

extern unsigned char kenpal[768];
extern unsigned char curpal[768];
extern unsigned char *palookup[];
extern unsigned char *origpalookup[];
extern char *GradList[12];
extern short numpalookups;
extern short overscanindex;
extern short nPalDiff;
extern short nPalDelay;
extern short bCamera;
extern int htimer;
extern volatile long totalclock;
extern int rtint, gtint, btint;
extern unsigned char *fadedestpal;
extern unsigned char *fadecurpal;

void SetOverscan(unsigned char *pal);

void MyLoadPalette(void) {
    int h = kopen4load("PALETTE.DAT", 1);
    if (!h) {
        printf("Error reading palette 'PALETTE.DAT'\n");
        return;
    }
    kread(h, kenpal, 768);
    kclose(h);
    SetOverscan(kenpal);
}

int LoadPaletteLookups(void) {
    short i;
    _nfree(palookup[0]);
    palookup[0] = 0;
    numpalookups = 64;
    for (i = 0; (unsigned int)i < 12; i++) {
        int h = kopen4load(GradList[i], 1);
        if (!h) {
            printf("Error reading palette lookup '%s'\n", GradList[i]);
            return 0;
        }
        makepalookup(i, 0, 0, 0, 0, 0);
        kread(h, palookup[i], 0x4000);
        kclose(h);
        origpalookup[i] = palookup[i];
    }
    return 1;
}

void SetGreenPal(void) {
    int i;
    for (i = 0; i < 12; i++) {
        palookup[i] = palookup[6];
    }
    palookup[5] = origpalookup[5];
}

void RestoreGreenPal(void) {
    int i;
    for (i = 0; i < 12; i++) {
        palookup[i] = origpalookup[i];
    }
}

void WaitVBL(void) {
    while (!(inp(0x3da) & 8)) {
    }
}

void MySetPalette(unsigned char *pal) {
    int i;
    WaitVBL();
    outp(0x3c8, 0);
    for (i = 0; i < 768; i++) {
        outp(0x3c9, *pal++);
    }
}

void GetCurPal(unsigned char *pal) {
    short i;
    if (!pal) {
        pal = curpal;
    }
    outp(0x3c7, 0);
    for (i = 0; (int)i < 256; i++) {
        *pal++ = (unsigned char)inp(0x3c9);
        *pal++ = (unsigned char)inp(0x3c9);
        *pal++ = (unsigned char)inp(0x3c9);
    }
}

void GrabPalette(void) {
    SetOverscan(kenpal);
    memcpy(curpal, kenpal, 768);
    MySetPalette(kenpal);
    nPalDiff = 0;
    nPalDelay = 0;
    btint = 0;
    gtint = 0;
    rtint = 0;
}

void BlackOut(void) {
    memset(curpal, 0, 768);
    MySetPalette(curpal);
}

void RestorePalette(void) {
    memcpy(curpal, kenpal, 768);
    MySetPalette(curpal);
}

void WaitTicks(short n) {
    if (!htimer) {
        while (n-- > 0) {
            WaitVBL();
        }
    } else {
        long target = totalclock + n;
        while (target > totalclock) {
        }
    }
}

void DoFadeToRed(void) {
    int i;
    unsigned char *p = curpal;
    for (i = 0; i < 256; i++) {
        p++;
        if (*p > 0) {
            (*p)--;
        }
        p++;
        if (*p > 0) {
            (*p)--;
        }
        p++;
    }
    MySetPalette(curpal);
}

void FadeToWhite(void) {
    short steps = 64;
    do {
        unsigned char *p = curpal;
        short changed = 0;
        int i;
        for (i = 0; i < 256; i++) {
            short j;
            for (j = 0; (int)j < 3; j++) {
                if ((int)(*p) < 63) {
                    (*p)++;
                    changed++;
                }
                p++;
            }
        }
        MySetPalette(curpal);
        WaitTicks(2);
        if (!changed) {
            break;
        }
        steps--;
    } while (steps > 0);
}

void FadeOut(short cd) {
    short steps = 64;
    if (cd) {
        StartfadeCDaudio();
    }
    do {
        unsigned char *p = curpal;
        short changed = 0;
        int i;
        for (i = 0; i < 768; i++) {
            if (*p > 0) {
                (*p)--;
                changed++;
            }
            p++;
        }
        MySetPalette(curpal);
        WaitTicks(2);
        if (!changed) {
            break;
        }
        steps--;
        if (cd) {
            StepFadeCDaudio();
        }
    } while (steps > 0);
    if (cd) {
        while (StepFadeCDaudio()) {
        }
    }
    EraseScreen(overscanindex);
}

void StartFadeIn(void) {
    fadedestpal = kenpal;
    fadecurpal = curpal;
}

short DoFadeIn(void) {
    unsigned char *src = fadedestpal;
    unsigned char *dst = fadecurpal;
    short changed = 0;
    int i;
    for (i = 0; i < 768; i++) {
        changed++;
        if (*dst < *src) {
            (*dst)++;
        } else if (*dst > *src) {
            (*dst)--;
        } else {
            changed--;
        }
        dst++;
        src++;
    }
    MySetPalette(fadecurpal);
    return changed;
}

void FadeIn(void) {
    short changed;
    StartFadeIn();
    do {
        changed = DoFadeIn();
        WaitTicks(2);
    } while (changed);
}

void FixPalette(void) {
    if (!nPalDiff) {
        return;
    }
    if (nPalDelay > 0) {
        nPalDelay--;
        return;
    }
    nPalDelay = 5;
    {
        unsigned char *src = kenpal;
        unsigned char *dst = curpal;
        int i;
        for (i = 0; i < 768; i++) {
            short d = *dst - *src;
            if (d > 0) {
                if ((int)d > 5) {
                    *dst -= 5;
                } else {
                    *dst = *src;
                }
            }
            src++;
            dst++;
        }
    }
    nPalDiff -= 5;
    gtint -= 5;
    rtint -= 5;
    if (gtint < 0) {
        gtint = 0;
    }
    if (rtint < 0) {
        rtint = 0;
    }
    if (nPalDiff < 0) {
        nPalDiff = 0;
    }
    MySetPalette(curpal);
}

void TintPalette(int r, int g, int b) {
    unsigned char *p;
    int i;
    int mx;
    if (bCamera) {
        return;
    }
    if (r > 63) {
        r = 63;
    } else if (r != 0 && r < 5) {
        r = 5;
    }
    if (g > 63) {
        g = 63;
    } else if (g != 0 && g < 5) {
        g = 5;
    }
    if (b > 63) {
        b = 63;
    } else if (b != 0 && b < 5) {
        b = 5;
    }
    if (g && gtint > 8) {
        return;
    }
    gtint += g;
    if (r && rtint > 64) {
        return;
    }
    rtint += r;
    mx = (r < 0 ? -r : r) > (g < 0 ? -g : g) ? r : g;
    if (mx < 0) mx = -mx;
    mx = (short)mx;
    nPalDiff += (short)((mx > (b < 0 ? -b : b)) ? mx : (b < 0 ? -b : b));
    p = curpal;
    for (i = 0; i < 256; i++) {
        *p += (unsigned char)r;
        if (*p > 63) *p = 63;
        p++;
        *p += (unsigned char)g;
        if (*p > 63) *p = 63;
        p++;
        *p += (unsigned char)b;
        if (*p > 63) *p = 63;
        p++;
    }
    nPalDelay = 0;
}

void DoOverscanSet(short col) {
    union REGS regs;
    regs.h.al = 1;
    regs.h.ah = 0x10;
    regs.h.bh = (unsigned char)col;
    int386(0x10, &regs, &regs);
}

void SetWhiteOverscan(unsigned char *pal) {
    unsigned int best = 0;
    int bestidx = 0;
    unsigned int i;
    for (i = 0; i < 256; i++) {
        unsigned int sum;
        short j;
        for (j = 0, sum = 0; (int)j < 3; j++) {
            sum += *pal++;
        }
        if (sum > best) {
            best = sum;
            bestidx = i;
        }
    }
    DoOverscanSet((short)bestidx);
}

void SetOverscan(unsigned char *pal) {
    unsigned int best = 1000;
    unsigned int i;
    overscanindex = 0;
    for (i = 0; i < 256; i++) {
        unsigned int sum;
        short j;
        for (j = 0, sum = 0; (int)j < 3; j++) {
            sum += *pal++;
        }
        if (sum < best) {
            best = sum;
            overscanindex = (short)i;
        }
    }
    DoOverscanSet(overscanindex);
}
