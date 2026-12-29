// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release
/*
 * Clipping, crossings, bunch order and sprite positioning adapted from
 * Fate-RE (57e5fffa), src/engine. Neighbor searches and wall ownership
 * also use Deer-RE (7258d93), src/build/engine.c. This earlier map format
 * stores the adjacent sector before the opposite wall.
 */
#include "build95.h"
#include "buildaux.h"
#include "cache1d.h"
#include "engvideo.h"
#include <dos.h>

extern int insertspritesect(short sectnum);
extern int insertspritestat(short statnum);
extern int deletespritesect(short spritenum);
extern int deletespritestat(short spritenum);
extern void setverts(int a1, int a2, int a3, int a4, int a5, int a6);
extern int outp(unsigned port, int val);
extern int inp(unsigned port);

extern long numframes;
extern volatile long totalclock;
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

extern short numsectors, numwalls;
extern short bunchfirst[], bunchlast[], p2[];
extern long xb1[], xb2[];
extern long wallfront(long first, long second);

/* Keep the low 32 bits of each product for the signed comparisons. */
#define PRODUCT32(a, b) ((long)((unsigned long)(a) * (unsigned long)(b)))

int clipinsidebox(long x, long y, short wallnum, long walldist) {
    walltype *wal;
    long x1, y1, x2, y2, r;

    r = (unsigned long)walldist << 1;
    wal = &wall[wallnum];
    x1 = wal->x + (unsigned long)walldist - x;
    y1 = wal->y + (unsigned long)walldist - y;
    wal = &wall[wal->point2];
    x2 = wal->x + (unsigned long)walldist - x;
    y2 = wal->y + (unsigned long)walldist - y;

    if (x1 < 0 && x2 < 0) return 0;
    if (y1 < 0 && y2 < 0) return 0;
    if (x1 >= r && x2 >= r) return 0;
    if (y1 >= r && y2 >= r) return 0;

    x2 -= (unsigned long)x1;
    y2 -= (unsigned long)y1;
    if (PRODUCT32(x2, (unsigned long)walldist - y1) >=
        PRODUCT32(y2, (unsigned long)walldist - x1)) {
        if (x2 > 0) x2 *= 0UL - y1; else x2 *= (unsigned long)r - y1;
        if (y2 > 0) y2 *= (unsigned long)r - x1; else y2 *= 0UL - x1;
        return x2 < y2;
    }
    if (x2 > 0) x2 *= (unsigned long)r - y1; else x2 *= 0UL - y1;
    if (y2 > 0) y2 *= 0UL - x1; else y2 *= (unsigned long)r - x1;
    return (x2 >= y2) << 1;
}

int clipinsideboxline(long x, long y, long x1, long y1,
                      long x2, long y2, long walldist) {
    long r;

    r = (unsigned long)walldist << 1;
    x1 += (unsigned long)walldist - x;
    x2 += (unsigned long)walldist - x;
    if (x1 < 0 && x2 < 0) return 0;
    if (x1 >= r && x2 >= r) return 0;

    y1 += (unsigned long)walldist - y;
    y2 += (unsigned long)walldist - y;
    if (y1 < 0 && y2 < 0) return 0;
    if (y1 >= r && y2 >= r) return 0;

    x2 -= (unsigned long)x1;
    y2 -= (unsigned long)y1;
    if (PRODUCT32(x2, (unsigned long)walldist - y1) >=
        PRODUCT32(y2, (unsigned long)walldist - x1)) {
        if (x2 > 0) x2 *= 0UL - y1; else x2 *= (unsigned long)r - y1;
        if (y2 > 0) y2 *= (unsigned long)r - x1; else y2 *= 0UL - x1;
        return x2 < y2;
    }
    if (x2 > 0) x2 *= (unsigned long)r - y1; else x2 *= 0UL - y1;
    if (y2 > 0) y2 *= 0UL - x1; else y2 *= (unsigned long)r - x1;
    return (x2 >= y2) << 1;
}

int inside(long x, long y, short sectnum) {
    walltype *wal;
    long i, x1, y1, x2, y2;
    unsigned char parity;

    if (sectnum < 0 || sectnum >= numsectors) return -1;
    parity = 0;
    wal = &wall[sector[sectnum].wallptr];
    for (i = sector[sectnum].wallnum; i > 0; i--, wal++) {
        y1 = wal->y - (unsigned long)y;
        y2 = wall[wal->point2].y - (unsigned long)y;
        if ((y1 ^ y2) < 0) {
            x1 = wal->x - (unsigned long)x;
            x2 = wall[wal->point2].x - (unsigned long)x;
            if ((x1 ^ x2) < 0)
                parity ^= (PRODUCT32(x1, y2) < PRODUCT32(x2, y1)) ^ (y1 < y2);
            else if (x1 >= 0)
                parity ^= 1;
        }
    }
    return parity;
}

/* Unlike later Build versions, this compares the low halves of both products. */
int spritewallfront(spritetype *spr, long index) {
    walltype *wal = &wall[index];
    long x1 = wal->x, y1 = wal->y;
    wal = &wall[wal->point2];
    return PRODUCT32(wal->x - (unsigned long)x1, spr->y - (unsigned long)y1) >=
           PRODUCT32(spr->x - (unsigned long)x1, wal->y - (unsigned long)y1);
}

#undef PRODUCT32

long bunchfront(long b1, long b2) {
    long x1b1, x2b1, x1b2, x2b2, b1f, b2f, i;

    b1f = bunchfirst[b1];
    x1b1 = xb1[b1f];
    x2b2 = xb2[bunchlast[b2]] + 1;
    if (x1b1 >= x2b2) return -1;

    b2f = bunchfirst[b2];
    x1b2 = xb1[b2f];
    x2b1 = xb2[bunchlast[b1]] + 1;
    if (x1b2 >= x2b1) return -1;

    /* Walk the earlier bunch to the first overlapping screen column. */
    if (x1b1 >= x1b2) {
        for (i = b2f; xb2[i] < x1b1; i = p2[i])
            ;
        return wallfront(b1f, i);
    }
    for (i = b1f; xb2[i] < x1b2; i = p2[i])
        ;
    return wallfront(i, b2f);
}

void updatesector(long x, long y, short *sectnum) {
    walltype *wal;
    long i, j;

    if (inside(x, y, *sectnum) == 1) return;

    if (*sectnum >= 0 && *sectnum < numsectors) {
        wal = &wall[sector[*sectnum].wallptr];
        for (j = sector[*sectnum].wallnum; j > 0; j--, wal++) {
            i = wal->nextsector;
            if (i >= 0 && inside(x, y, (short)i) == 1) {
                *sectnum = i;
                return;
            }
        }
    }

    for (i = numsectors - 1; i >= 0; i--) {
        if (inside(x, y, (short)i) == 1) {
            *sectnum = i;
            return;
        }
    }
    *sectnum = -1;
}

int setsprite(short slot, long x, long y, long z) {
    short dest;

    sprite[slot].y = y;
    sprite[slot].z = z;
    dest = sprite[slot].sectnum;
    sprite[slot].x = x;
    updatesector(x, y, &dest);
    if (dest < 0) return -1;
    if (dest != sprite[slot].sectnum) changespritesect(slot, dest);
    return 0;
}

int nextsectorneighborz(short sectnum, long thez, short topbottom, short direction) {
    walltype *wal;
    long i, testz, nextz;
    short best;

    if ((int)direction == 1) nextz = 0x7fffffffL;
    else nextz = (-0x7fffffffL - 1);
    best = -1;
    wal = &wall[sector[sectnum].wallptr];
    for (i = sector[sectnum].wallnum; i > 0; wal++, i--) {
        if (wal->nextsector < 0) continue;
        if ((int)topbottom == 1) {
            testz = sector[wal->nextsector].floorz;
            if ((int)direction == 1) {
                if (testz > thez && testz < nextz) {
                    nextz = testz;
                    best = wal->nextsector;
                }
            } else if (testz < thez && testz > nextz) {
                nextz = testz;
                best = wal->nextsector;
            }
        } else {
            testz = sector[wal->nextsector].ceilingz;
            if ((int)direction == 1) {
                if (testz > thez && testz < nextz) {
                    nextz = testz;
                    best = wal->nextsector;
                }
            } else if (testz < thez && testz > nextz) {
                nextz = testz;
                best = wal->nextsector;
            }
        }
    }
    return best;
}

int sectorofwall(short theline) {
    long i, gap;

    if (theline < 0 || theline >= numwalls) return -1;
    i = wall[theline].nextwall;
    if (i >= 0) return wall[i].nextsector;

    gap = numsectors >> 1;
    i = gap;
    while (gap > 1) {
        gap >>= 1;
        if (sector[i].wallptr < theline) i += gap;
        else i -= gap;
    }
    while (sector[i].wallptr > theline) i--;
    while (sector[i].wallptr + sector[i].wallnum <= theline) i++;
    return i;
}

/* Angle octants adapted from Lot7P-RE (d1cb55e), angle_and_sqrt.c.
 * This engine keeps six fractional bits in radarang. */
extern short radarang[];

int getangle(int x, int y) {
    if ((x | y) == 0)
        return 0;
    if (x == 0)
        return 512 + ((y < 0) << 10);
    if (y == 0)
        return (x < 0) << 10;
    if (x == y)
        return 256 + ((x < 0) << 10);
    /* Wrap negation and products to 32 bits before signed division. */
    if (x == (int)(0U - (unsigned)y))
        return 768 + ((x > 0) << 10);
    if (klabs(x) > klabs(y))
        return ((radarang[160 + (int)(160U * y) / x] >> 6)
                + ((x < 0) << 10) + 2048) & 2047;
    return ((radarang[160 - (int)(160U * x) / y] >> 6)
            + 512 + ((y < 0) << 10) + 2048) & 2047;
}

/* DOS interrupt helpers from Build PRAGMAS.H. The mouse-present flag is
 * a byte. The driver writes relative motion and button state as words. */
extern unsigned char moustat;
extern int setupmouse(void);
extern void readmousexy(short *, short *);
extern void readmousebstatus(short *);
extern void int5(void);
#pragma aux setupmouse = "mov ax, 0" "int 33h" "and eax, 0x0000ffff" modify exact [eax]
#pragma aux readmousexy = "mov ax, 11" "int 33h" "mov [esi], cx" "mov [edi], dx" \
    parm [esi][edi] modify exact [eax ebx ecx edx]
#pragma aux readmousebstatus = "mov ax, 5" "int 33h" "mov [esi], ax" \
    parm [esi] modify exact [eax ebx ecx edx]
#pragma aux int5 = "int 5"

int initmouse(void) {
    return moustat = setupmouse();
}

