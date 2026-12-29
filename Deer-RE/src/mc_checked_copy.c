typedef unsigned uint32;

/* Keep the byte count in ESI across the diagnostic call. */
uint32 saved_count(uint32);
#pragma aux saved_count = parm nomemory [esi] value [esi] modify exact [];

void __pascal mc_set_location(const char *, uint32, uint32);
#pragma aux (__pascal) mc_set_location modify exact [eax ebx ecx edx]
void *mc_copy(void *, const void *, uint32);
#pragma aux mc_copy modify exact [eax ebx edx]

void *mc_checked_copy(void *, const void *, uint32, const char *, uint32, uint32);
#pragma aux mc_checked_copy parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

void *mc_checked_copy(void *destination, const void *source, uint32 count, const char *file,
                      uint32 line, uint32 capacity)
{
    mc_set_location(file, line, capacity);
    return mc_copy(destination, source, saved_count(count));
}
