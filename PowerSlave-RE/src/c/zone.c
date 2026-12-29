/*
Copyright (C) 1994-1995 Apogee Software, Ltd.

This program is free software; you can redistribute it and/or
modify it under the terms of the GNU General Public License
as published by the Free Software Foundation; either version 2
of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.

See the GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program; if not, write to the Free Software
Foundation, Inc., 59 Temple Place - Suite 330, Boston, MA  02111-1307, USA.

*/

/* MACT zone routines adapted from Deer-RE src/mact/zone.c. PowerSlave uses
 * one circular block list with a rover, a pretag and 24-byte headers.
 * See docs/C-RESTORATION-PROGRESS.md for provenance. */
#include <string.h>
#include "file_lib.h"
#include "zone.h"
#pragma intrinsic(memcpy)
#define PU_PURGELEVEL 100
#define MINFRAGMENT 64
#define ZONEID 0x1a2b3c4d

#include <dos.h>

typedef struct memblock_s {
    int pretag;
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

extern void Error(const char *fmt, ...);
extern void *_nmalloc(unsigned size);
extern void _nfree(void *ptr);

static memzone_t *MemoryZone[8] = {NULL};
/* Storage for the DPMI 0500h query. The original BSS reserves 52 bytes. */
static unsigned MemInfo[13];

memzone_t *Z_GetZonePtr(int zone) {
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
    block->size = zone->size - sizeof(memzone_t);
    block->zone = (short)tag;
}

memzone_t *Z_AllocateZone(int zonenum, int size) {
    memzone_t *zone;
    zone = _nmalloc(size + sizeof(memzone_t));
    if (!zone)
        Error("Z_AllocateZone: Couldn't malloc %i bytes avail=%ld\n", size + sizeof(memzone_t),
              Z_AvailHeap());
    /* The DOS allocator records the request, excluding the extra header. */
    zone->size = size;
    Z_ClearZone(zonenum, zone);
    return zone;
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
    memzone_t *ptr = Z_AllocateZone(zone, size);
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

int Z_GetSize(void *ptr) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    if (!Z_GetZonePtr(block->zone)) {
        Error("Z_GetSize: Received pointer to inactive zone %d.", block->zone);
    }
    return block->size - sizeof(memblock_t);
}

void Z_Free(void *ptr) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    memzone_t *zone = Z_GetZonePtr(block->zone);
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

void Z_FreeTags(int zone, int lowtag, int hightag) {
    memzone_t *z = Z_GetZonePtr(zone);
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

void Z_FreeZone(int zone) {
    memzone_t *z = Z_GetZonePtr(zone);
    memblock_t *block;
    memblock_t *next;
    if (!z) {
        Error("Z_FreeZone: Tried to free inactive Zone %d.", zone);
    }
    block = z->blocklist.next;
    while (block != &z->blocklist) {
        next = block->next;
        if (!block->user) {
            block = next;
            continue;
        }
        Z_Free((unsigned char *)block + sizeof(memblock_t));
        block = next;
    }
    Z_ClearZone(zone, z);
}

void *Z_Malloc(int size, int tag, int zone, void **user) {
    memzone_t *z = Z_GetZonePtr(zone);
    memblock_t *base, *rover, *start, *last, *split;
    int extra;
    if (!z)
        Error("Z_Malloc: Tried to allocate %i bytes from inactive zone %d.", size, zone);

    size += sizeof(memblock_t);
    base = z->rover;
    if (!base->prev->user)
        base = base->prev;
    rover = base;
    /* Stop after a full scan. Z_Free can merge both sides of a block. */
    start = base->prev;
    last = NULL;
    do {
        if (last == start) {
            Z_DumpHeap(0, 200);
            Error("Z_Malloc: failed on allocation of %i bytes", size);
        }
        last = rover;
        if (rover->user) {
            if ((int)rover->tag < PU_PURGELEVEL) {
                rover = base = rover->next;
            } else {
                base = base->prev;
                Z_Free(rover + 1);
                base = base->next;
                rover = base->next;
            }
        } else {
            rover = rover->next;
        }
    } while (base->user || base->size < size);

    extra = base->size - size;
    if (extra > MINFRAGMENT) {
        split = (memblock_t *)((unsigned char *)base + size);
        split->user = NULL;
        split->tag = 0;
        split->size = extra;
        split->prev = base;
        split->zone = zone;
        split->next = base->next;
        split->next->prev = split;
        base->next = split;
        base->size = size;
    }
    if (user) {
        base->user = user;
        *user = base + 1;
    } else {
        if (tag >= PU_PURGELEVEL)
            Error("Z_Malloc: an owner is required for purgable blocks");
        base->user = (void **)2;
    }
    base->tag = tag;
    z->rover = base->next;
    base->pretag = ZONEID;
    return base + 1;
}

void Z_Realloc(void **ptr, int newsize) {
    memblock_t *block = (memblock_t *)((unsigned char *)*ptr - sizeof(memblock_t));
    int zonenum = block->zone;
    memzone_t *zone = Z_GetZonePtr(zonenum);
    int oldsize, tag;
    void *newptr;
    void **owner;
    if (!zone)
        Error("Z_Realloc: Tried to reallocate pointer to inactive zone %d.", block->zone);
    oldsize = block->size;
    tag = block->tag;
    owner = block->user;
    if (owner != ptr)
        owner = NULL;
    newptr = Z_Malloc(newsize, tag, zonenum, owner);
    /* Preserve the DOS copy of the stored size, including the header.
     * This can exceed the payload and is not a general-purpose realloc. */
    memcpy(newptr, *ptr, oldsize);
    Z_Free(*ptr);
    *ptr = newptr;
}

int Z_ZoneUsed(int zonenum) {
    memzone_t *zone = Z_GetZonePtr(zonenum);
    memblock_t *block;
    int total;
    if (!zone)
        Error("Z_ZoneUsed: Zone %d not active.", zonenum);
    total = 0;
    block = zone->blocklist.next;
    for (;;) {
        if (block->tag > 0 && block->user > 0)
            total += block->size;
        if (block->next == &zone->blocklist)
            break;
        block = block->next;
    }
    return total;
}

/* The largest free block, including its header. */
int Z_ZoneFree(int zonenum) {
    memzone_t *zone = Z_GetZonePtr(zonenum);
    memblock_t *block;
    int maximum;
    if (!zone)
        Error("Z_ZoneUsed: Zone %d not active.", zonenum);
    maximum = 0;
    block = zone->blocklist.next;
    for (;;) {
        if (!block->user && block->size > maximum)
            maximum = block->size;
        if (block->next == &zone->blocklist)
            break;
        block = block->next;
    }
    return maximum;
}

int Z_ZoneSize(int zone) {
    memzone_t *z = Z_GetZonePtr(zone);
    if (z == 0) {
        Error("Z_ZoneSize: Zone %d not active.", zone);
    }
    return z->size;
}

void Z_ChangeTag(void *ptr, int tag) {
    memblock_t *block = (memblock_t *)((unsigned char *)ptr - sizeof(memblock_t));
    if (!Z_GetZonePtr(block->zone)) {
        Error("Z_ChangeTag: Received pointer to inactive zone %d.", block->zone);
    }
    block->tag = (short)tag;
}

int Z_AvailHeap(void) {
    union REGS regs;
    struct SREGS sregs;
    memset(&sregs, 0, sizeof(sregs));
    regs.x.eax = 0x500;
    sregs.es = FP_SEG(MemInfo);
    regs.x.edi = FP_OFF(MemInfo);
    int386x(0x31, &regs, &regs, &sregs);
    return (int)MemInfo[0];
}

void Z_DumpHeap(int lowtag, int hightag) {
    memblock_t *block;
    long total;
    int zonenum;
    memzone_t *zone;
    zonenum = 0;
    while (zonenum < 8) {
        zone = Z_GetZonePtr(zonenum);
        if (!zone)
            SoftwareError("ZONE %d not active.\n", zonenum);
        else {
            SoftwareError("ZONE %d\n", zonenum);
            SoftwareError("zone size: %i  location: %p\n", zone->size, zone);
            SoftwareError("tag range: %i to %i\n", lowtag, hightag);
            total = 0;
            for (block = zone->blocklist.next; ; block = block->next) {
                if (block->tag >= lowtag && block->tag <= hightag) {
                    SoftwareError("block:%p    size:%7i    user:%p    tag:%3i\n", block, block->size,
                        block->user, block->tag);
                    total += block->size;
                }
                if (block->next == &zone->blocklist)
                    break;
                if ((unsigned char *)block + block->size != (unsigned char *)block->next)
                    SoftwareError("ERROR: block size does not touch the next block\n");
                if (block->next->prev != block)
                    SoftwareError("ERROR: next block doesn't have proper back link\n");
                if (!block->user && !block->next->user)
                    SoftwareError("ERROR: two consecutive free blocks\n");
            }
            SoftwareError("Total Size of blocks = %ld\n", total);
        }
        ++zonenum;
    }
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
            if (block->tag > 0 && block->user > 0 && block->pretag != ZONEID) {
                Error("Z_CheckHeap: Corrupted pretag\n");
            }
        }
    }
}
