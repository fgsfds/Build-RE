extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);
void *runtime_memcpy(void *, const void *, unsigned);
#pragma aux runtime_memcpy "memcpy_" modify exact [eax];
void *runtime_memcpy(void *destination, const void *source, unsigned size)
{
    return memcpy(destination, source, size);
}
