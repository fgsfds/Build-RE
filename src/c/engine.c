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
