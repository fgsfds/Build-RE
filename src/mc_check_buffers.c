#include "mcblock.h"

typedef void __cdecl mc_buffer_callback(uint32, uint32, uint32);
extern mc_buffer_callback *mc_checked_callback;
extern uint8 mc_callback_depth, mc_flags0, mc_severity, mc_suppressed;
extern uint32 mc_checking, mc_status, mc_limit, mc_last_source;
extern char *mc_source_role, *mc_destination_role;
extern char *mc_msg_overlap, *mc_msg_overlap_detail, *mc_msg_limit;
extern char *mc_msg_stack, *mc_msg_stack_detail, *mc_msg_frame;
extern char *mc_operation_names[];

void __pascal mc_raise(uint32);
#pragma aux (__pascal) mc_raise modify exact [eax ecx]
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]
void __cdecl mc_report(const char *, ...);
uint32 __pascal mc_find_record(uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_find_record modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_access(uint8, uint32, const char *);
#pragma aux (__pascal) mc_check_access modify exact [eax ebx ecx edx]
uint32 __pascal mc_stack_boundary(uint32);
uint16 __pascal mc_stack_overlap(uint32, uint32, signed char);
#pragma aux (__pascal) mc_stack_overlap value [ax] modify exact [eax ebx ecx]
uint32 __pascal mc_check_small_pointer(uint32, const char *, uint32);
#pragma aux (__pascal) mc_check_small_pointer modify exact [eax ebx ecx edx]
uint8 mc_in_stack(uint32);
#pragma aux mc_in_stack value [al] modify exact [eax]
uint32 __pascal mc_check_record_range(uint8, struct mc_allocation *, uint32, uint8 *);
#pragma aux (__pascal) mc_check_record_range modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]

/* A fill operation has no source pointer. */
#define MC_NO_SOURCE ((uint32)-6)

uint32 __pascal mc_check_buffers(uint32 destination, uint32 source, uint32 length,
                                 uint32 stack_bias, uint32 operation,
                                 struct mc_allocation *record)
{
    uint32 status = 0, delta, destination_below, limited, boundary, destination_in_stack;
    uint8 code = (uint8)operation;
    struct mc_allocation local_record;
    if (!mc_checking) {
        mc_checking = 1;
        mc_status = status;
        if (!record)
            record = &local_record;
        record->address = 0;
        if (length) {
            if (!mc_check_small_pointer(destination, mc_destination_role, 1))
                mc_check_small_pointer(length - 1 + destination, mc_destination_role, 1);
            if (source != MC_NO_SOURCE)
                mc_check_small_pointer(source, mc_source_role, 0);
        }

        /* Only the low byte indexes the name table. Overlap uses a signed distance. */
        if ((operation & 0x8000) && (int)(delta = destination - source) > 0 &&
            (int)delta < (int)length) {
            mc_raise(10);
            mc_severity = 2;
            mc_report(mc_msg_overlap, mc_context(), length);
            mc_report(mc_msg_overlap_detail, mc_operation_names[code], destination, source);
        }

        limited = mc_suppressed == 1 && mc_limit != 0 && mc_limit != 2 && mc_limit != 4;
        if (limited && length > mc_limit) {
            mc_raise(12);
            mc_report(mc_msg_limit, mc_context(), length, mc_limit);
        }

        if (mc_flags0 & 32) {
            destination_in_stack = mc_in_stack(destination);
            if (destination_in_stack || mc_in_stack(source)) {
                boundary = mc_stack_boundary(stack_bias);
                destination_below = 0;
                if ((destination_in_stack && (destination_below = destination < boundary)) ||
                    (!destination_in_stack && source < boundary)) {
                    mc_raise(7);
                    mc_severity = 2;
                    mc_report(mc_msg_stack, mc_context(), length,
                              destination_below ? mc_destination_role : mc_source_role);
                    mc_report(mc_msg_stack_detail,
                              destination_below ? mc_destination_role : mc_source_role,
                              destination_below ? destination : source,
                              boundary - (destination_below ? destination : source));
                } else if (destination_in_stack) {
                    if (length > 65535 || mc_stack_overlap(destination, length, -1)) {
                        mc_raise(8);
                        mc_report(mc_msg_frame, mc_context(), length);
                    }
                }
            }
        }

        if (!limited) {
            int enabled = !(mc_flags0 & 2);
            if (enabled && mc_find_record(destination, record))
                mc_check_record_range(code, record, length, (uint8 *)destination);
        }
        if (length && !mc_status) {
            if (!mc_check_access(code, destination, mc_destination_role) &&
                source != MC_NO_SOURCE)
                mc_check_access(code, source, mc_source_role);
        }

        status = mc_status;
        mc_last_source = source;
        if (mc_checked_callback) {
            int enabled = !(mc_flags0 & 2);
            if (enabled) {
                ++mc_callback_depth;
                mc_checked_callback(status, destination, length);
                --mc_callback_depth;
            }
        }
        mc_checking = 0;
    }
    return status;
}
