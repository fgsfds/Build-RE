/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* PowerSlave's MACT utilities. Parsing and sorting adapt Deer-RE's
 * src/mact/util_lib.c. See docs/C-RESTORATION-PROGRESS.md.
 */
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
extern int _argc;
extern char **_argv;
extern char *strtok(char *str, const char *separators);
extern int stricmp(const char *a, const char *b);

static int (*Comp)(char *s1, char *s2);
static void (*Switch)(char *s1, char *s2);
static int Width;
static char *Base;
void newsift_down(int L, int U);

void Error(const char *error, ...) {
    static int handling = 0;
    va_list argptr;
    union REGS regs;
    if (!handling) {
        handling = 1;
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

/* Historical DOS behavior only. The release copies exactly three prefix
 * bytes without a terminator for strtok, which also mutates argv. Do not
 * reuse this parser for new command-line handling. */
signed char CheckParm(char *check) {
    signed char c;
    char prefixes[3] = { '\\', '-', '/' };
    char *p;

    for (c = 1; (int)c < _argc; c++) {
        p = strtok(_argv[c], prefixes);
        if (p && !stricmp(check, p)) {
            return c;
        }
    }
    return 0;
}

void GetPalette(unsigned char *pal) {
    short i;
    outp(0x3c7, 0);
    for (i = 0; (int)i < 0x300; i++) {
        pal[i] = inp(0x3c9) << 2;
    }
}

void SetPalette(unsigned char *pal) {
    short i;
    outp(0x3c8, 0);
    for (i = 0; (int)i < 0x300; i++) {
        outp(0x3c9, (int)pal[i] >> 2);
    }
}

void NormalizePalette(unsigned char *pal) {
    short i;
    for (i = 0; (int)i < 0x300; i++) {
        pal[i] = (int)pal[i] >> 2;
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

int ParseHex(char *hex) {
    char *str = hex;
    unsigned num = 0;
    while (*str) {
        num <<= 4;
        if ((int)*str >= '0' && (int)*str <= '9') {
            num += *str - '0';
        } else if ((int)*str >= 'a' && (int)*str <= 'f') {
            num += 10 + *str - 'a';
        } else if ((int)*str >= 'A' && (int)*str <= 'F') {
            num += 10 + *str - 'A';
        } else {
            Error("Bad hex number: %s", hex);
        }
        str++;
    }
    return num;
}

int ParseNum(char *str) {
    if ((int)*str == '$') {
        return ParseHex(str + 1);
    }
    if ((int)str[0] == '0' && (int)str[1] == 'x') {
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
    return ((unsigned)b1 << 24) + ((unsigned)b2 << 16) + ((unsigned)b3 << 8) + b4;
}

int IntelLong(int l) {
    return l;
}

void HeapSort(char *base, int nel, int width, int (*comp)(char *, char *), void (*sw)(char *, char *)) {
    static int i, n, stop;

    Width = width;
    Comp = comp;
    Switch = sw;
    n = nel * Width;
    /* The original uses one-based byte offsets from a synthetic base. */
    Base = (char *)((unsigned long)base - Width);

    for (i = (n / Width / 2) * Width; i >= Width; i -= Width) {
        newsift_down(i, n);
    }

    stop = Width * 2;
    for (i = n; i >= stop;) {
        Switch(base, Base + i);
        i -= Width;
        newsift_down(Width, i);
    }
}

void newsift_down(int L, int U) {
    int c;
    while (1) {
        c = L + L;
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
