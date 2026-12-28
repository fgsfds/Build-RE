// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "sprlist.h"

extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []
int lot7p_insert_sector(short);
int lot7p_insert_status(short);
int lot7p_remove_sector(short);
int lot7p_remove_status(short);

void lot7p_reset_sprites(void)
{
    int i;

    /* Head 1024 owns each free chain. Keep the counted head loops so
       the compiler emits indexed word stores. */
    i = 0;
    do {
        lot7p_sector_heads[i] = -1;
    } while (++i < MAX_LISTS);
    lot7p_sector_heads[MAX_LISTS] = 0;
    for (i = 0; i < MAX_SPRITES; ++i) {
        lot7p_prev_sector[i] = i - 1;
        lot7p_next_sector[i] = i + 1;
        lot7p_sprites[i].sector = MAX_LISTS;
    }
    lot7p_prev_sector[0] = -1;
    lot7p_next_sector[MAX_SPRITES - 1] = -1;

    i = 0;
    do {
        lot7p_status_heads[i] = -1;
    } while (++i < MAX_LISTS);
    lot7p_status_heads[MAX_LISTS] = 0;
    for (i = 0; i < MAX_SPRITES; ++i) {
        lot7p_prev_status[i] = i - 1;
        lot7p_next_status[i] = i + 1;
        lot7p_sprites[i].status = MAX_LISTS;
    }
    lot7p_prev_status[0] = -1;
    lot7p_next_status[MAX_SPRITES - 1] = -1;
    lot7p_return_five();
}

/* The two chains are maintained in lockstep. Preserve the order and
   return only the sector insertion result. */
/* Both wrappers below share the call order in TekWar and Witchaven.
 * The list operations themselves use this version's 40-byte sprite. */
int lot7p_link_sprite(short sector, short status)
{
    lot7p_insert_status(status);
    return lot7p_insert_sector(sector);
}

int lot7p_insert_sector(short sector)
{
    short slot;

    if (sector >= MAX_LISTS || lot7p_sector_heads[MAX_LISTS] == -1)
        return -1;
    slot = lot7p_sector_heads[MAX_LISTS];
    lot7p_sector_heads[MAX_LISTS] = lot7p_next_sector[slot];
    if (lot7p_sector_heads[MAX_LISTS] >= 0)
        lot7p_prev_sector[lot7p_sector_heads[MAX_LISTS]] = -1;
    lot7p_prev_sector[slot] = -1;
    lot7p_next_sector[slot] = lot7p_sector_heads[sector];
    if (lot7p_sector_heads[sector] >= 0)
        lot7p_prev_sector[lot7p_sector_heads[sector]] = slot;
    lot7p_sector_heads[sector] = slot;
    lot7p_sprites[slot].sector = sector;
    return slot;
}

int lot7p_insert_status(short status)
{
    short slot;

    if (status >= MAX_LISTS || lot7p_status_heads[MAX_LISTS] == -1)
        return -1;
    slot = lot7p_status_heads[MAX_LISTS];
    lot7p_status_heads[MAX_LISTS] = lot7p_next_status[slot];
    if (lot7p_status_heads[MAX_LISTS] >= 0)
        lot7p_prev_status[lot7p_status_heads[MAX_LISTS]] = -1;
    lot7p_prev_status[slot] = -1;
    lot7p_next_status[slot] = lot7p_status_heads[status];
    if (lot7p_status_heads[status] >= 0)
        lot7p_prev_status[lot7p_status_heads[status]] = slot;
    lot7p_status_heads[status] = slot;
    lot7p_sprites[slot].status = status;
    return slot;
}

int lot7p_unlink_sprite(short slot)
{
    lot7p_remove_status(slot);
    return lot7p_remove_sector(slot);
}

int lot7p_remove_sector(short slot)
{
    if (lot7p_sprites[slot].sector == MAX_LISTS)
        return -1;
    if (slot == lot7p_sector_heads[lot7p_sprites[slot].sector])
        lot7p_sector_heads[lot7p_sprites[slot].sector] = lot7p_next_sector[slot];
    if (lot7p_prev_sector[slot] >= 0)
        lot7p_next_sector[lot7p_prev_sector[slot]] = lot7p_next_sector[slot];
    if (lot7p_next_sector[slot] >= 0)
        lot7p_prev_sector[lot7p_next_sector[slot]] = lot7p_prev_sector[slot];

    if (lot7p_sector_heads[MAX_LISTS] >= 0)
        lot7p_prev_sector[lot7p_sector_heads[MAX_LISTS]] = slot;
    lot7p_prev_sector[slot] = -1;
    lot7p_next_sector[slot] = lot7p_sector_heads[MAX_LISTS];
    lot7p_sector_heads[MAX_LISTS] = slot;
    lot7p_sprites[slot].sector = MAX_LISTS;
    return 0;
}

int lot7p_remove_status(short slot)
{
    if (lot7p_sprites[slot].status == MAX_LISTS)
        return -1;
    if (slot == lot7p_status_heads[lot7p_sprites[slot].status])
        lot7p_status_heads[lot7p_sprites[slot].status] = lot7p_next_status[slot];
    if (lot7p_prev_status[slot] >= 0)
        lot7p_next_status[lot7p_prev_status[slot]] = lot7p_next_status[slot];
    if (lot7p_next_status[slot] >= 0)
        lot7p_prev_status[lot7p_next_status[slot]] = lot7p_prev_status[slot];

    if (lot7p_status_heads[MAX_LISTS] >= 0)
        lot7p_prev_status[lot7p_status_heads[MAX_LISTS]] = slot;
    lot7p_prev_status[slot] = -1;
    lot7p_next_status[slot] = lot7p_status_heads[MAX_LISTS];
    lot7p_status_heads[MAX_LISTS] = slot;
    lot7p_sprites[slot].status = MAX_LISTS;
    return 0;
}

/* An unchanged list is an error here. Index 1024 unlinks a slot and
   the insertion fails by design, leaving it on the free chain. */
int lot7p_change_sector(short slot, short sector)
{
    if (sector < 0 || sector > MAX_LISTS)
        return -1;
    if (sector == lot7p_sprites[slot].sector || lot7p_sprites[slot].sector == MAX_LISTS)
        return -1;
    if (lot7p_remove_sector(slot) < 0)
        return -1;
    lot7p_insert_sector(sector);
    return 0;
}

int lot7p_change_status(short slot, short status)
{
    if (status < 0 || status > MAX_LISTS)
        return -1;
    if (status == lot7p_sprites[slot].status || lot7p_sprites[slot].status == MAX_LISTS)
        return -1;
    if (lot7p_remove_status(slot) < 0)
        return -1;
    lot7p_insert_status(status);
    return 0;
}
