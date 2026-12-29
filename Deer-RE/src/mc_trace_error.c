#include "MCRUN.H"

extern const char mc_trace_file[], mc_previous_error[];

int __cdecl mc_print_line(const char *);
uint32 mc_logging_enabled(void);
#pragma aux mc_logging_enabled modify exact [eax]
uint32 mc_is_suppressed(void);
#pragma aux mc_is_suppressed modify exact [eax]
uint32 mc_has_severity(void);
#pragma aux mc_has_severity modify exact [eax]
uint8 mc_get_last_operation(void);
#pragma aux mc_get_last_operation value [al] modify exact [eax]
int __pascal mc_trace_stack(const char *);

int __cdecl mc_trace_error(const char *message)
{
    int result;

    mc_print_line(message);
    result = mc_logging_enabled();
    if (!result)
        return result;
    result = mc_is_suppressed();
    if (result)
        return result;
    result = mc_has_severity();
    if (result)
        return result;
    result = mc_get_last_operation() != 10;
    if (!result)
        return result;
    if (mc_depth >= 2)
        return result;
    result = mc_get_last_operation() != 1;
    if (!result)
        return result;

    mc_set_source(mc_trace_file, 77);
    return mc_trace_stack(mc_previous_error);
}
