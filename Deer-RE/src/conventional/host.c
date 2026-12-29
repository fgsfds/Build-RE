/* Link-only dependencies for the Build and Apogee trial. */
void faketimerhandler(void) {}

/* The full game stage supplies these hooks through SNDALLOC and SNDFREE. */
#ifdef TOOLKIT_ONLY
#include <stdlib.h>

int USRHOOKS_GetMem(void **pointer, unsigned long size)
{
    *pointer = malloc(size);
    return *pointer ? 0 : -1;
}

int USRHOOKS_FreeMem(void *pointer)
{
    free(pointer);
    return 0;
}
#endif

int main(void) { return 0; }
