#ifndef MACT_RGB_H
#define MACT_RGB_H

/* The color cube and EGA indices precede the weights. A negative
 * component difference can reach a word in the previous table. */
typedef union {
    unsigned char colors[64][64][64];
    unsigned words[64 * 64 * 64 / sizeof(unsigned)];
} RGBColorCube;

typedef union {
    unsigned char colors[16];
    unsigned words[16 / sizeof(unsigned)];
} RGBEGA;

extern RGBColorCube RGB_Lookup;
extern RGBEGA RGB_EGATable;
void RGB_FindEGAColors(void);
unsigned char RGB_FindBestColor(short r, short g, short b, unsigned char *palette);
unsigned char RGB_GetBestColor(short r, short g, short b);
void RGB_MakeColorTable(void);

#endif