void getmousevalues(short *x, short *y, short *buttons) {
    if (moustat == 0) {
        *x = 0;
        *y = 0;
        *buttons = 0;
        return;
    }
    readmousexy(x, y);
    readmousebstatus(buttons);
}

void printscreeninterrupt(void) {
    int5();
}

/* Chain mode selects the VGA plane from the low two bits of x.
 * Plotting calls the port library. Reading uses the Watcom intrinsic. */
extern long ylookup[], chainplace, frameplace, chainnumpages;
extern int port_word(unsigned port, int value);
#pragma aux port_word "outpw_";
extern void drawpixel(long where, long color);
extern unsigned char readpixel(long where);
extern unsigned outpw(unsigned port, unsigned value);
#pragma aux drawpixel = "mov byte ptr [edi], al" parm [edi][eax] modify exact
#pragma aux readpixel = "mov al, byte ptr [edi]" parm nomemory [edi] modify exact [eax]
#pragma intrinsic(outpw);

void plotpixel(long x, long y, unsigned char color) {
    if (chainnumpages >= 2) {
        port_word(0x3c4, 2 + (256 << (x & 3)));
        drawpixel(ylookup[y] + (x >> 2) + chainplace, (long)color);
    } else {
        drawpixel(ylookup[y] + x + frameplace, (long)color);
    }
}

unsigned char getpixel(long x, long y) {
    if (chainnumpages >= 2) {
        outpw(0x3ce, 4 + ((x & 3) << 8));
        return readpixel(ylookup[y] + (x >> 2) + chainplace);
    }
    return readpixel(ylookup[y] + x + frameplace);
}

/* The 1995 tile cache reserves permanent tiles at its upper end.
 * See Lot7P-RE tile_cache.c (91864cf) and Deer-RE engine.c (7258d93). */
extern short tilesizx[], tilesizy[];
extern long waloff[];
extern unsigned char picsiz[];
extern long pic, cachesize;
extern void loadtile(short tile);

long allocatepermanenttile(short tile, long width, long height) {
    long size, shift;
    if (width <= 0 || height <= 0 || (tile & ~4095) != 0) {
        return -1;
    }
    size = (unsigned long)width * height;
    if ((long)((unsigned long)cachesize - size) < 0x40000) {
        return -1;
    }
    cachesize = (unsigned long)cachesize - size;
    waloff[tile] = (unsigned long)pic + cachesize;
    tilesizx[tile] = width;
    tilesizy[tile] = height;
    picanm[tile] = 0;

    shift = 15;
    while (shift > 0 && (1L << shift) > width) {
        --shift;
    }
    picsiz[tile] = (unsigned char)shift;
    shift = 15;
    while (shift > 0 && (1L << shift) > height) {
        --shift;
    }
    picsiz[tile] += (unsigned char)(shift << 4);
    initcache(pic, cachesize);
    return waloff[tile];
}

/* Column-major tiles wrap at the source edges. Clip the destination
 * and preserve the original copy order when the two tiles overlap. */
void copytilepiece(long src, long sx, long sy, long width, long height,
                   long dst, long dx, long dy) {
    unsigned char *from, *to, color;
    long sw, sh, dw, dh, i, j, x1, y1, x2, y2;

    sw = tilesizx[src];
    sh = tilesizy[src];
    dw = tilesizx[dst];
    dh = tilesizy[dst];
    if (sw > 0 && sh > 0 && dw > 0 && dh > 0) {
        if (!waloff[src]) {
            loadtile(src);
        }
        if (!waloff[dst]) {
            loadtile(dst);
        }
        x1 = sx;
        for (i = 0; i < width; i++) {
            y1 = sy;
            for (j = 0; j < height; j++) {
                x2 = (unsigned long)dx + i;
                y2 = (unsigned long)dy + j;
                if (x2 >= 0 && y2 >= 0 && x2 < dw && y2 < dh) {
                    from = (unsigned char *)(waloff[src] + x1 * sh + y1);
                    to = (unsigned char *)(waloff[dst] + x2 * dh + y2);
                    color = *from;
                    if ((int)color != 255) {
                        *to = color;
                    }
                }
                if (++y1 >= sh) {
                    y1 = 0;
                }
            }
            if (++x1 >= sw) {
                x1 = 0;
            }
        }
    }
}

void precache(void) {
    long i;
    short tile;
    for (i = 0; i < numsectors; i++) {
        tile = sector[i].ceilingpicnum;
        if (!waloff[tile]) {
            loadtile(tile);
        }
        tile = sector[i].floorpicnum;
        if (!waloff[tile]) {
            loadtile(tile);
        }
    }
    for (i = 0; i < numwalls; i++) {
        tile = wall[i].picnum;
        if (!waloff[tile]) {
            loadtile(tile);
        }
    }
    for (i = 0; i < 4096; i++) {
        if ((int)sprite[i].statnum < 1024) {
            tile = sprite[i].picnum;
            if (!waloff[tile]) {
                loadtile(tile);
            }
        }
    }
}

/* Glyph walk adapted from Lot7P-RE screen_text_and_projection.c
 * (1683d09). Here the narrow font starts one bit and one pixel in. */
extern unsigned char textfont[], smalltextfont[];
extern unsigned strlen(const char *s);

void printext256(long xpos, long ypos, short fg, short bg, const char *msg, unsigned char small) {
    unsigned char *font;
    long cursor, i, row, col, width, x, y, offset;
    short ch, color;

    cursor = xpos;
    if ((int)small == 1) {
        font = smalltextfont;
        width = 4;
        offset = 1;
    } else {
        font = textfont;
        width = 8;
        offset = 0;
    }
    for (i = 0; (unsigned)i < strlen(msg); i++) {
        ch = (unsigned char)msg[i];
        for (row = 0; row < 8; row++) {
            for (col = 0; col < width; col++) {
                if (((1 << (7 - offset - col)) & font[(ch << 3) + row]) > 0) {
                    color = fg;
                } else if (bg >= 0) {
                    color = bg;
                } else {
                    color = -1;
                }
                if (color >= 0) {
                    y = (unsigned long)row + ypos;
                    x = (unsigned long)cursor + col - offset;
                    if (chainnumpages >= 2) {
                        outpw(0x3c4, 2 + (256 << (x & 3)));
                        drawpixel(ylookup[y] + (x >> 2) + chainplace, color);
                    } else {
                        drawpixel(ylookup[y] + x + frameplace, color);
                    }
                }
            }
        }
        cursor = (unsigned long)cursor + width;
    }
}

extern long xdim, ydim, screen, stereofps, qsetmode;
extern void faketimerhandler(void);
extern void clearbuf(long dest, long count, unsigned long value);
#pragma aux clearbuf = "rep stosd" parm [edi][ecx][eax] modify exact [edi ecx]

/* Build PRAGMAS.H uses the same dword fill for all three display modes. */
void clearview(unsigned long color) {
    if (qsetmode != 200) {
        return;
    }
    color += color << 8;
    color += color << 16;
    if (stereofps) {
        clearbuf(screen, 32000, color);
    } else if (chainnumpages >= 2) {
        outpw(0x3c4, 0xf02);
        clearbuf(chainplace, (xdim * ydim) >> 4, color);
    } else {
        clearbuf(frameplace, (xdim * ydim) >> 2, color);
    }
    faketimerhandler();
}

/* Planar modes adapted from Lot7P-RE vga_modes.c (ef02e74) and
 * Deer-RE engine.c and pragmas.h (0d0c5f4). These DOS builds use
 * paired word outputs for the start address and plane selection. */
extern long pageoffset, ydim16;
extern void setvmode(unsigned);
#pragma aux setvmode = "int 10h" parm [eax]
extern void koutp(unsigned, unsigned);
#pragma aux koutp = "out dx,al" parm [edx] [eax] modify exact
extern unsigned kinp(unsigned);
#pragma aux kinp = "in al,dx" parm nomemory [edx] value [eax] modify exact [eax]
extern void fillscreen16(long, long, long);
#pragma aux fillscreen16 = "mov dx,0x3ce" "shl ax,8" "out dx,ax" "mov ax,0xff08" \
    "out dx,ax" "shr ecx,5" "add edi,0xa0000" "rep stosd" \
    parm [edi] [eax] [ecx] modify exact [eax ecx edx edi]

void qsetmode640350(void) {
    if (qsetmode != 350) {
        if (stereofps) {
            stereofps = 1;
        }
        setvmode(0x10);
        pageoffset = 0;
        ydim16 = 350;
        outpw(0x3d4, 12 + ((pageoffset >> 11) << 8));
        outpw(0x3ce, 0x0f00);
        outpw(0x3ce, 0x0f01);
        fillscreen16(0, 0, 640 * 350);
    }
    qsetmode = 350;
}

/* Split the 480-line display after row 335. The low 144 rows occupy
   the start of VGA memory. The map page follows them. */
void qsetmode640480(void) {
    if (qsetmode != 480) {
        if (stereofps) {
            stereofps = 1;
        }
        setvmode(0x12);
        outpw(0x3d4, 24 + (79 << 8));
        koutp(0x3d4, 7);
        koutp(0x3d5, (kinp(0x3d5) & 0xef) | 0x10);
        koutp(0x3d4, 9);
        koutp(0x3d5, kinp(0x3d5) & 0xbf);
        pageoffset = 640 * 144;
        outpw(0x3d4, 12 + ((pageoffset >> 11) << 8));
        outpw(0x3ce, 0x0f00);
        outpw(0x3ce, 0x0f01);
        fillscreen16(0, 8, 640 * 144);
        fillscreen16(80 * 144, 0, 640 * 336);
        pageoffset = 640 * 144;
        ydim16 = 336;
    }
    qsetmode = 480;
}

void clear2dscreen(void) {
    long address = pageoffset >> 3;
    if (qsetmode == 350) {
        fillscreen16(address, 0, 640 * 350);
    } else if (qsetmode == 480) {
        if (ydim16 <= 336) {
            fillscreen16(address, 0, 640 * 336);
        } else {
            fillscreen16(address, 0, 640 * 480);
        }
    }
}

/* Deer-RE's viewport clipping with the earlier aspect interface.
 * PowerSlave rebuilds the angle table only when the width changes. */
extern long windowx1, windowx2, windowy1, windowy2;
extern long wx1, wx2, wy1, wy2;
extern long xdimen, ydimen, halfxdimen, viewoffset;
extern short startumost[], startdmost[];
extern void makeradarang(long width);
extern void setaspect(long aspect);
extern long divscale16(long x, long y);
#pragma aux divscale16 = "mov edx,eax" "sar edx,31" "shld edx,eax,16" "shl eax,16" "idiv ebx" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]

