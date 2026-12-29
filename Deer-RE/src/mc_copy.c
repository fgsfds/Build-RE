typedef unsigned char uint8;
typedef unsigned uint32;

struct mc_allocation;
void mc_enter_preserved(uint8);
#pragma aux mc_enter_preserved modify exact [eax]
void mc_leave_preserved(void);
#pragma aux mc_leave_preserved modify exact [eax]
/* This argument-free AL predicate uses cdecl caller saves here.
 * Retain the external Watcom spelling shared with the other wrappers. */
uint8 __cdecl mc_slow_active(void);
#pragma aux (__cdecl) mc_slow_active "*_"
uint32 __pascal mc_check_buffers(uint32, uint32, uint32, uint32, uint32, struct mc_allocation *);
#pragma aux (__pascal) mc_check_buffers modify exact [eax ebx ecx edx]
void *mc_write_bytes(void *, const void *, uint32);
#pragma aux mc_write_bytes modify exact [eax ebx edx]

void *mc_copy(void *destination, const void *source, uint32 count);
#pragma aux mc_copy modify exact [eax ebx edx]

void *mc_copy(void *destination, const void *source, uint32 count)
{
    void *result;

    mc_enter_preserved(0x11);
    if (mc_slow_active())
        mc_check_buffers((uint32)destination, (uint32)source, count, 4, 0x8011, 0);
    /* Reload the original count from its stack slot after validation. */
    result = mc_write_bytes(destination, source, *(volatile uint32 *)&count);
    mc_leave_preserved();
    return result;
}
