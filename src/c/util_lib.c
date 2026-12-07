#include <conio.h>
#include <dos.h>
#include <stdarg.h>
#pragma intrinsic(outp, inp)

extern int ParseHex(char *hex);
extern int atol(const char *str);
extern void Error(const char *fmt, ...);
extern void *_nmalloc(unsigned int size);
extern void _nfree(void *ptr);
extern void ShutDown(void);
extern int vprintf(const char *fmt, va_list arg);
extern int printf(const char *fmt, ...);
extern void exit(int status);
extern int MemoryZone[];

extern char *Base;
extern int Width;
extern int (*Comp)(char *s1, char *s2);
extern void (*Switch)(char *s1, char *s2);

void GetPalette(unsigned char *pal) {
    short i;
    outp(0x3c7, 0);
    for (i = 0; i < 0x300; i++) {
        pal[i] = inp(0x3c9) << 2;
    }
}

void SetPalette(unsigned char *pal) {
    short i;
    outp(0x3c8, 0);
    for (i = 0; i < 0x300; i++) {
        outp(0x3c9, pal[i] >> 2);
    }
}

void NormalizePalette(unsigned char *pal) {
    short i;
    for (i = 0; i < 0x300; i++) {
        pal[i] >>= 2;
    }
}

void GraphicsMode(void) {
    union REGS regs;
    regs.w.ax = 0x13;
    int386(0x10, &regs, &regs);
}

void TextMode(void) {
    union REGS regs;
    regs.w.ax = 3;
    int386(0x10, &regs, &regs);
}

int ParseNum(char *str) {
    if (*str == '$') {
        return ParseHex(str + 1);
    }
    if (str[0] == '0' && str[1] == 'x') {
        return ParseHex(str + 2);
    }
    return atol(str);
}

short MotoShort(short l) {
    unsigned char b1, b2;
    b1 = l & 255;
    b2 = (l >> 8) & 255;
    return (b1 << 8) + b2;
}

short IntelShort(short l) {
    return l;
}

int MotoLong(int l) {
    unsigned char b1, b2, b3, b4;
    b1 = l & 255;
    b2 = (l >> 8) & 255;
    b3 = (l >> 16) & 255;
    b4 = (l >> 24) & 255;
    return ((int)b1 << 24) + ((int)b2 << 16) + ((int)b3 << 8) + b4;
}

int IntelLong(int l) {
    return l;
}

void newsift_down(int L, int U) {
    int c;
    while (1) {
        c = 2 * L;
        if (c > U) {
            break;
        }
        if ((c + Width <= U) && (Comp(Base + c + Width, Base + c) > 0)) {
            c += Width;
        }
        if (Comp(Base + L, Base + c) >= 0) {
            break;
        }
        Switch(Base + L, Base + c);
        L = c;
    }
}

void HeapSort(char *base, int nel, int width, int (*comp)(char *, char *), void (*sw)(char *, char *)) {
    int i, n, stop;

    Width = width;
    Base = base - Width;
    n = nel * Width;
    Comp = comp;
    Switch = sw;

    for (i = (n / Width / 2) * Width; i >= Width; i -= Width) {
        newsift_down(i, n);
    }

    stop = Width * 2;
    for (i = n; i >= stop;) {
        Switch(base, Base + i);
        i -= Width;
        newsift_down(i, i);
    }
}

void *SafeMalloc(long size) {
    void *ptr;
    ptr = _nmalloc(size);
    if (!ptr) {
        Error("SafeMalloc failure for %lu bytes", size);
    }
    return ptr;
}

void SafeFree(void *ptr) {
    if (ptr == 0) {
        Error("SafeFree : Tried to free a freed pointer\n");
    }
    _nfree(ptr);
}

void Error(const char *error, ...) {
    va_list argptr;
    union REGS regs;
    if (!MemoryZone[8]) {
        MemoryZone[8] = 1;
        ShutDown();
        regs.w.ax = 3;
        int386(0x10, &regs, &regs);
        va_start(argptr, error);
        vprintf(error, argptr);
        va_end(argptr);
        printf("\n");
        exit(1);
    }
}