void setview(long x1, long y1, long x2, long y2) {
    long i, previous;

    windowx1 = x1;
    wx1 = (unsigned long)x1 << 12;
    windowy1 = y1;
    wy1 = (unsigned long)y1 << 12;
    windowx2 = x2;
    wx2 = (x2 + 1UL) << 12;
    windowy2 = y2;
    wy2 = (y2 + 1UL) << 12;
    previous = xdimen;
    xdimen = x2 - x1 + 1;
    halfxdimen = xdimen >> 1;
    ydimen = y2 - y1 + 1;
    if (xdimen != previous) {
        makeradarang(xdimen);
    }
    setaspect(divscale16(ydim * 320, xdim * 200));
    for (i = 0; i < windowx1; i++) {
        startumost[i] = 1;
        startdmost[i] = 0;
    }
    for (i = windowx1; i <= windowx2; i++) {
        startumost[i] = windowy1;
        startdmost[i] = windowy2 + 1;
    }
    for (i = windowx2 + 1; i < xdim; i++) {
        startumost[i] = 1;
        startdmost[i] = 0;
    }
    viewoffset = windowy1 * xdim + windowx1;
}

/* The routines below adapt ENGINE.C, BUILD.H and PRAGMAS.H from
 * gamesrc-ver-recreation/build (88ffca1b). The timer can advance between reads. */
extern int printf(const char *fmt, ...);

void showengineinfo(void) {
    if (totalclock != 0) {
        long rate = (numframes * 12000L) / totalclock;
        printf("%d.%1d%1d frames per second\n", (short)(rate / 100),
               (short)((rate / 10) % 10), (short)(rate % 10));
    }
}

extern unsigned short sqrtable[2048];
extern int ksqrtasm(int value);
#pragma aux ksqrtasm = \
    "test eax, eax" \
    "jns skipnegate" \
    "neg eax" \
    "skipnegate: bsr ecx, eax" \
    "cmp cl, 11" \
    "jge short over2048" \
    "movzx eax, word ptr sqrtable[eax*2]" \
    "jmp short end" \
    "over2048: sub cl, 9" \
    "and cl, 0xfe" \
    "sar eax, cl" \
    "movzx eax, word ptr sqrtable[eax*2]" \
    "sar cl, 1" \
    "shl eax, cl" \
    "end: sar eax, 10" \
    parm nomemory [eax] \
    modify exact [eax ebx ecx edx]

int ksqrt(int value) {
    return ksqrtasm(value);
}

/* VGA timing sequences use the global dimensions selected by setgamemode.
 * The two parameters are retained for the historical interface.
 * The caller must have selected one of the eleven supported heights. */
int setxmode(long width, long height) {
    long vlinum;

    koutp(0x3d4, 0x11);
    koutp(0x3d5, kinp(0x3d5) & 0x7f);
    outpw(0x03d4, 0x0014);
    outpw(0x03d4, 0xe317);
    outpw(0x03c4, 0x0604);

    switch (xdim) {
        case 256:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, kinp(0x03cc) & 0xf3);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x5f00);
            outpw(0x03d4, 0x8203);
            outpw(0x03d4, 0x4e04);
            outpw(0x03d4, 0x9605);
            break;
        case 320:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, kinp(0x03cc) & 0xf3);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x5f00);
            outpw(0x03d4, 0x8203);
            outpw(0x03d4, 0x5404);
            outpw(0x03d4, 0x8005);
            break;
        case 360:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0xf3) | 0x04);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x6b00);
            outpw(0x03d4, 0x8e03);
            outpw(0x03d4, 0x5e04);
            outpw(0x03d4, 0x8a05);
            break;
        case 400:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0xf3) | 0x04);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x7400);
            outpw(0x03d4, 0x9203);
            outpw(0x03d4, 0x6504);
            outpw(0x03d4, 0x6c04);
            outpw(0x03d4, 0x8105);
            break;
        default:
            return -1;
    }
    outpw(0x03d4, (((xdim >> 2) - 1) << 8) + 0x01);
    outpw(0x03d4, ((xdim >> 2) << 8) + 0x02);
    outpw(0x03d4, ((xdim >> 3) << 8) + 0x13);

    switch (ydim) {
        case 300:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x80);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x4606);
            outpw(0x03d4, 0x1f07);
            outpw(0x03d4, 0x4009);
            outpw(0x03d4, 0x3110);
            outpw(0x03d4, 0x8011);
            outpw(0x03d4, 0x2b12);
            outpw(0x03d4, 0x2f15);
            outpw(0x03d4, 0x4416);
            break;
        case 350:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x80);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x7c06);
            outpw(0x03d4, 0x1f07);
            outpw(0x03d4, 0x4009);
            outpw(0x03d4, 0x6210);
            outpw(0x03d4, 0x8011);
            outpw(0x03d4, 0x5d12);
            outpw(0x03d4, 0x5d15);
            outpw(0x03d4, 0x7a16);
            break;
        case 360:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x40);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0xbf06);
            outpw(0x03d4, 0x1f07);
            outpw(0x03d4, 0x4009);
            outpw(0x03d4, 0x8810);
            outpw(0x03d4, 0x8511);
            outpw(0x03d4, 0x6712);
            outpw(0x03d4, 0x6d15);
            outpw(0x03d4, 0xba16);
            break;
        case 400: case 200:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x40);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0xbf06);
            outpw(0x03d4, 0x1f07);
            outpw(0x03d4, 0x4009);
            outpw(0x03d4, 0x9c10);
            outpw(0x03d4, 0x8e11);
            outpw(0x03d4, 0x8f12);
            outpw(0x03d4, 0x9615);
            outpw(0x03d4, 0xb916);
            break;
        case 480: case 240:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x0d06);
            outpw(0x03d4, 0x3e07);
            outpw(0x03d4, 0x4009);
            outpw(0x03d4, 0xea10);
            outpw(0x03d4, 0xac11);
            outpw(0x03d4, 0xdf12);
            outpw(0x03d4, 0xe715);
            outpw(0x03d4, 0x0616);
            break;
        case 512: case 256:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x2306);
            outpw(0x03d4, 0xb207);
            outpw(0x03d4, 0x6009);
            outpw(0x03d4, 0x0a10);
            outpw(0x03d4, 0xac11);
            outpw(0x03d4, 0xff12);
            outpw(0x03d4, 0x0715);
            outpw(0x03d4, 0x1a16);
            break;
        case 540: case 270:
            outpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            outpw(0x03c4, 0x0300);
            outpw(0x03d4, 0x3006);
            outpw(0x03d4, 0xf007);
            outpw(0x03d4, 0x6009);
            outpw(0x03d4, 0x2010);
            outpw(0x03d4, 0xa911);
            outpw(0x03d4, 0x1b12);
            outpw(0x03d4, 0x1f15);
            outpw(0x03d4, 0x2f16);
            break;
    }
    switch (ydim) {
        case 200: case 240: case 256: case 270:
            vlinum = 1;
            break;
        case 300: case 350: case 360: case 400: case 480: case 512: case 540:
            vlinum = 0;
            break;
    }
    koutp(0x3d4, 0x09);
    koutp(0x3d5, (kinp(0x3d5) & 0xe0) | (vlinum & 0x1f));
    return 0;
}

extern long scale(long value, long mul, long div);
#pragma aux scale = \
    "imul ebx" \
    "idiv ecx" \
    parm nomemory [eax][ebx][ecx] \
    modify exact [eax edx]

/* Move the requested endpoint just inside the closest blocking line.
 * This revision stores the four coordinates in separate arrays. */
long raytrace(long x3, long y3, long *x4, long *y4) {
    long x1, y1, x2, y2, bot, topu, nintx, ninty, cnt, z, hitwall;
    long x21, y21, x43, y43;

    hitwall = -1;
    for (z = clipnum - 1; z >= 0; z--) {
        x1 = clipx1[z];
        x2 = clipx2[z];
        x21 = x2 - x1;
        y1 = clipy1[z];
        y2 = clipy2[z];
        y21 = y2 - y1;

        topu = x21 * (y3 - y1) - (x3 - x1) * y21;
        if (topu <= 0) continue;
        if (x21 * (*y4 - y1) > (*x4 - x1) * y21) continue;
        x43 = *x4 - x3;
        y43 = *y4 - y3;
        if (x43 * (y1 - y3) > (x1 - x3) * y43) continue;
        if (x43 * (y2 - y3) <= (x2 - x3) * y43) continue;
        bot = x43 * y21 - x21 * y43;
        if (bot == 0) continue;

        /* Back off until rounding puts the point on the original side. */
        cnt = 256;
        do {
            cnt--;
            if (cnt < 0) {
                *x4 = x3;
                *y4 = y3;
                return z;
            }
            nintx = x3 + scale(x43, topu, bot);
            ninty = y3 + scale(y43, topu, bot);
            topu--;
        } while (x21 * (ninty - y1) <= (nintx - x1) * y21);

        if (klabs(x3 - nintx) + klabs(y3 - ninty) < klabs(x3 - *x4) + klabs(y3 - *y4)) {
            *x4 = nintx;
            *y4 = ninty;
            hitwall = z;
        }
    }
    return hitwall;
}

extern long stereopixelwidth, page;
extern void copybuf(const void *from, void *to, long words);
#pragma aux copybuf = \
    "rep movsd" \
    parm [esi][edi][ecx] \
    modify exact [ecx esi edi]

/* The second eye straddles the VGA bank boundary. */
void stereoblit(long eye, char *buffer) {
    if (stereopixelwidth >= 0) {
        if (eye == 0) {
            outp(0x3d4, 0x35);
            outp(0x3d5, page);
            copybuf(buffer + stereopixelwidth, (void *)0xa0000, 64000 >> 2);
        } else {
            outp(0x3d4, 0x35);
            outp(0x3d5, page + 1);
            copybuf(buffer, (void *)0xa4000, 49152 >> 2);
            outp(0x3d4, 0x35);
            outp(0x3d5, page + 2);
            copybuf(buffer + 49152, (void *)0xa0000, 14848 >> 2);
        }
    }
}

extern unsigned char tablesloaded;
extern long reciptable[1024];
extern short sintable[2048];
extern unsigned char britable[16][64];
extern void initksqrt(void);

void loadtables(void) {
    long i, fil;

    if (!tablesloaded) {
        initksqrt();
        reciptable[0] = 0x7fffffff;
        for (i = 1; i < 1024; i++) {
            reciptable[i] = (1L << 30) / i;
        }
        if ((fil = kopen4load("tables.dat", 0)) != -1) {
            kread(fil, sintable, 4096);
            /* Skip the legacy table before the 320 angle samples. */
            klseek(fil, 4096, 1);
            kread(fil, radarang, 640);
            radarang[320] = 16384;
            kread(fil, textfont, 1024);
            kread(fil, smalltextfont, 1024);
            kread(fil, britable, 1024);
            kclose(fil);
        }
        tablesloaded = 1;
    }
}

