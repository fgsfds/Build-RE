/* Restored from the pinned MemCheck trace and validation instructions; see docs/RDH.md. */
#include "MCRUN.H"

uint32 strlen(const char *);
#pragma aux strlen modify exact [eax ecx edx]
char *__pascal mc_basename(const char *);
#pragma aux (__pascal) mc_basename modify exact [eax ebx ecx edx]

char *__pascal mc_basename(const char *path)
{
    /* MemCheck retains only the low byte of the path length. */
    uint32 index = (uint8)strlen(path);
    const char *end = (const char *)(index + (uint32)path);

    while (index) {
        --end;
        --index;
        if (*end == '\\') {
            ++index;
            break;
        }
    }
    return (char *)path + index;
}
