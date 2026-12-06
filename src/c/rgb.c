#include <conio.h>
#pragma intrinsic(inp, outp)

extern unsigned char egargb[];
extern unsigned char RGB_Lookup[];
extern unsigned char RGB_EGATable[];
extern int WeightTable;
extern int WeightRed[];
extern int WeightGreen[];
extern int WeightBlue[];

void RGB_FindEGAColors(void) {
    int i;
    for (i = 0; i < 16; i++) {
        RGB_Lookup[262144 + i] = RGB_Lookup[((egargb[i * 3 + 1] >> 2) << 6) + ((egargb[i * 3] >> 2) << 12) + (egargb[i * 3 + 2] >> 2)];
    }
}

void RGB_MakeWeightTable(void) {
    int i;
    for (i = 0; i < 256; i++) {
        int sq = i * i;
        WeightGreen[256 + i] = sq * 3;
        WeightBlue[256 + i] = sq * 5;
        ((int *)(RGB_EGATable + 16))[i] = sq * 2;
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

    bestdist = WeightGreen[g] + WeightRed[r] + WeightBlue[b];
    best = 0;
    p = palette;
    for (i = 0; i <= 255; i++, p += 3) {
        int dist = WeightRed[r - p[0]] + WeightGreen[g - p[1]] + WeightBlue[b - p[2]];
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
    int r, g, b;
    RGB_GetPalette(pal);
    for (r = 0; r < 64; r++) {
        for (g = 0; g < 64; g++) {
            for (b = 0; b < 64; b++) {
                RGB_Lookup[(r << 12) + (g << 6) + b] = RGB_FindBestColor((short)(r << 2), (short)(g << 2), (short)(b << 2), pal);
            }
        }
    }
    RGB_FindEGAColors();
}
