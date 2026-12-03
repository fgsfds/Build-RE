#include "build95.h"

extern short headspritestat[];
extern short nextspritestat[];
extern unsigned char cSectorUsed[];

extern void *_nmalloc(int size);
extern void _nfree(void *ptr);
extern void *memset(void *dst, int c, unsigned int n);
extern void precache(void);

int USRHOOKS_GetMem(void **ptr, int size) {
    void *p = _nmalloc(size);
    if (!p) {
        return -1;
    }
    *ptr = p;
    return 0;
}

int USRHOOKS_FreeMem(void *ptr) {
    if (!ptr) {
        return -1;
    }
    _nfree(ptr);
    return 0;
}

void DeleteAllSprites(void) {
    short i;
    for (i = 0; i < 1024; i++) {
        int spr = headspritestat[i];
        while (spr != -1) {
            int next = nextspritestat[spr];
            mydeletesprite((short)spr);
            spr = next;
        }
    }
}

void ClearSectorsUsed(void) {
    memset(cSectorUsed, 0, 128);
}

void BuildWallCenters(void) {
}

void myprecache(void) {
    precache();
}
