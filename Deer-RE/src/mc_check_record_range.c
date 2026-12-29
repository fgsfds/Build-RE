#include "mcblock.h"

extern char *mc_destination_role, *mc_msg_bounds, *mc_msg_bounds_detail;
extern uint8 mc_severity;
void __pascal mc_raise(uint32);
#pragma aux (__pascal) mc_raise modify exact [eax ecx]
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]
char *__pascal mc_record_text(struct mc_allocation *);
#pragma aux (__pascal) mc_record_text modify exact [eax ebx ecx edx]
void __cdecl mc_report(const char *, ...);
uint32 __pascal mc_check_guards(struct mc_allocation *, const char *, uint8);
#pragma aux (__pascal) mc_check_guards modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_record_range(uint8, struct mc_allocation *, uint32, uint8 *);
#pragma aux (__pascal) mc_check_record_range modify exact [eax ebx ecx edx]

uint32 __pascal mc_check_record_range(uint8 operation, struct mc_allocation *record,
                                      uint32 length, uint8 *pointer)
{
    uint32 result, end, offset, size, guard;
    result = 0;
    offset = (uint32)pointer - (uint32)record->address;
    end = offset + length;
    size = record->size;
    guard = (record->flags & 0x400) ? 0 : mc_guard_width;
    if (operation != 21 && operation != 26 && !(record->flags & 0x800))
        mc_check_guards(record, mc_destination_role, operation);

    /* A zero-length range can start at the first byte of the trailing guard. */
    if (guard > offset || ((size - guard <= offset) && length != 0) || size - guard < end) {
        mc_raise(12);
        mc_severity = 2;
        mc_report(mc_msg_bounds, mc_context(), length);
        mc_report(mc_msg_bounds_detail, mc_record_text(record));
        result = 4;
    }
    return result;
}
