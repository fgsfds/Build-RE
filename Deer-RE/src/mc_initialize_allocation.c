#include "MCFORMAT.H"
#include "MCFAR.H"

uint32 __pascal mc_uses_guards(uint8);
#pragma aux (__pascal) mc_uses_guards modify exact [eax]

void __pascal mc_initialize_allocation(struct mc_allocation *record, uint8 operation,
                                       uint32 pointer, uint32 size)
{
    _fmemset(record, 0, sizeof(*record));
    /* The low byte holds the operation. The high byte holds its attributes. */
    *(uint8 *)&record->flags = operation;
    record->address = (uint8 *)pointer;
    record->size = size;
    record->tag = mc_allocation_sequence;
    record->file = mc_basename(mc_file);
    record->line = mc_line;
    if (mc_suppressed)
        record->flags |= 0x100;
    if (!mc_uses_guards(operation))
        record->flags |= 0x400;
}