/* Adapted from Fate-RE src/engine/setbrightness.c (3bfdc842).
 * This version reads the global palette and selects the DAC grid in mode 6. */
extern long curbrightness, ooption0;
extern unsigned char *palookup[];
extern unsigned char palette[768];

void setbrightness(long level) {
    long i, j, intensity, shade;
    unsigned char *dest;

    curbrightness = level & 255;
    if (curbrightness < 0)
        curbrightness = 0;
    if (curbrightness > 15)
        curbrightness = 15;

    /* Mode 6 reduces the palette to sixteen shades before writing the DAC. */
    if (ooption0 == 6) {
        /* The final stride can pass the end of the 32 by 256 table. */
        for (i = 0; i < 256; i++) {
            intensity = palette[i * 3 + 1] + palette[i * 3] + palette[i * 3 + 2];
            intensity >>= 1;
            dest = palookup[0] + i;
            for (j = 0; j < 32; j++) {
                shade = ((31 - j) * intensity) >> 7;
                if (shade > 15)
                    shade = 15;
                *dest = shade;
                dest = (unsigned char *)((unsigned long)dest + 256);
            }
        }

        /* Red steps across the grid. Blue changes once per row. */
        koutp(0x3c8, 0);
        for (j = 0; j < 16; j++)
            for (i = 0; i < 16; i++) {
                koutp(0x3c9, britable[curbrightness][i << 2]);
                koutp(0x3c9, 0);
                shade = j;
                koutp(0x3c9, britable[curbrightness][shade << 2]);
            }
        return;
    }

    koutp(0x3c8, 0);
    for (i = 0; i < 768; i++)
        koutp(0x3c9, britable[curbrightness][palette[i]]);
}

/* Adapted from Fate-RE src/engine/clippoly4.c (3bfdc842). PowerSlave
 * takes whole-pixel clipping bounds and walks the quad in 16.16. The
 * original alternates the two vertex lists between the X and Y passes. */
extern long rx1[], ry1[], rx2[], ry2[];

/* The edge test uses the sign bit of a wrapping coordinate difference. */
#define CLIP_DELTA(a, b) ((long)((unsigned long)(a) - (unsigned long)(b)))

long clippoly4(long cx1, long cy1, long cx2, long cy2) {
    long n, nn, z, zz, x, x1, x2, y, y1, y2, t;

    cx1 = (unsigned long)cx1 << 16;
    cy1 = (unsigned long)cy1 << 16;
    cx2 = (unsigned long)cx2 << 16;
    cy2 = (unsigned long)cy2 << 16;

    nn = 0;
    z = 0;
    do {
        zz = (z + 1) & 3;
        x1 = rx1[z];
        x2 = CLIP_DELTA(rx1[zz], x1);
        if (cx1 <= x1 && x1 <= cx2) {
            rx2[nn] = x1;
            ry2[nn] = ry1[z];
            nn++;
        }

        /* Visit both boundaries in the direction of the edge. */
        if (x2 <= 0) x = cx2; else x = cx1;
        t = CLIP_DELTA(x, x1);
        if ((CLIP_DELTA(t, x2) ^ t) < 0) {
            rx2[nn] = x;
            ry2[nn] = (unsigned long)ry1[z] + scale(t, CLIP_DELTA(ry1[zz], ry1[z]), x2);
            nn++;
        }

        if (x2 <= 0) x = cx1; else x = cx2;
        t = CLIP_DELTA(x, x1);
        if ((CLIP_DELTA(t, x2) ^ t) < 0) {
            rx2[nn] = x;
            ry2[nn] = (unsigned long)ry1[z] + scale(t, CLIP_DELTA(ry1[zz], ry1[z]), x2);
            nn++;
        }
        z = zz;
    } while (z != 0);
    if (nn < 3) return 0;

    n = 0;
    z = 0;
    do {
        zz = z + 1;
        if (zz == nn) zz = 0;
        y1 = ry2[z];
        y2 = CLIP_DELTA(ry2[zz], y1);
        if (cy1 <= y1 && y1 <= cy2) {
            ry1[n] = y1;
            rx1[n] = rx2[z];
            n++;
        }

        if (y2 <= 0) y = cy2; else y = cy1;
        t = CLIP_DELTA(y, y1);
        if ((CLIP_DELTA(t, y2) ^ t) < 0) {
            ry1[n] = y;
            rx1[n] = (unsigned long)rx2[z] + scale(t, CLIP_DELTA(rx2[zz], rx2[z]), y2);
            n++;
        }

        if (y2 <= 0) y = cy1; else y = cy2;
        t = CLIP_DELTA(y, y1);
        if ((CLIP_DELTA(t, y2) ^ t) < 0) {
            ry1[n] = y;
            rx1[n] = (unsigned long)rx2[z] + scale(t, CLIP_DELTA(rx2[zz], rx2[z]), y2);
            n++;
        }
        z = zz;
    } while (z != 0);
    return n;
}

#undef CLIP_DELTA

/* The 1995 vertical scaler normalizes the unsigned magnitude with
 * the exponent of a single-precision float. The 1,024-entry table
 * above supplies the reciprocal, with the sign restored last. */
extern long fpuasm;
extern long krecipasm(long value);
#pragma aux krecipasm = \
    "mov edx,eax" \
    "test eax,eax" \
    "jns positive" \
    "neg eax" \
    "positive: mov fpuasm,eax" \
    "fild dword ptr fpuasm" \
    "fstp dword ptr fpuasm" \
    "mov ecx,fpuasm" \
    "shr ecx,23" \
    "sub cl,136" \
    "jns scaled" \
    "mov eax,reciptable[eax*4]" \
    "jmp signcheck" \
    "scaled: shr eax,cl" \
    "mov eax,reciptable[eax*4]" \
    "shr eax,cl" \
    "signcheck: test edx,edx" \
    "jns done" \
    "neg eax" \
    "done:" \
    parm [eax] modify exact [eax ebx ecx edx]

extern long mulscale24(long a, long b);
#pragma aux mulscale24 = "imul ebx" "shrd eax,edx,24" \
    parm nomemory [eax][ebx] modify exact [eax edx]

extern long tvlineasm1(long, long, long, long, long, long);
#pragma aux tvlineasm1 parm [eax][ebx][ecx][edx][esi][edi];
extern long mvlineasm1(long, long, long, long, long, long);
#pragma aux mvlineasm1 parm [eax][ebx][ecx][edx][esi][edi];

extern long swall[], lwall[], globvis, globalshade, globalpal;
extern long globalyscale, globalzd, globalhoriz, globalxpanning;
extern short globalpicnum, globalshiftval, numpalookups;
extern short uwall[], dwall[];
extern unsigned char translucloaded;

/* Masked wall column adapted from Ken Silverman's ENGINE.C. The
 * LameDuke reconstruction retains the older six-register rasterizers.
 * This revision clips against the start of the window and scales the
 * reciprocal before shading. Declare the long temporaries first to
 * keep the clipped bottom in DI and spill the top to the last slot. */
void transmaskvline(long x) {
    long vplc, vinc, p, bufplc, palookupoffs, linum, shade;
    short y1v, y2v;

    if (x < 0 || x >= xdimen || swall[x] <= 4L) return;

    y1v = uwall[x] > startumost[x + windowx1] - windowy1
        ? uwall[x] : startumost[x + windowx1] - windowy1;
    y2v = dwall[x] < startdmost[x + windowx1] - windowy1
        ? dwall[x] : startdmost[x + windowx1] - windowy1;
    y2v--;
    if (y2v < y1v) return;

    vinc = (unsigned long)krecipasm(swall[x]) << 2;
    shade = (unsigned long)mulscale24(vinc, globvis) + globalshade;
    if (shade < 0) shade = 0;
    if (shade >= numpalookups) shade = numpalookups - 1;
    palookupoffs = (unsigned long)palookup[globalpal] + (shade << 8);

    vinc = (unsigned long)vinc * globalyscale;
    vplc = globalzd + (unsigned long)vinc * (y1v - globalhoriz + 1);

    linum = (unsigned long)(lwall[x] >> 6) + globalxpanning;
    linum = (linum % tilesizx[globalpicnum]) * tilesizy[globalpicnum];
    bufplc = (unsigned long)waloff[globalpicnum] + linum;
    if (chainnumpages >= 2)
        p = (unsigned long)ylookup[y1v] + ((x + viewoffset) >> 2) + chainplace;
    else
        p = (unsigned long)ylookup[y1v] + x + frameplace + viewoffset;

    if (translucloaded == 0)
        mvlineasm1(vinc, palookupoffs, ((y2v - y1v) << 8) + globalshiftval,
                   vplc, bufplc, p);
    else
        tvlineasm1(vinc, palookupoffs, ((y2v - y1v) << 8) + globalshiftval,
                   vplc, bufplc, p);
}

/* The packed tile mask and plane loop follow early Build. Watcom
 * sign-extends the short tile into EAX for the bit-set helper. */
extern unsigned char gotpic[];
extern long globalorientation;
extern void setgotpic(short tile);
#pragma aux setgotpic = "mov ecx,eax" "shr eax,3" "mov ebx,0x01010101" \
    "rol ebx,cl" "or byte ptr gotpic[eax],bl" \
    parm [eax] modify exact [eax ebx ecx]
extern void maskwallscan(long, long, short *, short *, long *, long *);
extern void transmaskvline2(long x);

/* Fall back to the opaque scanner when no translucency table is
 * loaded. Paired columns are adjacent on a linear screen and four
 * pixels apart in each VGA plane. */
