typedef unsigned uint32;

/* Keep the byte count in ESI across the diagnostic call. */
uint32 saved_count(uint32);
#pragma aux saved_count = parm nomemory [esi] value [esi] modify exact [];

void __pascal mc_set_location(const char *, uint32, uint32);
#pragma aux (__pascal) mc_set_location modify exact [eax ebx ecx edx]
void *mc_fill(void *, int, uint32);
#pragma aux mc_fill modify exact [eax ebx edx]

void *mc_checked_fill(void *, int, uint32, const char *, uint32, uint32);
#pragma aux mc_checked_fill parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx]

void *mc_checked_fill(void *destination, int value, uint32 count, const char *file, uint32 line,
                      uint32 capacity)
{
    mc_set_location(file, line, capacity);
    return mc_fill(destination, value, saved_count(count));
}

const unsigned char mc_checked_fill_padding[9] = {0};
