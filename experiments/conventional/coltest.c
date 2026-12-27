/* Synthetic palettes only. No access to VGA ports. */
#include <stdio.h>
#include "rgb.h"

static unsigned char palette[256 * 3];

int main(void) {
    int i;

    if (WeightTable) return 1;
    palette[21] = 12;
    palette[22] = 56;
    palette[23] = 20;
    if (RGB_FindBestColor(12, 56, 20, palette) != 7 || !WeightTable) return 2;
    for (i = 0; i < 256; i++) {
        int sq = i * i;
        if (WeightRed[i] != 3 * sq || WeightGreen[i] != 5 * sq ||
            WeightBlue[i] != 2 * sq) return 3;
    }
    /* A red difference of -1 indexes the final green weight. */
    palette[21] = 13;
    palette[24] = 10;
    palette[25] = 56;
    palette[26] = 20;
    if (RGB_FindBestColor(12, 56, 20, palette) != 8) return 4;
    /* With the cube still clear the word before blue is zero. */
    palette[21] = 12;
    palette[23] = 21;
    if (RGB_FindBestColor(12, 56, 20, palette) != 7) return 5;
    for (i = 0; i < 16; i++) {
        RGB_Lookup.tables.colors[egargb[3 * i] >> 2]
            [egargb[3 * i + 1] >> 2][egargb[3 * i + 2] >> 2] = (unsigned char)(32 + i);
    }
    RGB_FindEGAColors();
    for (i = 0; i < 16; i++) {
        if (RGB_Lookup.tables.ega[i] != 32 + i) return 6;
    }
    if (RGB_FindBestColor(12, 56, 20, palette) != 8) return 7;
    puts("RGB lookup and weights passed");
    return 0;
}
