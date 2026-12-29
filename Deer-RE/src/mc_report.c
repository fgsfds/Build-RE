#include "MCSTATE.H"

char *strcpy(char *, const char *);
#pragma aux strcpy modify exact [eax ebx ecx edx]
int vsprintf(char *, const char *, void *);
#pragma aux vsprintf modify exact [eax ebx edx]
void __pascal mc_log_write(const char *);

void __cdecl mc_report(const char *format, ...)
{
    char copy[200], text[200];
    char *arguments;

    /* Watcom passes a pointer to its argument cursor to vsprintf. */
    arguments = (char *)&format + sizeof(format);
    strcpy(copy, format);
    vsprintf(text, copy, &arguments);
    *(char *volatile *)&arguments = 0;

    if (text[0] >= 'a' && text[0] <= 'z')
        text[0] -= 'a' - 'A';

    if (!mc_log_busy) {
        mc_log_busy = 1;
        mc_log_write(text);
        mc_log_busy = 0;
    }
    mc_message(text);
}
