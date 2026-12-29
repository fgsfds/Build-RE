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

extern int insertspritesect(int sectnum);
extern int insertspritestat(int statnum);
extern int deletespritesect(int spritenum);
extern int deletespritestat(int spritenum);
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
 * Plotting calls the library outpw. Reading uses Build's inline koutpw. */
extern long ylookup[], chainplace, frameplace, chainnumpages;
extern int outpw(unsigned int port, int value);
extern void drawpixel(long where, long color);
extern unsigned char readpixel(long where);
extern void koutpw(int port, int value);
#pragma aux drawpixel = "mov byte ptr [edi], al" parm [edi][eax] modify exact
#pragma aux readpixel = "mov al, byte ptr [edi]" parm nomemory [edi] modify exact [eax]
#pragma aux koutpw = "out dx,ax" parm [edx][eax] modify exact

void plotpixel(long x, long y, unsigned char color) {
    if (chainnumpages >= 2) {
        outpw(0x3c4, 2 + (256 << (x & 3)));
        drawpixel(ylookup[y] + (x >> 2) + chainplace, (long)color);
    } else {
        drawpixel(ylookup[y] + x + frameplace, (long)color);
    }
}

unsigned char getpixel(long x, long y) {
    if (chainnumpages >= 2) {
        koutpw(0x3ce, 4 + ((x & 3) << 8));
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
                        koutpw(0x3c4, 2 + (256 << (x & 3)));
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
        koutpw(0x3c4, 0xf02);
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
        koutpw(0x3d4, 12 + ((pageoffset >> 11) << 8));
        koutpw(0x3ce, 0x0f00);
        koutpw(0x3ce, 0x0f01);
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
        koutpw(0x3d4, 24 + (79 << 8));
        koutp(0x3d4, 7);
        koutp(0x3d5, (kinp(0x3d5) & 0xef) | 0x10);
        koutp(0x3d4, 9);
        koutp(0x3d5, kinp(0x3d5) & 0xbf);
        pageoffset = 640 * 144;
        koutpw(0x3d4, 12 + ((pageoffset >> 11) << 8));
        koutpw(0x3ce, 0x0f00);
        koutpw(0x3ce, 0x0f01);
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
    koutpw(0x03d4, 0x0014);
    koutpw(0x03d4, 0xe317);
    koutpw(0x03c4, 0x0604);

    switch (xdim) {
        case 256:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, kinp(0x03cc) & 0xf3);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x5f00);
            koutpw(0x03d4, 0x8203);
            koutpw(0x03d4, 0x4e04);
            koutpw(0x03d4, 0x9605);
            break;
        case 320:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, kinp(0x03cc) & 0xf3);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x5f00);
            koutpw(0x03d4, 0x8203);
            koutpw(0x03d4, 0x5404);
            koutpw(0x03d4, 0x8005);
            break;
        case 360:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0xf3) | 0x04);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x6b00);
            koutpw(0x03d4, 0x8e03);
            koutpw(0x03d4, 0x5e04);
            koutpw(0x03d4, 0x8a05);
            break;
        case 400:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0xf3) | 0x04);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x7400);
            koutpw(0x03d4, 0x9203);
            koutpw(0x03d4, 0x6504);
            koutpw(0x03d4, 0x6c04);
            koutpw(0x03d4, 0x8105);
            break;
        default:
            return -1;
    }
    koutpw(0x03d4, (((xdim >> 2) - 1) << 8) + 0x01);
    koutpw(0x03d4, ((xdim >> 2) << 8) + 0x02);
    koutpw(0x03d4, ((xdim >> 3) << 8) + 0x13);

    switch (ydim) {
        case 300:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x80);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x4606);
            koutpw(0x03d4, 0x1f07);
            koutpw(0x03d4, 0x4009);
            koutpw(0x03d4, 0x3110);
            koutpw(0x03d4, 0x8011);
            koutpw(0x03d4, 0x2b12);
            koutpw(0x03d4, 0x2f15);
            koutpw(0x03d4, 0x4416);
            break;
        case 350:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x80);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x7c06);
            koutpw(0x03d4, 0x1f07);
            koutpw(0x03d4, 0x4009);
            koutpw(0x03d4, 0x6210);
            koutpw(0x03d4, 0x8011);
            koutpw(0x03d4, 0x5d12);
            koutpw(0x03d4, 0x5d15);
            koutpw(0x03d4, 0x7a16);
            break;
        case 360:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x40);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0xbf06);
            koutpw(0x03d4, 0x1f07);
            koutpw(0x03d4, 0x4009);
            koutpw(0x03d4, 0x8810);
            koutpw(0x03d4, 0x8511);
            koutpw(0x03d4, 0x6712);
            koutpw(0x03d4, 0x6d15);
            koutpw(0x03d4, 0xba16);
            break;
        case 400: case 200:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0x40);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0xbf06);
            koutpw(0x03d4, 0x1f07);
            koutpw(0x03d4, 0x4009);
            koutpw(0x03d4, 0x9c10);
            koutpw(0x03d4, 0x8e11);
            koutpw(0x03d4, 0x8f12);
            koutpw(0x03d4, 0x9615);
            koutpw(0x03d4, 0xb916);
            break;
        case 480: case 240:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x0d06);
            koutpw(0x03d4, 0x3e07);
            koutpw(0x03d4, 0x4009);
            koutpw(0x03d4, 0xea10);
            koutpw(0x03d4, 0xac11);
            koutpw(0x03d4, 0xdf12);
            koutpw(0x03d4, 0xe715);
            koutpw(0x03d4, 0x0616);
            break;
        case 512: case 256:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x2306);
            koutpw(0x03d4, 0xb207);
            koutpw(0x03d4, 0x6009);
            koutpw(0x03d4, 0x0a10);
            koutpw(0x03d4, 0xac11);
            koutpw(0x03d4, 0xff12);
            koutpw(0x03d4, 0x0715);
            koutpw(0x03d4, 0x1a16);
            break;
        case 540: case 270:
            koutpw(0x03c4, 0x0100);
            koutp(0x03c2, (kinp(0x03cc) & 0x3f) | 0xc0);
            koutpw(0x03c4, 0x0300);
            koutpw(0x03d4, 0x3006);
            koutpw(0x03d4, 0xf007);
            koutpw(0x03d4, 0x6009);
            koutpw(0x03d4, 0x2010);
            koutpw(0x03d4, 0xa911);
            koutpw(0x03d4, 0x1b12);
            koutpw(0x03d4, 0x1f15);
            koutpw(0x03d4, 0x2f16);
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
    parm [eax] modify exact [eax ecx edx]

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
            koutpw(0x3ce, 4 + (((short)plane & 3) << 8));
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
            if ((int)vidoption == 3) koutpw(0x3ce, 9 + (dapage << 12));
            if ((int)vidoption == 4) koutpw(0x3d4, 0x35 + (dapage << 8));
        }

        i = 0;
        while (buffer[i] != 0) {
            glyph = buffer[i];
            ptr = (const unsigned char *)(bufplc + ((glyph & 15) << 9));
            ptr += (glyph >> 4) << 3;
            for (col = 0; (int)col < 8; col++) {
                p = startp;
                if (chainnumpages >= 2) koutpw(0x3c4, 2 + (256 << (plane & 3)));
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
    if ((int)vidoption == 3) koutpw(0x3ce, 9 + (page << 12));
    if ((int)vidoption == 4) koutpw(0x3d4, 0x35 + (page << 8));
}
