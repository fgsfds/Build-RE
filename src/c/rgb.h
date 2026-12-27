#ifndef PS_RGB_H
#define PS_RGB_H

extern unsigned char egargb[16 * 3];
extern int WeightTable;
extern int WeightBlue[256];
extern int WeightGreen[256];
extern int WeightRed[256];

/* One BSS allocation has public labels for the cube, EGA indices and
 * each weight array. The DOS search uses signed differences, so a lookup
 * can read the preceding table. Keep those accesses inside one word view. */
typedef struct {
    unsigned char colors[64][64][64];
    unsigned char ega[16];
    int blue[256], green[256], red[256];
} RGBTables;

typedef union {
    RGBTables tables;
    unsigned words[sizeof(RGBTables) / sizeof(int)];
} RGBStorage;

extern RGBStorage RGB_Lookup;
void RGB_FindEGAColors(void);
void RGB_MakeWeightTable(void);
unsigned char RGB_FindBestColor(short r, short g, short b, unsigned char *palette);
void RGB_GetPalette(unsigned char *pal);
unsigned char RGB_GetBestColor(short r, short g, short b);
void RGB_MakeColorTable(void);

#endif
