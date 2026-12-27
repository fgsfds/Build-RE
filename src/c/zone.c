#include <dos.h>

typedef struct memblock_s {
    int pad0;
    short zone;
    short tag;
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
extern void *Z_AllocateZone(int zone, long size);
extern void Z_FreeZone(int zone);
void Z_Free(void *ptr);
extern void Error(const char *fmt, ...);
extern void _nfree(void *ptr);

extern memzone_t *MemoryZone[8];
extern int MemInfo[];

void *Z_GetZonePtr(int zone) {
    if (zone < 0 || zone >= 8) {
        Error("Z_GetZonePtr: zonenum out of range.");
    }
    return MemoryZone[zone];
}

void Z_SetZonePtr(int zone, void *ptr) {
    if (zone < 0 || zone >= 8) {
        Error("Z_SetZonePtr: zonenum out of range.");
    }
    MemoryZone[zone] = (memzone_t *)ptr;
}

int Z_GetFreeZone(void) {
    int freezone = -1;
    int i;
    for (i = 0; i < 8; i++) {
        if (Z_GetZonePtr(i) == 0) {
            freezone = i;
            break;
        }
    }
    if (freezone == -1) {
        Error("Z_GetFreeZone: No inactive zones available.");
    }
    return freezone;
}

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
    zone->blocklist.tag = 1;
    zone->blocklist.zone = (short)tag;
    zone->blocklist.next = block;
    zone->blocklist.prev = block;
    zone->blocklist.user = (void **)zone;
    zone->rover = block;
    block->user = 0;
    block->next = &zone->blocklist;
    block->prev = &zone->blocklist;
    block->zone = (short)tag;
    block->size = zone->size - sizeof(memzone_t);
}

void Z_FreeTags(int zone, int lowtag, int hightag) {
    memzone_t *z = (memzone_t *)Z_GetZonePtr(zone);
    memblock_t *block;
    memblock_t *next;
    if (z == 0) {
        return;
    }
    for (block = z->blocklist.next; block != &z->blocklist; block = next) {
        next = block->next;
        if (!block->user) {
            continue;
        }
        if (block->tag >= lowtag && block->tag <= hightag) {
            Z_Free((unsigned char *)block + sizeof(memblock_t));
        }
    }
}

int Z_ZoneSize(int zone) {
    memzone_t *z = (memzone_t *)Z_GetZonePtr(zone);
    if (z == 0) {
        Error("Z_ZoneSize: Zone %d not active.", zone);
    }
    return z->size;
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

void Z_Free(void *ptr) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    memzone_t *zone = (memzone_t *)Z_GetZonePtr(block->zone);
    memblock_t *other;

    if (!zone) {
        Error("Z_Free: Tried to free a pointer with inactive zone %d.", block->zone);
    }
    if (!block->user) {
        Error("Z_Free: freed a freed pointer");
    }
    if (block->user > (void **)0x100) {
        *block->user = 0;
    }
    block->user = 0;

    other = block->prev;
    if (!other->user) {
        other->size += block->size;
        other->next = block->next;
        other->next->prev = other;
        if (block == zone->rover) {
            zone->rover = other;
        }
        block = other;
    }

    other = block->next;
    if (!other->user) {
        block->size += other->size;
        block->next = other->next;
        block->next->prev = block;
        if (other == zone->rover) {
            zone->rover = block;
        }
    }
}


int Z_GetSize(void *ptr) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    if (!Z_GetZonePtr(block->zone)) {
        Error("Z_GetSize: Received pointer to inactive zone %d.", block->zone);
    }
    return block->size - sizeof(memblock_t);
}

void Z_ChangeTag(void *ptr, int tag) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    if (!Z_GetZonePtr(block->zone)) {
        Error("Z_ChangeTag: Received pointer to inactive zone %d.", block->zone);
    }
    block->tag = (short)tag;
}

void Z_CheckHeap(void) {
    int i;
    memzone_t *z;
    memblock_t *block;

    for (i = 0; i < 8; i++) {
        z = (memzone_t *)Z_GetZonePtr(i);
        if (!z) {
            continue;
        }
        for (block = z->blocklist.next; block->next != &z->blocklist; block = block->next) {
            if ((unsigned char *)block + block->size != (unsigned char *)block->next) {
                Error("Z_CheckHeap: block size does not touch the next block\n");
            }
            if (block->next->prev != block) {
                Error("Z_CheckHeap: next block doesn't have proper back link\n");
            }
            if (!block->user && !block->next->user) {
                Error("Z_CheckHeap: two consecutive free blocks\n");
            }
            if (block->tag > 0 && block->user > 0 && block->pad0 != 0x1a2b3c4d) {
                Error("Z_CheckHeap: Corrupted pretag\n");
            }
        }
    }
}
