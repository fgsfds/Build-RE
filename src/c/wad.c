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
        Error("WAD_LumpLength: %i >= numlumps", lump);
    }
    return lumpinfo[lump].size;
}

char *WAD_GetNameForNum(int lump) {
    if (lump >= numlumps) {
        Error("WAD_GetNameForNum: %i >= numlumps", lump);
    }
    return lumpinfo[lump].name;
}

void WAD_ReadLump(int lump, void *dest) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_ReadLump: %i >= numlumps", lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeRead(l->handle, dest, l->size);
}

void WAD_WriteLump(int lump, void *src) {
    lumpinfo_t *l;
    if (lump >= numlumps) {
        Error("WAD_WriteLump: %i >= numlumps", lump);
    }
    l = &lumpinfo[lump];
    _lseek(l->handle, l->position, 0);
    SafeWrite(l->handle, src, l->size);
}
