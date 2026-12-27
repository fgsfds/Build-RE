#include <string.h>
#pragma intrinsic(strlen, strcpy, strcat)

typedef struct {
    char name[8];
    int handle;
    int position;
    int size;
} lumpinfo_t;

extern void WAD_InitMultipleFiles(const char **filenames);
extern unsigned short CalculateCRC(unsigned char *buf, int size);
extern int WAD_CheckNumForName(const char *name);
extern void Error(const char *fmt, ...);
extern long _lseek(int handle, long offset, int origin);
extern void SafeRead(int handle, void *buffer, long count);
extern void SafeWrite(int handle, void *buffer, long count);

extern long numlumps;
extern lumpinfo_t *lumpinfo;
extern char *ultoa(unsigned long value, char *buf, int radix);
extern void *WAD_CacheLumpNum(int lump, int zone, int tag);

void WAD_InitFile(const char *filename) {
    const char *names[2];
    names[0] = filename;
    names[1] = 0;
    WAD_InitMultipleFiles(names);
}

long WAD_NumLumps(void) {
    return numlumps;
}

unsigned short WAD_GetWADCRC(void) {
    return CalculateCRC((unsigned char *)lumpinfo, numlumps * sizeof(lumpinfo_t));
}

int WAD_GetNumForName(const char *name) {
    int i = WAD_CheckNumForName(name);
    if (i == -1) {
        Error("WAD_GetNumForName: %s not found!", name);
    }
    return i;
}

int WAD_LumpLength(int lump) {
    if (lump >= numlumps) {
        Error("WAD_LumpLength: %ld >= numlumps", (long)lump);
    }
    return lumpinfo[lump].size;
}

char *WAD_GetNameForNum(int lump) {
    if (lump >= numlumps) {
        Error("WAD_GetNameForNum: %ld >= numlumps", (long)lump);
    }
    return lumpinfo[lump].name;
}

void WAD_ReadLump(int lump, void *dest) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_ReadLump: %ld >= numlumps", (long)lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeRead(l->handle, dest, l->size);
}

void WAD_WriteLump(int lump, void *src) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_WriteLump: %ld >= numlumps", (long)lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeWrite(l->handle, src, l->size);
}

void *WAD_CacheLumpDec(const char *startname, int num, int zone, int tag) {
    char str[10];
    char name[8];
    strcpy(name, startname);
    ultoa(num, str, 10);
    if (strlen(str) + strlen(name) > 8) {
        Error("WAD_CacheLumpDec : Combined length of '%s' and '%s' > %d.\n", name, str, 8);
    }
    strcat(name, str);
    return WAD_CacheLumpNum(WAD_GetNumForName(name), zone, tag);
}

void *WAD_CacheLumpHex(const char *startname, int num, int zone, int tag) {
    char str[10];
    char name[8];
    strcpy(name, startname);
    ultoa(num, str, 16);
    if (strlen(str) + strlen(name) > 8) {
        Error("WAD_CacheLumpHex : Combined length of '%s' and '%s' > %d.\n", name, str, 8);
    }
    strcat(name, str);
    return WAD_CacheLumpNum(WAD_GetNumForName(name), zone, tag);
}
