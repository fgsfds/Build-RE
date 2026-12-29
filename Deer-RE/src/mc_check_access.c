/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCNULL.H"

extern char *mc_source_role, *mc_msg_null_pointer;
#pragma aux (__pascal) mc_raise modify exact [eax ecx]
uint32 __pascal mc_check_access(uint8, uint32, const char *);
#pragma aux (__pascal) mc_check_access modify exact [eax ebx ecx edx]

uint32 __pascal mc_check_access(uint8 operation, uint32 pointer, const char *role)
{
    uint32 invalid = mc_near_pointer_small(pointer) || mc_far_pointer_small(pointer);
    if (invalid) {
        mc_raise((role != mc_source_role) + 1);
        mc_report(mc_msg_null_pointer, mc_context(), role);
    }
    return invalid;
}
