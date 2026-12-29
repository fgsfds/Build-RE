#include "MCOPS.H"

/* The caller passes the read/write flag even for the common low-address error. */
uint32 __pascal mc_check_small_pointer(uint32 pointer, const char *role, uint32 writing)
{
    uint32 invalid = pointer < 16;

    if (invalid) {
        mc_raise(14);
        mc_report(mc_msg_pointer, mc_context(), role, pointer);
    }
    return invalid;
}
