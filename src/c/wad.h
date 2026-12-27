/* MACT DOS archive routines. See wad.c for format and cache assumptions. */
#ifndef MACT_WAD_H
#define MACT_WAD_H

void WAD_InitMultipleFiles(const char **filenames);
void WAD_InitFile(const char *filename);
unsigned short WAD_GetWADCRC(void);
long WAD_NumLumps(void);
int WAD_CheckNumForName(const char *name);
int WAD_GetNumForName(const char *name);
int WAD_LumpLength(int lump);
char *WAD_GetNameForNum(int lump);
void WAD_ReadLump(int lump, void *dest);
void WAD_WriteLump(int lump, void *src);
void *WAD_CacheLumpNum(int lump, int zone, int tag);
void *WAD_CacheLumpName(const char *name, int zone, int tag);
void *WAD_CacheLumpDec(const char *startname, int num, int zone, int tag);
void *WAD_CacheLumpHex(const char *startname, int num, int zone, int tag);

#endif
