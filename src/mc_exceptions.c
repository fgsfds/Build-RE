/* MemCheck exception callback state shared with the DPMI handlers. */
typedef unsigned char uint8;
typedef unsigned short uint16;
typedef unsigned uint32;

extern volatile uint8 mc_flags2, mc_extra_flags;
extern volatile uint8 mc_stack_state, mc_callback_depth;
extern volatile uint32 mc_exception_handler;
extern unsigned char mc_exception_vectors[];

void mc_install_vectors(void);
#pragma aux mc_install_vectors modify [eax ebx ecx edx]
void mc_restore_vectors(void);
#pragma aux mc_restore_vectors modify [eax ebx ecx edx]

uint32 __pascal mc_set_exception_handler(uint32 handler)
{
    uint32 previous = mc_exception_handler;

    mc_exception_handler = handler;
    if (handler) {
        if ((mc_flags2 & 1) && !(mc_extra_flags & 4)) {
            mc_extra_flags |= 4;
            mc_install_vectors();
        }
    } else if (mc_extra_flags & 4) {
        mc_restore_vectors();
        mc_extra_flags &= ~4;
    }
    return previous;
}

uint32 mc_get_exception_handler(void)
{
    return mc_exception_handler;
}

uint16 mc_begin_exception(void)
{
    uint16 previous = (uint16)((mc_extra_flags & 1) != 0);

    mc_extra_flags |= 1;
    mc_stack_state &= ~8;
    ++mc_callback_depth;
    return previous;
}

void mc_end_exception(void)
{
    mc_extra_flags &= ~1;
    --mc_callback_depth;
}

unsigned char *mc_vector_table(void)
{
    return mc_exception_vectors;
}

uint16 mc_in_exception(void)
{
    return (uint16)((mc_extra_flags & 1) != 0);
}

/* Watcom shares the report call and epilogue across all three entries.
 * These are called directly from the DPMI vector installation loop. */
void __cdecl mc_report(const char *format, ...);
extern const char mc_reset_error[];
extern const char mc_set_error[];
extern const char mc_get_error[];

void mc_report_reset_error(void);
#pragma aux mc_report_reset_error modify [eax ecx edx]

void mc_report_reset_error(void)
{
    mc_report(mc_reset_error);
}

void mc_report_set_error(void);
#pragma aux mc_report_set_error modify [eax ecx edx]

void mc_report_set_error(void)
{
    mc_report(mc_set_error);
}

void mc_report_get_error(void);
#pragma aux mc_report_get_error modify [eax ecx edx]

void mc_report_get_error(void)
{
    mc_report(mc_get_error);
}
