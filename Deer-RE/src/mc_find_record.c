/* An inexact tree lookup may still identify a block containing the pointer. */
#include "mcblock.h"

extern struct mc_allocation *mc_active_record;
uint32 __pascal mc_tree_find(uint32, struct mc_allocation *);
uint32 mc_tree_read_current(void);
#pragma aux mc_tree_read_current modify exact [eax edx]
void mc_copy_far(void __far *, const void __far *, uint32);
#pragma aux mc_copy_far parm routine [eax dx] [ebx cx] modify exact [eax ebx ecx edx]

uint32 __pascal mc_find_record(uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_find_record modify exact [eax ebx ecx edx]

uint32 __pascal mc_find_record(uint32 pointer, struct mc_allocation *record)
{
    struct mc_allocation found;
    uint32 status, matched = 0;

    mc_active_record = &found;
    status = mc_tree_find(pointer, mc_active_record);
    if (!status || (status == 1 && !mc_tree_read_current() &&
                    mc_active_record->address <= (uint8 *)pointer &&
                    mc_active_record->address + mc_active_record->size > (uint8 *)pointer))
        matched = 1;
    if (matched)
        mc_copy_far(record, mc_active_record, sizeof(found));
    return matched;
}
