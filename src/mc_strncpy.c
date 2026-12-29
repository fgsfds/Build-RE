#include "MCRUN.H"

uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]
char *strncpy(char *, const char *, uint32);
#pragma aux strncpy modify exact [eax ebx ecx edx]

enum { MC_STRNCPY = 25 };
char *mc_strncpy(char *, const char *, uint32);
#pragma aux mc_strncpy modify exact [eax ebx edx]

char *mc_strncpy(char *destination, const char *source, uint32 length)
{
    char *result;

    mc_enter(MC_STRNCPY);
    if (mc_slow_active())
        mc_check_buffers((uint32)destination, (uint32)source, length, 4, MC_STRNCPY, 0);
    result = strncpy(destination, source, length);
    mc_leave();
    return result;
}
