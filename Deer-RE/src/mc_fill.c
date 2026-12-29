typedef unsigned char uint8;
typedef unsigned uint32;

/* Keep the byte count in ESI across the diagnostic call. */
uint32 saved_count(uint32);
#pragma aux saved_count = parm nomemory [esi] value [esi] modify exact [];

void __pascal mc_enter(uint8);
#pragma aux (__pascal) mc_enter modify exact [eax ebx ecx edx]
void mc_leave(void);
#pragma aux mc_leave modify exact [eax ebx ecx edx]
struct mc_allocation;
uint8 mc_slow_active(void);
#pragma aux mc_slow_active value [al] modify exact [eax]
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]
void *mc_raw_fill(void *, int, uint32);
#pragma aux mc_raw_fill modify exact [eax edx]

void *mc_fill(void *destination, int value, uint32 count);
#pragma aux mc_fill modify exact [eax ebx edx]

void *mc_fill(void *destination, int value, uint32 count)
{
    void *result;
    mc_enter(0x13);
    if (mc_slow_active())
        mc_check_buffers((uint32)destination, (uint32)-6, count, 4, 0x13, 0);
    result = mc_raw_fill(destination, value, saved_count(count));
    mc_leave();
    return result;
}
