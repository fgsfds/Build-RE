#include "mcblock.h"

uint32 __pascal mc_tree_insert(uint32, struct mc_allocation *);
uint32 __pascal mc_tree_delete(uint32);

void __pascal mc_mark_allocation(struct mc_allocation *record)
{
    record->flags |= 0x800;
    mc_tree_delete((uint32)record->address);
    mc_tree_insert((uint32)record->address, record);
}