void transmaskwallscan(long x1, long x2) {
    unsigned char startplane, plane;
    long x, startx;

    if (!translucloaded) {
        maskwallscan(x1, x2, uwall, dwall, swall, lwall);
        return;
    }
    setgotpic(globalpicnum);
    if (tilesizx[globalpicnum] <= 0 || tilesizy[globalpicnum] <= 0) return;
    if (!waloff[globalpicnum]) loadtile(globalpicnum);
    if ((globalorientation & 256) > 0) {
        globalyscale = 0UL - globalyscale;
        globalzd = 0UL - globalzd;
    }

    if (chainnumpages >= 2) {
        plane = (x1 + viewoffset) & 3;
        startplane = plane;
        if (x2 - x1 < 4) startplane = (x2 + 1 + viewoffset) & 3;
        startx = x1;
        do {
            koutp(0x3c5, 1 << plane);
            outpw(0x3ce, 4 + (((short)plane & 3) << 8));
            x = startx;
            while (startumost[x + windowx1] > startdmost[x + windowx1] && x <= x2) x += 4;
            while (x <= x2 - 4) {
                transmaskvline2(x);
                x += 8;
            }
            while (x <= x2) {
                transmaskvline(x);
                x += 4;
            }
            plane = (plane + 1) & 3;
            startx++;
        } while (plane != startplane);
    } else {
        x = x1;
        while (startumost[x + windowx1] > startdmost[x + windowx1] && x <= x2) x++;
        while (x <= x2 - 1) {
            transmaskvline2(x);
            x += 2;
        }
        while (x <= x2) {
            transmaskvline(x);
            x++;
        }
    }
    faketimerhandler();
}

extern unsigned char vidoption;
extern long chainsiz, numpages;

/* Each glyph is 8 by 8 in a column-major tile with 64-pixel columns.
 * The low nibble selects its column group, the high nibble its row. */
void printext(long x, long y, const unsigned char *buffer, short tilenum,
              unsigned char invisiblecol) {
    long p, startp, bufplc;
    const unsigned char *ptr;
    unsigned char plane, dat;
    short stride, col, row, i;
    long dapage, pagestart;
    long glyph;

    if (!waloff[tilenum]) loadtile(tilenum);
    setgotpic(tilenum);
    bufplc = waloff[tilenum];

    if (chainnumpages >= 2) pagestart = 0xa0000;
    for (dapage = 0; dapage < numpages; dapage++) {
        if (chainnumpages >= 2) {
            startp = ylookup[y] + (x >> 2) + pagestart;
            plane = x & 3;
            stride = ylookup[1];
        } else {
            startp = ylookup[y] + x + frameplace;
            stride = xdim;
            if ((int)vidoption == 2) koutp(0x3cd, dapage + (dapage << 4));
            if ((int)vidoption == 3) outpw(0x3ce, 9 + (dapage << 12));
            if ((int)vidoption == 4) outpw(0x3d4, 0x35 + (dapage << 8));
        }

        i = 0;
        while (buffer[i] != 0) {
            glyph = buffer[i];
            ptr = (const unsigned char *)(bufplc + ((glyph & 15) << 9));
            ptr += (glyph >> 4) << 3;
            for (col = 0; (int)col < 8; col++) {
                p = startp;
                if (chainnumpages >= 2) outpw(0x3c4, 2 + (256 << (plane & 3)));
                if ((int)invisiblecol == 255) {
                    for (row = 0; (int)row < 8; row++) {
                        dat = *ptr;
                        if ((int)dat != 255) drawpixel(p, (long)dat);
                        p += stride;
                        ptr++;
                    }
                } else {
                    for (row = 0; (int)row < 8; row++) {
                        dat = *ptr;
                        if ((int)dat == 255) dat = invisiblecol;
                        drawpixel(p, dat);
                        p += stride;
                        ptr++;
                    }
                }
                if (chainnumpages >= 2) {
                    plane++;
                    if ((long)(plane & 3) == 0) startp++;
                } else {
                    startp++;
                }
                ptr += 64 - 8;
            }
            i++;
        }
        if (chainnumpages >= 2) pagestart += chainsiz;
    }
    if ((int)vidoption == 2) koutp(0x3cd, page + (page << 4));
    if ((int)vidoption == 3) outpw(0x3ce, 9 + (page << 12));
    if ((int)vidoption == 4) outpw(0x3d4, 0x35 + (page << 8));
}

long krecip(long value) {
    return krecipasm(value);
}

/* Rotation and sprite lists adapted from Fate-RE (0469d1ee). The two
 * signed products share one right shift, with 14 fractional bits. */
extern long dmulscale14(long, long, long, long);
#pragma aux dmulscale14 = \
    "imul ebx" \
    "xchg esi, eax" \
    "mov ebx, edx" \
    "imul edi" \
    "add eax, esi" \
    "adc edx, ebx" \
    "shrd eax, edx, 14" \
    parm nomemory [eax][ebx][esi][edi] \
    modify exact [eax ebx edx esi];

void rotatepoint(long pivot_x, long pivot_y, long x, long y, short angle,
                 long *out_x, long *out_y) {
    long cosine = sintable[(angle + 2560) & 2047];
    long sine = sintable[(angle + 2048) & 2047];

    /* Each difference and negation wraps before the signed products. */
    x = (long)((unsigned long)x - (unsigned long)pivot_x);
    y = (long)((unsigned long)y - (unsigned long)pivot_y);
    *out_x = dmulscale14(x, cosine, (long)(0UL - (unsigned long)y), sine)
           + (unsigned long)pivot_x;
    *out_y = dmulscale14(y, cosine, x, sine) + (unsigned long)pivot_y;
}

#define MAXWALLS 8192
#define MAXSECTORS 1024
#define MAXSTATUS 1024
#define MAXSPRITES 4096

extern short headspritesect[], prevspritesect[], nextspritesect[];
extern short headspritestat[], prevspritestat[], nextspritestat[];

void initspritelists(void) {
    long i;

    /* The extra sector and status head entries own the unused slots. */
    for (i = 0; i < MAXSECTORS; i++)
        headspritesect[i] = -1;
    headspritesect[MAXSECTORS] = 0;
    for (i = 0; i < MAXSPRITES; i++) {
        prevspritesect[i] = i - 1;
        nextspritesect[i] = i + 1;
        sprite[i].sectnum = MAXSECTORS;
    }
    prevspritesect[0] = -1;
    nextspritesect[MAXSPRITES - 1] = -1;

    for (i = 0; i < MAXSTATUS; i++)
        headspritestat[i] = -1;
    headspritestat[MAXSTATUS] = 0;
    for (i = 0; i < MAXSPRITES; i++) {
        prevspritestat[i] = i - 1;
        nextspritestat[i] = i + 1;
        sprite[i].statnum = MAXSTATUS;
    }
    prevspritestat[0] = -1;
    nextspritestat[MAXSPRITES - 1] = -1;
}

int insertspritesect(short sectnum) {
    short slot;
    if (((long)sectnum >= MAXSECTORS) || (headspritesect[MAXSECTORS] == -1))
        return -1;
    slot = headspritesect[MAXSECTORS];
    headspritesect[MAXSECTORS] = nextspritesect[slot];
    if (headspritesect[MAXSECTORS] >= 0)
        prevspritesect[headspritesect[MAXSECTORS]] = -1;
    prevspritesect[slot] = -1;
    nextspritesect[slot] = headspritesect[sectnum];
    if (headspritesect[sectnum] >= 0)
        prevspritesect[headspritesect[sectnum]] = slot;
    headspritesect[sectnum] = slot;
    sprite[slot].sectnum = sectnum;
    return slot;
}

int insertspritestat(short statnum) {
    short slot;
    if (((long)statnum >= MAXSTATUS) || (headspritestat[MAXSTATUS] == -1))
        return -1;
    slot = headspritestat[MAXSTATUS];
    headspritestat[MAXSTATUS] = nextspritestat[slot];
    if (headspritestat[MAXSTATUS] >= 0)
        prevspritestat[headspritestat[MAXSTATUS]] = -1;
    prevspritestat[slot] = -1;
    nextspritestat[slot] = headspritestat[statnum];
    if (headspritestat[statnum] >= 0)
        prevspritestat[headspritestat[statnum]] = slot;
    headspritestat[statnum] = slot;
    sprite[slot].statnum = statnum;
    return slot;
}

int deletespritesect(short slot) {
    if ((long)sprite[slot].sectnum == MAXSECTORS)
        return -1;

    if (headspritesect[sprite[slot].sectnum] == slot)
        headspritesect[sprite[slot].sectnum] = nextspritesect[slot];

    if (prevspritesect[slot] >= 0)
        nextspritesect[prevspritesect[slot]] = nextspritesect[slot];
    if (nextspritesect[slot] >= 0)
        prevspritesect[nextspritesect[slot]] = prevspritesect[slot];

    if (headspritesect[MAXSECTORS] >= 0)
        prevspritesect[headspritesect[MAXSECTORS]] = slot;
    prevspritesect[slot] = -1;
    nextspritesect[slot] = headspritesect[MAXSECTORS];
    headspritesect[MAXSECTORS] = slot;

    sprite[slot].sectnum = MAXSECTORS;
    return 0;
}

int deletespritestat(short slot) {
    if ((long)sprite[slot].statnum == MAXSTATUS)
        return -1;

    if (headspritestat[sprite[slot].statnum] == slot)
        headspritestat[sprite[slot].statnum] = nextspritestat[slot];

    if (prevspritestat[slot] >= 0)
        nextspritestat[prevspritestat[slot]] = nextspritestat[slot];
    if (nextspritestat[slot] >= 0)
        prevspritestat[nextspritestat[slot]] = prevspritestat[slot];

    if (headspritestat[MAXSTATUS] >= 0)
        prevspritestat[headspritestat[MAXSTATUS]] = slot;
    prevspritestat[slot] = -1;
    nextspritestat[slot] = headspritestat[MAXSTATUS];
    headspritestat[MAXSTATUS] = slot;

    sprite[slot].statnum = MAXSTATUS;
    return 0;
}

/* The aperture read replaces AL. The one-bit mask selects only those
 * eight bits, so the upper register bits do not affect the color. */
extern long readplane(long);
#pragma aux readplane = "mov al, byte ptr [edi]" parm nomemory [edi] value [eax] modify exact [eax]

/* Adapted from Deer-RE (7258d93), with the bit mask computed directly. */
long readpixel16(long p) {
    long mask = 1L << ((p & 7) ^ 7);
    long color;

    if (qsetmode == 480 && ydim16 <= 336 && p >= 640 * 336)
        p -= 640 * 336;
    else
        p += pageoffset;
    p >>= 3;

    koutp(0x3ce, 4);
    koutp(0x3cf, 0);
    color = (readplane(p + 0xa0000) & mask) > 0;
    koutp(0x3cf, 1);
    color += ((readplane(p + 0xa0000) & mask) > 0) << 1;
    koutp(0x3cf, 2);
    color += ((readplane(p + 0xa0000) & mask) > 0) << 2;
    koutp(0x3cf, 3);
    color += ((readplane(p + 0xa0000) & mask) > 0) << 3;
    return color;
}

/* PowerSlave uses option 5 for the four stereo banks. The planar paths
 * clear all pages, even when only one bank is currently visible. */
