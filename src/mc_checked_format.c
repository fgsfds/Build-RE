#include "MCOPS.H"

int mc_format_arguments(char *, const char *, char **);
#pragma aux mc_format_arguments modify exact [eax edx ebx]

int mc_checked_format(char *destination, const char *format, char **arguments)
{
    int length;

    mc_enter(26);
    mc_check_small_pointer((uint32)destination, mc_destination_role, 1);
    mc_check_small_pointer((uint32)format, mc_source_role, 0);
    mc_check_small_pointer((uint32)arguments, mc_source_role, 0);
    length = mc_format_arguments(destination, format, arguments);
    if (mc_slow_active())
        mc_check_buffers((uint32)destination, (uint32)-6, (uint32)length + 1, 4, 26, 0);
    mc_leave();
    return length;
}
