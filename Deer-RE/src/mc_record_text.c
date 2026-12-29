#include "MCFORMAT.H"
#include "MCTEXT.H"

void __pascal mc_adjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_adjust_allocation modify exact [eax edx ebx]
void __pascal mc_unadjust_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_unadjust_allocation modify exact [eax edx ebx]

char *__pascal mc_record_text(struct mc_allocation *record)
{
    char location[32];

    mc_format_location(location, record->file, record->line);
    mc_adjust_allocation(record);
    mc_format_text(mc_context_buffer, mc_text_record, mc_operation_name((uint8)record->flags),
                   (record->flags & 0x100) ? mc_suppressed_prefix : mc_normal_prefix,
                   location, record->size, (uint32)record->address, record->tag);
    mc_unadjust_allocation(record);
    return mc_context_buffer;
}
