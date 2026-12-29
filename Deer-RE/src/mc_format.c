#include "MCBLOCK.H"

extern char *mc_destination_role, *mc_source_role, *mc_buffer_role;
void __pascal mc_enter(uint8);
#pragma aux (__pascal) mc_enter modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_small_pointer(uint32, const char *, uint32);
#pragma aux (__pascal) mc_check_small_pointer modify exact [eax ebx ecx edx]
uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 __pascal mc_find_record(uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_find_record modify exact [eax ebx ecx edx]
uint32 __pascal mc_check_guards(struct mc_allocation *, const char *, uint8);
#pragma aux (__pascal) mc_check_guards modify exact [eax ebx ecx edx]
int mc_format_arguments(char *, const char *, char **);
#pragma aux mc_format_arguments modify exact [eax ebx edx]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]

/* Keep the length in ESI for the bounds check and in EDI for the return. */
int checked_length(int);
#pragma aux checked_length = parm nomemory [esi] value [esi] modify exact [];

int __cdecl mc_format(char *, const char *, ...);
#pragma aux (__cdecl) mc_format modify exact [eax]

int __cdecl mc_format(char *destination, const char *format, ...)
{
    struct mc_allocation record;
    char *arguments;
    int length;

    mc_enter(0x15);
    mc_check_small_pointer((uint32)destination, mc_destination_role, 1);
    mc_check_small_pointer((uint32)format, mc_source_role, 0);
    if (mc_slow_active() && mc_find_record((uint32)destination, &record))
        mc_check_guards(&record, mc_buffer_role, 0x15);

    /* Watcom passes the variadic arguments on the stack after format. */
    arguments = (char *)(&format + 1);
    length = mc_format_arguments(destination, format, &arguments);
    arguments = 0;

    if (mc_slow_active())
        mc_check_buffers((uint32)destination, (uint32)-6, checked_length(length) + 1, 4, 0x15, 0);

    mc_leave();
    return length;
}