void clearallviews(unsigned long color) {
    long i;

    if (qsetmode != 200)
        return;
    color += color << 8;
    color += color << 16;
    if (stereofps) {
        if (ooption0 == 5) {
            for (i = 0; i < 4; i++) {
                outpw(0x3d4, 0x35 + (i << 8));
                clearbuf(0xa0000, 65536 >> 2, 0);
            }
        }
        clearbuf(screen, 128000 >> 2, color);
    } else {
        if (vidoption == 0) {
            outpw(0x3c4, 0x0f02);
            clearbuf(0xa0000, 65536 >> 2, 0);
        }
        if ((int)vidoption == 1)
            clearbuf(frameplace, (xdim * ydim) >> 2, 0);
        if ((int)vidoption == 2) {
            for (i = 0; i < 4; i++) {
                koutp(0x3cd, i);
                clearbuf(0xa0000, 64000 >> 2, 0);
            }
        }
        if ((int)vidoption == 3) {
            for (i = 0; i < 4; i++) {
                outpw(0x3ce, 9 + (i << 12));
                clearbuf(0xa0000, 64000 >> 2, 0);
            }
        }
        if ((int)vidoption == 4) {
            for (i = 0; i < 4; i++) {
                outpw(0x3d4, 0x35 + (i << 8));
                clearbuf(0xa0000, 64000 >> 2, 0);
            }
        }
    }
    faketimerhandler();
}

/* Adapted from Fate-RE (530a95c7) and Build ENGINE.C (88ffca1b).
 * The short table stores square roots with ten fractional bits. */
void initksqrt(void) {
    unsigned long index, root, radicand;
    /* Watcom keeps the prior estimate and the squared error in one register. */
    long prior_or_error;

    for (index = 0; index < 2048; ++index) {
        root = 128;
        radicand = index << 20;
        /* Stop when consecutive integer Newton estimates differ by at most one. */
        do {
            prior_or_error = root;
            root = (root + radicand / root) >> 1;
        } while (prior_or_error - root + 1 > 2);

        /* Compare neighboring squares using (root +/- 1)^2 - root^2. */
        prior_or_error = root * root - radicand;
        while (klabs(prior_or_error - 2 * root + 1) < klabs(prior_or_error)) {
            prior_or_error += -(2 * root) + 1;
            --root;
        }
        while (klabs(prior_or_error + 2 * root + 1) < klabs(prior_or_error)) {
            prior_or_error += 2 * root + 1;
            ++root;
        }
        sqrtable[index] = (unsigned short)root;
    }
}

extern long mulscale16(long, long);
#pragma aux mulscale16 = "imul ebx" "shrd eax,edx,16" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]

extern short radarang2[];

/* Interpolate the 320 angular intervals at the current view width. */
void makeradarang(long width) {
    long x, k, frac, pos, step;

    step = divscale16(320, xdimen);
    pos = 0;
    for (x = 0; x < width; x++) {
        frac = pos & 65535;
        k = pos >> 16;
        pos += step;
        if (frac)
            frac = mulscale16(radarang[k + 1] - radarang[k], frac);
        radarang2[x] = (radarang[k] + frac) >> 6;
    }
}

extern long divscale28(long x, long y);
#pragma aux divscale28 = "mov edx,eax" "sar edx,31" "shld edx,eax,28" "shl eax,28" "idiv ebx" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]

extern long xyaspect, yxaspect, xdimenscale, xdimscale;
extern long horizycent, *horizlookup, *horizlookup2;
extern long divscale32(long, long);
#pragma aux divscale32 = "xor eax,eax" "idiv ebx" parm nomemory [edx] [ebx] value [eax] modify exact [eax edx]

/* Rebuild the reciprocal horizon rows only when the ratio changes.
 * The row just above the center has a separate upper limit. */
void setaspect(long aspect) {
    long old, i, scaleval;

    old = xyaspect;
    yxaspect = aspect;
    xyaspect = divscale32(1, yxaspect);
    xdimenscale = scale(xdimen, yxaspect, 320);
    xdimscale = scale(320, xyaspect, xdimen);
    if (xyaspect != old) {
        scaleval = (unsigned long)xyaspect * 320;
        horizlookup2[horizycent - 1] = divscale28(1L << 17, scaleval);
        for (i = ydim * 3 - 1; i >= 0; --i) {
            if (i != horizycent - 1) {
                horizlookup[i] = divscale28(1, i - (horizycent - 1));
                horizlookup2[i] = divscale16(klabs(horizlookup[i]), scaleval);
            }
        }
    }
}

/* The inner loop exchanges two neighboring texels per iteration. */
extern void swapchar(char *, char *);
#pragma aux swapchar = "mov cl,[eax]" "mov ch,[ebx]" "mov [ebx],cl" "mov [eax],ch" \
    parm [eax][ebx] modify exact [ecx]
extern void swapchar2(char *, char *, long);
#pragma aux swapchar2 = "add esi,ebx" "mov cx,[eax]" "mov dl,[ebx]" "mov [ebx],cl" \
    "mov dh,[esi]" "mov [esi],ch" "mov [eax],dx" \
    parm [eax][ebx][esi] modify exact [ecx edx esi]

void squarerotatetile(short tile) {
    long i, j, double_stride, width, height;
    char *row, *column;

    width = tilesizx[tile];
    height = tilesizy[tile];
    if (width == height) {
        /* Walk back from the diagonal. An odd index needs one single swap
           before the paired exchanges can transpose the remaining pixels. */
        double_stride = width << 1;
        for (i = width - 1; i >= 0; i--) {
            row = (char *)(waloff[tile] + i * (width + 1));
            column = row;
            if (i & 1) {
                row--;
                column -= width;
                swapchar(row, column);
            }
            for (j = (i >> 1) - 1; j >= 0; j--) {
                row -= 2;
                column -= double_stride;
                swapchar2(row, column, width);
            }
        }
    }
}

extern short clipsectnum, clipsectorlist[], hitwalls[];
extern void keepaway(long *, long *, short);
extern void getcliplines(long, long, long, long, long, short,
                         long, long, long, unsigned char);

extern long mulscale20(long, long);
#pragma aux mulscale20 = "imul ebx" "shrd eax,edx,20" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]
extern long divscale20(long x, long y);
#pragma aux divscale20 = "mov edx,eax" "sar edx,31" "shld edx,eax,20" "shl eax,20" "idiv ebx" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]

/* The three traces and corner test follow the Build collision loop.
 * PowerSlave projects in Q20 and compares plain ceiling and floor heights.
 * Use unsigned arithmetic where the 386 retains only the low 32 bits. */
#define BOX_TRACES 3
#define CLIP_DELTA(a, b) ((unsigned long)(a) - (unsigned long)(b))

long clipmove(long *x, long *y, long *z, short *sectnum,
              long xvect, long yvect, long walldist, long ceildist,
              long flordist, unsigned char cliptype) {
    long i, j, projection, distance;
    long old_x, old_y, goalx, goaly, intx, inty, lx, ly, result;
    short hitwall, count;

    if ((xvect | yvect) == 0)
        return 0;
    result = 0;
    old_x = xvect;
    old_y = yvect;
    goalx = (unsigned long)*x + (xvect >> 14);
    goaly = (unsigned long)*y + (yvect >> 14);
    getcliplines(*x, *y, *z, goalx, goaly, *sectnum,
                 walldist, ceildist, flordist, cliptype);

    count = BOX_TRACES;
    do {
        intx = goalx;
        inty = goaly;
        hitwall = raytrace(*x, *y, &intx, &inty);
        if (hitwall >= 0) {
            lx = CLIP_DELTA(clipx2[hitwall], clipx1[hitwall]);
            ly = CLIP_DELTA(clipy2[hitwall], clipy1[hitwall]);
            distance = (unsigned long)lx * lx + (unsigned long)ly * ly;
            if (distance > 0) {
                projection = CLIP_DELTA(goalx, intx) * lx + CLIP_DELTA(goaly, inty) * ly;
                i = divscale20(projection, distance);
                goalx = mulscale20(lx, i) + (unsigned long)intx;
                goaly = mulscale20(ly, i) + (unsigned long)inty;
            }

            /* Opposing projections trap the point in a corner. */
            projection = (unsigned long)lx * (old_x >> 6) + (unsigned long)ly * (old_y >> 6);
            for (i = count + 1; i <= BOX_TRACES; ++i) {
                j = hitwalls[i];
                distance = CLIP_DELTA(clipx2[j], clipx1[j]) * (old_x >> 6);
                distance += CLIP_DELTA(clipy2[j], clipy1[j]) * (old_y >> 6);
                if ((projection ^ distance) < 0)
                    return result;
            }

            keepaway(&goalx, &goaly, hitwall);
            xvect = CLIP_DELTA(goalx, intx) << 14;
            yvect = CLIP_DELTA(goaly, inty) << 14;
            if ((long)count == BOX_TRACES)
                result = clipobjectval[hitwall];
            hitwalls[count] = hitwall;
        }
        --count;
        *x = intx;
        *y = inty;
    } while ((xvect | yvect) != 0 && hitwall >= 0 && count > 0);

    for (j = 0; j < clipsectnum; ++j) {
        if (inside(*x, *y, clipsectorlist[j]) == 1) {
            *sectnum = clipsectorlist[j];
            return result;
        }
    }

    /* Prefer a containing sector, then the smallest vertical gap. */
    *sectnum = -1;
    projection = 0x7fffffff;
    for (j = numsectors - 1; j >= 0; --j) {
        if (inside(*x, *y, j) == 1) {
            distance = CLIP_DELTA(sector[j].ceilingz, *z);
            if (distance > 0) {
                if (distance < projection) {
                    *sectnum = j;
                    projection = distance;
                }
            } else {
                distance = CLIP_DELTA(*z, sector[j].floorz);
                if (distance <= 0) {
                    *sectnum = j;
                    return result;
                }
                if (distance < projection) {
                    *sectnum = j;
                    projection = distance;
                }
            }
        }
    }
    return result;
}
#undef CLIP_DELTA
#undef BOX_TRACES

extern long dmulscale23(long, long, long, long);
#pragma aux dmulscale23 = \
    "imul ebx" \
    "xchg esi, eax" \
    "mov ebx, edx" \
    "imul edi" \
    "add eax, esi" \
    "adc edx, ebx" \
    "shrd eax, edx, 23" \
    parm nomemory [eax][ebx][esi][edi] \
    modify exact [eax ebx edx esi];

/* The slope numerator is a signed 16-bit height. Watcom extends it
 * in EAX after the word load, unlike the long projection above. */
extern long slope_div(short x, long y);
#pragma aux slope_div = "mov edx,eax" "sar edx,31" "shld edx,eax,20" "shl eax,20" "idiv ebx" \
    parm nomemory [eax] [ebx] value [eax] modify exact [eax edx]

