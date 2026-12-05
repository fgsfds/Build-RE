#include <dos.h>

typedef struct memblock_s {
    int pad0;
    short tag;
    short pad6;
    int size;
    void **user;
    struct memblock_s *next;
    struct memblock_s *prev;
} memblock_t;

typedef struct {
    int size;
    memblock_t blocklist;
    memblock_t *rover;
} memzone_t;

extern void *memset(void *dst, int c, unsigned int n);
extern void *Z_GetZonePtr(int zone);
extern void Z_SetZonePtr(int zone, void *ptr);
extern int Z_GetFreeZone(void);
extern void *Z_AllocateZone(int zone, long size);
extern void Z_FreeZone(int zone);
extern void _nfree(void *ptr);

extern int MemInfo[];

int Z_Init(long size) {
    int zone = Z_GetFreeZone();
    void *ptr = Z_AllocateZone(zone, size);
    Z_SetZonePtr(zone, ptr);
    return zone;
}

void Z_ShutDownZone(int zone) {
    if (Z_GetZonePtr(zone) != 0) {
        Z_FreeZone(zone);
        _nfree(Z_GetZonePtr(zone));
        Z_SetZonePtr(zone, 0);
    }
}

void Z_ShutDown(void) {
    int i;
    for (i = 0; i < 8; i++) {
        if (Z_GetZonePtr(i) != 0) {
            Z_FreeZone(i);
            _nfree(Z_GetZonePtr(i));
            Z_SetZonePtr(i, 0);
        }
    }
}

void Z_ClearZone(int tag, memzone_t *zone) {
    memblock_t *block = (memblock_t *)(zone + 1);
    zone->blocklist.pad6 = 1;
    zone->blocklist.tag = (short)tag;
    zone->blocklist.next = block;
    zone->blocklist.prev = block;
    zone->blocklist.user = (void **)zone;
    zone->rover = block;
    block->user = 0;
    block->next = &zone->blocklist;
    block->prev = &zone->blocklist;
    block->tag = (short)tag;
    block->size = zone->size - sizeof(memzone_t);
}

int Z_AvailHeap(void) {
    union REGS regs;
    struct SREGS sregs;
    memset(&sregs, 0, sizeof(sregs));
    regs.x.eax = 0x500;
    sregs.es = FP_SEG(MemInfo);
    regs.x.edi = FP_OFF(MemInfo);
    int386x(0x31, &regs, &regs, &sregs);
    return MemInfo[0];
}
