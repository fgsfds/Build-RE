#include "MCRUN.H"

int mc_format_arguments(char *, const char *, char **);
#pragma aux mc_format_arguments modify exact [eax ebx edx]

void __cdecl mc_report_formatted(const char *format, ...)
{
    char buffer[200];
    char *arguments;

    mc_enter(10);
    if (mc_enabled || mc_callback_depth) {
        /* The first variadic word follows the format pointer. */
        arguments = (char *)(&format + 1);
        mc_format_arguments(buffer, format, &arguments);
        arguments = 0;
        mc_report(buffer);
    }
    mc_leave();
}
