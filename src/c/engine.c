#include "build95.h"

extern int insertspritesect(int sectnum);
extern int insertspritestat(int statnum);
extern int deletespritesect(int spritenum);
extern int deletespritestat(int spritenum);
extern void setverts(int a1, int a2, int a3, int a4, int a5, int a6);
extern int outp(unsigned port, int val);
extern int inp(unsigned port);

extern long numframes;
extern long totalclock;
extern long totalclocklock;
extern short clipnum;
extern long clipx1[];
extern long clipy1[];
extern long clipx2[];
extern long clipy2[];
extern short clipobjectval[];
extern unsigned long randomseed;
extern long picanm[];

int lastwall(short point);

void dragpoint(short pointhighlight, long dax, long day) {
    short cnt, tempshort;

    wall[pointhighlight].x = dax;
    wall[pointhighlight].y = day;

    cnt = 8192;
    tempshort = pointhighlight;
    do {
        if (wall[tempshort].nextwall >= 0) {
            tempshort = wall[wall[tempshort].nextwall].point2;
            wall[tempshort].x = dax;
            wall[tempshort].y = day;
        } else {
            tempshort = pointhighlight;
            do {
                if (wall[lastwall(tempshort)].nextwall >= 0) {
                    tempshort = wall[lastwall(tempshort)].nextwall;
                    wall[tempshort].x = dax;
                    wall[tempshort].y = day;
                } else {
                    break;
                }
                cnt--;
            } while ((tempshort != pointhighlight) && (cnt > 0));
            break;
        }
        cnt--;
    } while ((tempshort != pointhighlight) && (cnt > 0));
}

void resettiming(void) {
    numframes = 0;
    totalclock = 0;
    totalclocklock = 0;
}

int insertsprite(short sectnum, short statnum) {
    insertspritestat(statnum);
    return insertspritesect(sectnum);
}

int deletesprite(short spritenum) {
    deletespritestat(spritenum);
    return deletespritesect(spritenum);
}

int lastwall(short point) {
    int i, cur, next;
    if (point > 0 && wall[point - 1].point2 == point) {
        return point - 1;
    }
    i = 8192;
    cur = point;
    do {
        next = wall[cur].point2;
        if (next == point) {
            return cur;
        }
        i--;
        cur = next;
    } while (i > 0);
    return point;
}

void addclipline(long dax1, long day1, long dax2, long day2, short daoval) {
    clipx1[clipnum] = dax1;
    clipy1[clipnum] = day1;
    clipx2[clipnum] = dax2;
    clipy2[clipnum] = day2;
    clipobjectval[clipnum] = daoval;
    clipnum++;
}

unsigned long krand(void) {
    randomseed = (randomseed * 21 + 1) & 0xffff;
    return randomseed;
}

void stereoinit(void) {
    setverts(0x1fe, 0x1e7, 0, 0x1df, 0xc, 0x1df);
    outp(0x3d4, 0x38);
    outp(0x3d5, 0x48);
    outp(0x3d4, 0x39);
    outp(0x3d5, 0xa5);
    outp(0x3d4, 0x31);
    outp(0x3d5, inp(0x3d5) | 9);
    outp(0x3d4, 9);
    outp(0x3d5, inp(0x3d5) & 0xfe);
}

int changespritesect(short spritenum, short newsectnum) {
    if ((newsectnum < 0) || ((int)newsectnum > 1024)) {
        return -1;
    }
    if (sprite[spritenum].sectnum == newsectnum) {
        return 0;
    }
    if ((int)sprite[spritenum].sectnum == 1024) {
        return -1;
    }
    if (deletespritesect(spritenum) < 0) {
        return -1;
    }
    insertspritesect(newsectnum);
    return 0;
}

int changespritestat(short spritenum, short newstatnum) {
    if ((newstatnum < 0) || ((int)newstatnum > 1024)) {
        return -1;
    }
    if (sprite[spritenum].statnum == newstatnum) {
        return 0;
    }
    if ((int)sprite[spritenum].statnum == 1024) {
        return -1;
    }
    if (deletespritestat(spritenum) < 0) {
        return -1;
    }
    insertspritestat(newstatnum);
    return 0;
}

long animateoffs(short tilenum, short fakevar) {
    long i, k, offs;

    offs = 0;
    i = totalclocklock >> ((picanm[tilenum] >> 24) & 15);
    if ((picanm[tilenum] & 63) > 0) {
        switch (picanm[tilenum] & 192) {
            case 64:
                k = i % ((picanm[tilenum] & 63) << 1);
                if (k < (picanm[tilenum] & 63)) {
                    offs = k;
                } else {
                    offs = ((picanm[tilenum] & 63) << 1) - k;
                }
                break;
            case 128:
                offs = i % ((picanm[tilenum] & 63) + 1);
                break;
            case 192:
                offs = -(i % ((picanm[tilenum] & 63) + 1));
                break;
        }
    }
    return offs;
}
