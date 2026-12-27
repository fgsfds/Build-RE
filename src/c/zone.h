/* MACT zone allocator. See zone.c for attribution and DOS semantics. */
#ifndef MACT_ZONE_H
#define MACT_ZONE_H

int Z_Init(long size);
int Z_GetFreeZone(void);
void Z_ShutDownZone(int zone);
void Z_ShutDown(void);
void *Z_Malloc(int size, int tag, int zone, void **user);
void Z_Realloc(void **ptr, int newsize);
int Z_GetSize(void *ptr);
void Z_Free(void *ptr);
void Z_FreeTags(int zone, int lowtag, int hightag);
void Z_FreeZone(int zone);
void Z_ChangeTag(void *ptr, int tag);
int Z_ZoneUsed(int zone);
int Z_ZoneFree(int zone);
int Z_ZoneSize(int zone);
int Z_AvailHeap(void);
void Z_DumpHeap(int lowtag, int hightag);
void Z_CheckHeap(void);

#endif
