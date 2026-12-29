/* Adapted from PowerSlave-RE src/c/rgb.c for the EPB MACT module.
 * Declare the private weights before the public interface. Watcom then
 * lays out the cube, EGA indices, blue, green and red tables in that order. */
static int WeightBlue[256];
static int WeightGreen[256];
static int WeightRed[256];

#include "rgb.h"

extern void VID_GetPalette(unsigned char *);

static int WeightTable = 0;

/* RGBI triples derived from Apogee's Rise of the Triad rt_util.c.
 * Copyright (C) 1994-1995 Apogee Software, Ltd. GPL-2.0-or-later.
 * See SOURCE.md for provenance and ../audio/COPYING for the license. */
static unsigned char egargb[16 * 3] = {
      0,   0,   0,    0,   0, 171,    0, 171,   0,    0, 171, 171,
    171,   0,   0,  171,   0, 171,  171,  87,   0,  171, 171, 171,
     87,  87,  87,   87,  87, 255,   87, 255,  87,   87, 255, 255,
    255,  87,  87,  255,  87, 255,  255, 255,  87,  255, 255, 255,
};

RGBColorCube RGB_Lookup;
RGBEGA RGB_EGATable;

/* A signed difference can select a word in the preceding table.
 * In flat DOS memory, calculate its byte address with unsigned arithmetic
 * before the word load. The OMF checks cover all five offsets. */
#define ReadWeight(table, delta) \
    (*(const unsigned *)((unsigned long)(table) + (unsigned long)(delta) * sizeof(unsigned)))

void RGB_FindEGAColors(void)
{
    int i;
    for (i = 0; i < 16; i++) {
        RGB_EGATable.colors[i] = RGB_Lookup.colors
            [egargb[i * 3] >> 2][egargb[i * 3 + 1] >> 2][egargb[i * 3 + 2] >> 2];
    }
}

/* EPB uses integer channel weights, truncating each term separately. */
static void RGB_MakeWeightTable(void)
{
    int i, sq;
    for (i = 0; i < 256; i++) {
        sq = i * i;
        WeightRed[i] = sq * 213 / 1000;
        WeightGreen[i] = sq * 715 / 1000;
        WeightBlue[i] = sq * 72 / 1000;
    }
    WeightTable = 1;
}

/* Inputs are 0..255, with 256 RGB triples in palette. */
unsigned char RGB_FindBestColor(short r, short g, short b, unsigned char *palette)
{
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

unsigned char RGB_GetBestColor(short r, short g, short b)
{
    unsigned char pal[768];
    VID_GetPalette(pal);
    return RGB_FindBestColor(r, g, b, pal);
}

void RGB_MakeColorTable(void)
{
    unsigned char pal[768];
    long r, g, b;
    VID_GetPalette(pal);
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