/* Both height functions use the first directed wall as their baseline. */
long getceilzofslope(short sectnum, long x, long y) {
    long dx, dy, first, next, length, coefficient;

    if (!(long)(short)(sector[sectnum].ceilingstat & 2))
        return sector[sectnum].ceilingz;
    first = sector[sectnum].wallptr;
    next = wall[first].point2;
    dx = (unsigned long)wall[next].x - wall[first].x;
    dy = (unsigned long)wall[next].y - wall[first].y;
    length = ksqrtasm((unsigned long)dx * dx + (unsigned long)dy * dy);
    if (length == 0)
        return sector[sectnum].ceilingz;

    coefficient = slope_div(sector[sectnum].ceilingheinum, length);
    dx *= (unsigned long)coefficient;
    dy *= (unsigned long)coefficient;
    return (unsigned long)sector[sectnum].ceilingz +
        dmulscale23(dx, (unsigned long)y - wall[first].y,
                    0UL - dy, (unsigned long)x - wall[first].x);
}

long getflorzofslope(short sectnum, long x, long y) {
    long dx, dy, first, next, length, coefficient;

    if (!(long)(short)(sector[sectnum].floorstat & 2))
        return sector[sectnum].floorz;
    first = sector[sectnum].wallptr;
    next = wall[first].point2;
    dx = (unsigned long)wall[next].x - wall[first].x;
    dy = (unsigned long)wall[next].y - wall[first].y;
    length = ksqrtasm((unsigned long)dx * dx + (unsigned long)dy * dy);
    if (length == 0)
        return sector[sectnum].floorz;

    coefficient = slope_div(sector[sectnum].floorheinum, length);
    dx *= (unsigned long)coefficient;
    dy *= (unsigned long)coefficient;
    return (unsigned long)sector[sectnum].floorz +
        dmulscale23(dx, (unsigned long)y - wall[first].y,
                    0UL - dy, (unsigned long)x - wall[first].x);
}

/* The viewport save/restore pair follows Fate-RE src/engine
 * (0469d1ee) and Deer-RE src/build/engine.c (0d0c5f4). This version saves the VGA page layout too.
 * Its copy counts are bytes wordcopy though the column bounds are shorts. */
extern long setviewcnt, bakxsiz[16], bakysiz[16];
extern long bakwindowx1[16], bakwindowy1[16], bakwindowx2[16], bakwindowy2[16];
extern long bakvidoption[16], bakchainnumpages[16], bakframeplace[16];
extern short bakumost[], bakdmost[];
extern void setvlinebpl(long pitch);
extern void copybufbyte(const void *, void *, long);
#pragma aux copybufbyte = \
    "test cl,1" "jz wordcopy" "movsb" "wordcopy: shr ecx,2" "jnc dwordcopy" "movsw" \
    "dwordcopy: rep movsd" parm [esi][edi][ecx] modify exact [ecx esi edi]

void setviewtotile(short tile, long xsiz, long ysiz) {
    long i, j;

    tilesizx[tile] = xsiz;
    tilesizy[tile] = ysiz;
    bakxsiz[setviewcnt] = xsiz;
    bakysiz[setviewcnt] = ysiz;
    bakchainnumpages[setviewcnt] = chainnumpages;
    chainnumpages = 0;
    bakvidoption[setviewcnt] = vidoption;
    vidoption = 1;
    bakframeplace[setviewcnt] = frameplace;
    frameplace = waloff[tile];
    bakwindowx1[setviewcnt] = windowx1;
    bakwindowy1[setviewcnt] = windowy1;
    bakwindowx2[setviewcnt] = windowx2;
    bakwindowy2[setviewcnt] = windowy2;
    copybufbyte(&startumost[windowx1], &bakumost[windowx1], windowx2 - windowx1 + 1);
    copybufbyte(&startdmost[windowx1], &bakdmost[windowx1], windowx2 - windowx1 + 1);
    setview(0, 0, ysiz - 1, xsiz - 1);
    j = 0;
    for (i = 0; i <= xsiz; i++) {
        ylookup[i] = j;
        j += ysiz;
    }
    setvlinebpl(ylookup[1]);
    setviewcnt++;
}

void setviewback(void) {
    long i, j, rows, pitch;

    if (setviewcnt <= 0) return;
    setviewcnt--;
    setview(bakwindowx1[setviewcnt], bakwindowy1[setviewcnt],
            bakwindowx2[setviewcnt], bakwindowy2[setviewcnt]);
    copybufbyte(&bakumost[windowx1], &startumost[windowx1], windowx2 - windowx1 + 1);
    copybufbyte(&bakdmost[windowx1], &startdmost[windowx1], windowx2 - windowx1 + 1);
    chainnumpages = bakchainnumpages[setviewcnt];
    vidoption = bakvidoption[setviewcnt];
    frameplace = bakframeplace[setviewcnt];
    j = 0;
    if (setviewcnt == 0) {
        rows = bakxsiz[0];
        pitch = chainnumpages >= 2 ? xdim >> 2 : xdim;
    } else {
        rows = bakxsiz[setviewcnt - 1] > bakxsiz[setviewcnt]
             ? bakxsiz[setviewcnt - 1] : bakxsiz[setviewcnt];
        pitch = bakysiz[setviewcnt - 1];
    }
    for (i = 0; i <= rows; i++) {
        ylookup[i] = j;
        j += pitch;
    }
    setvlinebpl(pitch);
}

/* Adapted from the Build tile loader in Deer-RE src/build/engine.c.
 * Locking here selects one of two shared flags for the cache allocator. */
extern long artfil, artfilnum, artfilplc, tilefileoffs[];
extern char artfilename[];
extern unsigned char tilefilenum[], loadtilelockmode, zerochar, onechar;

void loadtile(short tile) {
    long file, size;

    if (tile < 0 || (long)tile >= 4096) return;
    size = tilesizx[tile] * tilesizy[tile];
    if (size <= 0) return;
    file = tilefilenum[tile];
    if (file != artfilnum) {
        if (artfil != -1) kclose(artfil);
        artfilnum = file;
        artfilplc = 0;
        artfilename[7] = file % 10 + '0';
        artfilename[6] = file / 10 % 10 + '0';
        artfilename[5] = file / 100 % 10 + '0';
        artfil = kopen4load(artfilename, 0);
        faketimerhandler();
    }
    if (waloff[tile] == 0) {
        if (!loadtilelockmode) allocache(&waloff[tile], size, &zerochar);
        else allocache(&waloff[tile], size, &onechar);
    }
    if (artfilplc != tilefileoffs[tile]) {
        klseek(artfil, tilefileoffs[tile] - artfilplc, 1);
        faketimerhandler();
    }
    kread(artfil, (void *)waloff[tile], size);
    faketimerhandler();
    artfilplc = tilefileoffs[tile] + size;
}

/* Adapted from Deer-RE src/build/engine.c. Version 6 writes 37-byte
 * sectors, 32-byte walls and 43-byte sprites in status-list order.
 * Like the DOS engine, loadboard expects a trusted, well-formed map. */
extern long mapversion;
extern unsigned char show2dsector[], show2dsprite[], show2dwall[];
extern int open(const char *, int, ...);
extern int write(int, const void *, unsigned);
extern int close(int);

int loadboard(const char *filename, long *x, long *y, long *z,
              short *angle, short *sectnum) {
    short file, i, count;

    if ((file = kopen4load(filename, 0)) == -1) {
        mapversion = 6;
        return -1;
    }
    kread(file, &mapversion, 4);
    if (mapversion != 6) return -1;
    initspritelists();
    clearbuf((long)show2dsector, MAXSECTORS >> 5, 0);
    clearbuf((long)show2dsprite, MAXSPRITES >> 5, 0);
    clearbuf((long)show2dwall, MAXWALLS >> 5, 0);

    kread(file, x, 4);
    kread(file, y, 4);
    kread(file, z, 4);
    kread(file, angle, 2);
    kread(file, sectnum, 2);
    kread(file, &numsectors, 2);
    kread(file, sector, sizeof(sectortype) * numsectors);
    kread(file, &numwalls, 2);
    kread(file, wall, sizeof(walltype) * numwalls);
    kread(file, &count, 2);
    kread(file, sprite, sizeof(spritetype) * count);
    for (i = 0; i < count; i++)
        insertsprite(sprite[i].sectnum, sprite[i].statnum);
    updatesector(*x, *y, sectnum);
    kclose(file);
    return 0;
}

int saveboard(const char *filename, long *x, long *y, long *z,
              short *angle, short *sectnum) {
    short file, i, status, count;

    /* O_BINARY | O_TRUNC | O_CREAT | O_WRONLY, S_IWRITE */
    if ((file = open(filename, 0x261, 0x80)) == -1) return -1;
    write(file, &mapversion, 4);
    write(file, x, 4);
    write(file, y, 4);
    write(file, z, 4);
    write(file, angle, 2);
    write(file, sectnum, 2);
    write(file, &numsectors, 2);
    write(file, sector, sizeof(sectortype) * numsectors);
    write(file, &numwalls, 2);
    write(file, wall, sizeof(walltype) * numwalls);
    count = 0;
    for (status = 0; (long)status < MAXSTATUS; status++) {
        i = headspritestat[status];
        while (i != -1) {
            count++;
            i = nextspritestat[i];
        }
    }
    write(file, &count, 2);
    for (status = 0; (long)status < MAXSTATUS; status++) {
        i = headspritestat[status];
        while (i != -1) {
            write(file, &sprite[i], sizeof(spritetype));
            i = nextspritestat[i];
        }
    }
    close(file);
    return 0;
}

extern long lintersect(long, long, long, long, long, long, long, long, long, long,
                       long *, long *, long *);

/* Earlier Build tests the finite segment against each wall. A hit must
 * lie strictly inside both sectors, using their flat height fields. */
long cansee(long x1, long y1, long z1, short sect1,
            long x2, long y2, long z2, short sect2) {
    sectortype *sec, *other;
    walltype *wal, *end;
    long i, count, next, x, y, z, current, total;

    if (x1 == x2 && y1 == y2 && sect1 == sect2) return 1;
    clipsectorlist[0] = sect1;
    total = 1;
    for (current = 0; current < total; current++) {
        sec = &sector[clipsectorlist[current]];
        for (count = sec->wallnum, wal = &wall[sec->wallptr]; count > 0; count--, wal++) {
            end = &wall[wal->point2];
            if (lintersect(x1, y1, z1, x2, y2, z2, wal->x, wal->y, end->x, end->y,
                           &x, &y, &z)) {
                next = wal->nextsector;
                if (next < 0) return 0;
                if (z <= sec->ceilingz || z >= sec->floorz) return 0;
                other = &sector[next];
                if (z <= other->ceilingz || z >= other->floorz) return 0;
                for (i = total - 1; i >= 0; i--) {
                    if (clipsectorlist[i] == next) break;
                }
                if (i < 0) clipsectorlist[total++] = next;
            }
        }
        if (clipsectorlist[current] == sect2) return 1;
    }
    return 0;
}

