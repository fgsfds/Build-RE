#include "mcblock.h"

/* The record includes the guards until adjusted for the client callback. */
void __pascal mc_adjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_adjust_allocation modify exact [eax edx ebx]

void __pascal mc_adjust_allocation(struct mc_allocation *record)
{
    if (!(record->flags & 0x600)) {
        uint32 width = mc_guard_width;
        record->size -= width * 2;
        record->address = record->address + width;
        record->flags |= 0x200;
    }
}

void __pascal mc_unadjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_unadjust_allocation modify exact [eax edx ebx]

void __pascal mc_unadjust_allocation(struct mc_allocation *record)
{
    if (record->flags & 0x600) {
        uint32 width = mc_guard_width;
        record->size += width * 2;
        record->address -= width;
        record->flags &= ~0x200;
    }
}

/* Error numbers are one-based. The callers supply codes 1 through 15. */
extern uint32 mc_status, mc_error_bits_value;

void __pascal mc_raise(uint32);
#pragma aux (__pascal) mc_raise modify exact [eax ecx]

void __pascal mc_raise(uint32 error)
{
    mc_status = error;
    if (error)
        error = 1u << (error - 1);
    mc_error_bits_value |= error;
}

extern uint8 mc_guard_pattern[];
void mc_write_bytes(void *, const void *, uint32);
#pragma aux mc_write_bytes modify exact [eax ebx ecx edx]
int mc_compare_far(const void __far *, const void __far *, uint32);
#pragma aux mc_compare_far parm routine [eax dx] [ebx cx] modify exact [eax ebx ecx edx]

void __pascal mc_write_guard(uint32);
#pragma aux (__pascal) mc_write_guard modify exact [eax ebx ecx edx]
void __pascal mc_write_end_guard(uint32, uint32);
#pragma aux (__pascal) mc_write_end_guard modify exact [eax ebx ecx edx]
uint32 __pascal mc_test_guard(uint32);
#pragma aux (__pascal) mc_test_guard modify exact [eax ebx ecx edx]
uint32 __pascal mc_test_end_guard(uint32, uint32);
#pragma aux (__pascal) mc_test_end_guard modify exact [eax ebx ecx edx]

void __pascal mc_write_guard(uint32 pointer)
{
    mc_write_bytes((void *)pointer, mc_guard_pattern, mc_guard_width);
}

/* size includes the trailing guard. */
void __pascal mc_write_end_guard(uint32 pointer, uint32 size)
{
    mc_write_guard(pointer + (size - mc_guard_width));
}

uint32 __pascal mc_test_guard(uint32 pointer)
{
    if (mc_guard_width == 2)
        return *(uint16 *)pointer != *(uint16 *)mc_guard_pattern;
    return mc_compare_far((void *)pointer, mc_guard_pattern, mc_guard_width);
}

uint32 __pascal mc_test_end_guard(uint32 pointer, uint32 size)
{
    return mc_test_guard(pointer + (size - mc_guard_width));
}
