#include <conio.h>
#pragma intrinsic(inp, outp)

#include "rgb.h"

/* RGBI triples derived from Apogee's Rise of the Triad rt_util.c.
 * Copyright (C) 1994-1995 Apogee Software, Ltd. GPL-2.0-or-later.
 * See docs/EGA-PALETTE-NOTICE.txt and licenses/GPL-2.0.txt. */
int WeightTable = 0;
unsigned char egargb[16 * 3] = {
      0,   0,   0,    0,   0, 171,    0, 171,   0,    0, 171, 171,
    171,   0,   0,  171,   0, 171,  171,  87,   0,  171, 171, 171,
     87,  87,  87,   87,  87, 255,   87, 255,  87,   87, 255, 255,
    255,  87,  87,  255,  87, 255,  255, 255,  87,  255, 255, 255,
};

/* Ordinary tentative definitions preserve the five _BSS offsets with
 * rgb.h, including the four above 64 KiB. Compare EPB-RE a82f9e16. */
RGBColorCube RGB_Lookup;
RGBEGA RGB_EGATable;
int WeightBlue[256];
int WeightGreen[256];
int WeightRed[256];

/* A signed difference can select a word in the preceding table.
 * In flat DOS memory, calculate its byte address with unsigned arithmetic
 * before the word load. The native link checks the complete layout. */
#define ReadWeight(table, delta) \
    (*(const unsigned *)((unsigned long)(table) + (unsigned long)(delta) * sizeof(unsigned)))

void RGB_FindEGAColors(void) {
    int i;
    for (i = 0; i < 16; i++) {
        RGB_EGATable.colors[i] = RGB_Lookup.colors
            [egargb[i * 3] >> 2][egargb[i * 3 + 1] >> 2][egargb[i * 3 + 2] >> 2];
    }
}

void RGB_MakeWeightTable(void) {
    int i;
    for (i = 0; i < 256; i++) {
        int sq = i * i;
        WeightRed[i] = sq * 3;
        WeightGreen[i] = sq * 5;
        WeightBlue[i] = sq * 2;
    }
    WeightTable = 1;
}

unsigned char RGB_FindBestColor(short r, short g, short b, unsigned char *palette) {
    int i;
    int best;
    int bestdist;
    unsigned char *p;

    if (!WeightTable) {
        RGB_MakeWeightTable();
    }

    bestdist = (int)(ReadWeight(WeightRed, r) + ReadWeight(WeightGreen, g) +
                     ReadWeight(WeightBlue, b));
    best = 0;
    p = palette;
    for (i = 0; i <= 255; i++, p += 3) {
        int dr = r - p[0];
        int dg = g - p[1];
        int db = b - p[2];
        int dist = (int)(ReadWeight(WeightRed, dr) + ReadWeight(WeightGreen, dg) +
                         ReadWeight(WeightBlue, db));
        if (dist < bestdist) {
            if (dist == 0) {
                return (unsigned char)i;
            }
            bestdist = dist;
            best = i;
        }
    }
    return (unsigned char)best;
}

void RGB_GetPalette(unsigned char *pal) {
    int i;
    outp(0x3c7, 0);
    for (i = 0; i < 768; i++) {
        pal[i] = (unsigned char)(inp(0x3c9) << 2);
    }
}

unsigned char RGB_GetBestColor(short r, short g, short b) {
    unsigned char pal[768];
    RGB_GetPalette(pal);
    return RGB_FindBestColor(r, g, b, pal);
}

void RGB_MakeColorTable(void) {
    unsigned char pal[768];
    long r, g, b;
    RGB_GetPalette(pal);
    for (r = 0; r < 64; r++) {
        for (g = 0; g < 64; g++) {
            for (b = 0; b < 64; b++) {
                RGB_Lookup.colors[r][g][b] = RGB_FindBestColor(
                    (short)(r << 2), (short)(g << 2), (short)(b << 2), pal);
            }
        }
    }
    RGB_FindEGAColors();
}