/* Compare Lot7P-RE src/c/load_palette.c (6e4d469). An odd number of
 * 128-byte blocks includes 255 blocks for the upper triangle without
 * its diagonal. A failed open still sets the loaded flag. */
extern unsigned char paletteloaded, *transluc, *globalpalwritten;
extern void *_nmalloc(unsigned);
extern void fixtransluscence(long);
extern void setpalookupaddress(unsigned char *);

void loadpalette(void) {
    long i, j, file;

    if (paletteloaded) return;
    file = kopen4load("palette.dat", 0);
    if (file != -1) {
        numpalookups = (long)((unsigned long)kfilelength(file) - 768) >> 7;
        if ((long)(numpalookups & 1) > 0) {
            numpalookups = (numpalookups - 255) >> 1;
            if (!translucloaded) {
                transluc = _nmalloc(65536);
                if (transluc) {
                    fixtransluscence((long)transluc);
                    translucloaded = 1;
                } else if (cachesize >= 0x40000) {
                    cachesize -= 65536;
                    initcache(pic, cachesize);
                    transluc = (unsigned char *)(pic + (unsigned long)cachesize);
                    fixtransluscence((long)transluc);
                    translucloaded = 1;
                }
            }
        } else {
            numpalookups >>= 1;
        }

        kread(file, palette, 768);
        palookup[0] = _nmalloc((unsigned)numpalookups << 8);
        if (!palookup[0]) {
            cachesize -= (unsigned)numpalookups << 8;
            initcache(pic, cachesize);
            palookup[0] = (unsigned char *)(pic + (unsigned long)cachesize);
        }
        globalpal = 0;
        globalpalwritten = palookup[0];
        setpalookupaddress(globalpalwritten);
        kread(file, palookup[globalpal], (unsigned)numpalookups << 8);
        if ((long)translucloaded == 1) {
            for (i = 0; i < 255; i++) {
                kread(file, &transluc[(i << 8) + i + 1], 255 - i);
                for (j = i + 1; j < 256; j++)
                    transluc[(j << 8) + i] = transluc[(i << 8) + j];
            }
            for (i = 0; i < 256; i++)
                transluc[(i << 8) + i] = i;
        }
        kclose(file);
    }
    paletteloaded = 1;
}

/* VGA vertical timings. Keep port reads separate and preserve bit four
 * of the overflow register. See the LameDuke setverts sequence. */
void setverts(int total, int blank_start, int blank_end,
              int retrace_start, int retrace_end, int display_end) {
    unsigned char overflow;

    outp(0x3d4, 0x11);
    outp(0x3d5, inp(0x3d5) & 0x7f);
    outp(0x3d4, 6);
    outp(0x3d5, total & 255);

    overflow = 0;
    overflow += (total & 256) >> 8;
    overflow += (display_end & 256) >> 7;
    overflow += (retrace_start & 256) >> 6;
    overflow += (blank_start & 256) >> 5;
    overflow += (total & 512) >> 4;
    overflow += (display_end & 512) >> 3;
    overflow += (retrace_start & 512) >> 2;
    outp(0x3d4, 7);
    outp(0x3d5, (inp(0x3d5) & 0x10) | overflow);
    outp(0x3d4, 9);
    outp(0x3d5, (inp(0x3d5) & 0xdf) | ((blank_start & 512) >> 4));
    outp(0x3d4, 0x10);
    outp(0x3d5, retrace_start & 255);
    outp(0x3d4, 0x11);
    outp(0x3d5, (inp(0x3d5) & 0xf0) + (retrace_end & 15));
    outp(0x3d4, 0x12);
    outp(0x3d5, display_end & 255);
    outp(0x3d4, 0x15);
    outp(0x3d5, blank_start & 255);
    outp(0x3d4, 0x16);
    outp(0x3d5, blank_end & 255);
    outp(0x3d4, 9);
    outp(0x3d5, inp(0x3d5) & 0xfe);
}

/* Compare LameDuke and Deer-RE loadpics. The table stores exact byte
 * counts here. The engine expects trusted version-one files, a valid
 * tile range and a writable three-digit field in the filename copy. */
extern char *strcpy(char *, const char *);
extern long artversion, numtiles, artsize, numtilefiles;

int loadpics(const char *filename) {
    long offset, first, last, size;
    short file, i, j, index;

    strcpy(artfilename, filename);
    for (i = 0; (long)i < 4096; i++) {
        tilesizx[i] = 0;
        tilesizy[i] = 0;
        picanm[i] = 0;
    }
    artsize = 0;
    numtilefiles = 0;
    do {
        index = numtilefiles;
        artfilename[7] = index % 10 + '0';
        artfilename[6] = index / 10 % 10 + '0';
        artfilename[5] = index / 100 % 10 + '0';
        if ((file = kopen4load(artfilename, 0)) != -1) {
            kread(file, &artversion, 4);
            if (artversion != 1) return -1;
            kread(file, &numtiles, 4);
            kread(file, &first, 4);
            kread(file, &last, 4);
            kread(file, &tilesizx[first], (last - first + 1) << 1);
            kread(file, &tilesizy[first], (last - first + 1) << 1);
            kread(file, &picanm[first], (last - first + 1) << 2);
            offset = 16 + ((last - first + 1) << 3);
            for (i = first; i <= last; i++) {
                tilefilenum[i] = index;
                tilefileoffs[i] = offset;
                size = tilesizx[i] * tilesizy[i];
                offset += size;
                artsize += size;
            }
            kclose(file);
            numtilefiles++;
        }
    } while (index != numtilefiles);
    clearbuf((long)gotpic, 4096 >> 5, 0);

    cachesize = artsize > 1048576 ? artsize : 1048576;
    while ((pic = (long)_nmalloc(cachesize)) == 0) {
        cachesize -= 65536;
        if (cachesize < 65536) return -1;
    }
    initcache(pic, cachesize);
    for (i = 0; (long)i < 4096; i++) {
        j = 15;
        while (j > 0 && (1 << j) > tilesizx[i]) j--;
        picsiz[i] = j;
        j = 15;
        while (j > 0 && (1 << j) > tilesizy[i]) j--;
        picsiz[i] += (unsigned char)(j << 4);
    }
    artfil = -1;
    artfilnum = -1;
    artfilplc = 0;
    return 0;
}

/* VBE mode information and bank granularity. Compare LameDuke setvesamode
 * and Lot7P-RE set_vesa_mode.c. The DOS memory block receives the mode
 * information, while the packed real-mode call frame stays in our BSS. */
extern void *memset(void *, int, unsigned);
extern unsigned char vesapageshift;

#define RMI showinvisibility.frame

extern unsigned short vesasetmode(int mode);
#pragma aux vesasetmode = "mov ax,4f02h" "int 10h" \
    parm [ebx] value [ax] modify exact [eax ebx ecx edx]

int setvesamode(short mode) {
    union REGS regs;
    struct SREGS sregs;
    short segment, banks;
    short *info;

    memset(&sregs, 0, sizeof(sregs));
    regs.w.ax = 0x100;
    regs.w.bx = 16;
    int386x(0x31, &regs, &regs, &sregs);
    segment = regs.w.ax;

    memset(&RMI, 0, sizeof(RMI));
    RMI.eax = 0x4f01;
    RMI.ecx = mode;
    RMI.es = segment;
    RMI.edi = 0;
    regs.w.ax = 0x300;
    regs.h.bl = 0x10;
    regs.h.bh = 0;
    regs.w.cx = 0;
    sregs.es = FP_SEG(&RMI);
    regs.x.edi = FP_OFF(&RMI);
    int386x(0x31, &regs, &regs, &sregs);
    if ((RMI.eax & 0xffff) != 0x4f) return -1;

    /* Word at byte four is the window granularity in KiB. */
    info = (short *)(((unsigned long)segment << 4) + 4);
    banks = 64 / *info;
    vesapageshift = 0;
    while ((long)banks > 1) {
        vesapageshift++;
        banks >>= 1;
    }
    if ((long)vesasetmode(mode) != 0x4f) return -1;
    return 0;
}

#undef RMI

/* PowerSlave selects the VESA mode by both dimensions and leaves the
 * board-specific register writes to the two banked VGA paths. */
extern long stereopage;
extern void exit(int);

void setgamemode(void) {
    int status;

    if (qsetmode == 200) return;
    if (ooption0 == 5 || ooption0 == 6) {
        setvmode(0x13);
        if (ooption0 == 5) stereoinit();
        stereopage = 0;
    } else {
        if (vidoption == 0) {
            setvmode(0x13);
            if (setxmode(xdim, ydim) < 0) {
                setvmode(3);
                printf("%ld * %ld chained mode not supported\n", xdim, ydim);
                exit(0);
            }
            chainplace = 0xa0000;
            koutp(0x3c4, 2);
        }
        if ((int)vidoption == 1) {
            if (xdim == 320 && ydim == 200) setvmode(0x13);
            status = 1;
            if (xdim == 640 && ydim == 400) status = setvesamode(0x100);
            if (xdim == 640 && ydim == 480) status = setvesamode(0x101);
            if (xdim == 800 && ydim == 600) status = setvesamode(0x103);
            if (xdim == 1024 && ydim == 768) status = setvesamode(0x105);
            if (xdim == 1280 && ydim == 1024) status = setvesamode(0x107);
            if (xdim == 1600 && ydim == 1200) status = setvesamode(0x120);
            if (status < 0) {
                setvmode(3);
                printf("%ld * %ld Vesa mode not supported\n", xdim, ydim);
                exit(0);
            }
        }
        if ((int)vidoption == 2) setvmode(0x13);
        if ((int)vidoption == 3) {
            setvmode(0x13);
            outpw(0x3ce, 0x050f);
            outpw(0x3d4, 0x8529);
            outpw(0x3c4, 0x4806);
            outpw(0x3d4, 0x002f);
        }
        if ((int)vidoption == 4) {
            setvmode(0x13);
            outpw(0x3d4, 0x4838);
            outpw(0x3d4, 0xa539);
            koutp(0x3d4, 0x31);
            koutp(0x3d5, kinp(0x3d5) | 9);
        }
    }
    clearallviews(0);
    setbrightness((unsigned char)curbrightness);
    qsetmode = 200;
}
