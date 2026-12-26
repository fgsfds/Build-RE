#include "mcblock.h"

typedef uint32 __cdecl mc_bad_free_callback(uint32);
extern mc_bad_free_callback *mc_bad_free_handler;
extern struct mc_allocation *mc_active_record;
extern uint8 mc_flags1, mc_severity, mc_search_heap, mc_callback_depth;
extern char *mc_before_guard, *mc_after_guard, *mc_allocation_role, *mc_destination_role;
extern char *mc_msg_invalid_free, *mc_msg_guard, *mc_msg_guard_detail;
extern char mc_s_6d7f[], mc_s_6d9a[];

void __pascal mc_raise(uint32);
#pragma aux (__pascal) mc_raise modify exact [eax ecx]
char *mc_context(void);
#pragma aux mc_context modify exact [eax ebx ecx edx]
void __cdecl mc_report(const char *, ...);
void __pascal mc_diagnostic(const char *);
char *__pascal mc_record_text(struct mc_allocation *);
#pragma aux (__pascal) mc_record_text modify exact [eax ebx ecx edx]
void __pascal mc_mark_allocation(struct mc_allocation *);
#pragma aux (__pascal) mc_mark_allocation modify exact [eax ebx ecx edx]
uint32 __pascal mc_test_guard(uint8 *);
#pragma aux (__pascal) mc_test_guard modify exact [eax ebx ecx edx]
uint32 __pascal mc_test_end_guard(uint8 *, uint32);
#pragma aux (__pascal) mc_test_end_guard modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_access(uint8, uint32, const char *);
#pragma aux (__pascal) mc_check_access modify exact [eax ebx ecx edx]
uint32 __pascal mc_uses_guards(uint8);
uint32 __pascal mc_tree_find(uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_tree_find modify exact [eax ebx ecx edx]
uint32 mc_validate_heap(uint32, uint32);
#pragma aux mc_validate_heap modify exact [eax ebx ecx edx]

/* Watcom's far copy passes the destination in DX:EAX and the source
 * in CX:EBX. Keep the local record's near offset in EBX before widening. */
void mc_copy_far(void __far *, const void __far *, uint32);
#pragma aux mc_copy_far parm routine [eax dx] [ebx cx] modify exact [eax ebx ecx edx]
const void *copy_source(const void *);
#pragma aux copy_source = parm nomemory [ebx] value [ebx] modify exact [];

uint32 __pascal mc_check_guards(struct mc_allocation *, const char *, uint8);
#pragma aux (__pascal) mc_check_guards modify exact [eax ebx ecx edx]
uint32 __pascal mc_lookup_allocation(uint32, uint8, struct mc_allocation *);
#pragma aux (__pascal) mc_lookup_allocation modify exact [eax ebx ecx edx]

uint32 __pascal mc_check_guards(struct mc_allocation *record, const char *role, uint8 operation)
{
    uint32 result = 0;
    uint32 failed;
    char *guard;
    int i;
    if (!(record->flags & 0x400)) {
        guard = mc_before_guard;
        i = 0;
        while (++i != 3) {
            if (i == 1)
                failed = mc_test_guard(record->address);
            else
                failed = mc_test_end_guard(record->address, record->size);
            if (failed) {
                mc_raise((guard == mc_after_guard) + 3);
                mc_severity = 2;
                mc_report(mc_msg_guard, mc_context(), role, guard);
                mc_report(mc_msg_guard_detail, role, mc_record_text(record));
                mc_mark_allocation(record);
            }
            guard = mc_after_guard;
            result |= failed;
        }
    }
    return result;
}

/* Return 1 for a tracked allocation, 2 for a validated heap block, or 0 on failure. */
uint32 __pascal mc_lookup_allocation(uint32 user_address, uint8 operation,
                                     struct mc_allocation *record)
{
    struct mc_allocation found;
    uint32 pointer = user_address;
    uint32 result = 0, search;
    if (!mc_check_access(operation, pointer, mc_allocation_role)) {
        if (mc_uses_guards(operation))
            search = pointer - mc_guard_width;
        else
            search = pointer;
        mc_active_record = &found;
        /* A nonzero result means the allocation tree missed the key. */
        if (mc_tree_find(search, mc_active_record)) {
            if (!mc_search_heap ||
                ((mc_flags1 & 128) && mc_search_heap && mc_validate_heap(pointer, 1) != 1)) {
                mc_raise(11);
                mc_report(mc_msg_invalid_free, mc_context(), pointer);
                /* VerifyF can recognize either the user address or the guard base. */
                if (mc_bad_free_handler) {
                    ++mc_callback_depth;
                    if (mc_bad_free_handler(pointer))
                        mc_diagnostic(mc_s_6d7f);
                    if (mc_bad_free_handler(search))
                        mc_diagnostic(mc_s_6d9a);
                    --mc_callback_depth;
                }
            } else
                result = 2;
        } else {
            mc_copy_far(record, copy_source(&found), sizeof(found));
            if (mc_uses_guards(operation))
                mc_check_guards(record, mc_destination_role, operation);
            result = 1;
        }
    }
    return result;
}
