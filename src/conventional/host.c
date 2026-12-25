/* Link-only dependencies for the Build and Apogee trial. */
#include <stdlib.h>

void faketimerhandler(void) {}

int USRHOOKS_GetMem(void **pointer, unsigned size)
{
    *pointer = malloc(size);
    return *pointer ? 0 : -1;
}

int USRHOOKS_FreeMem(void *pointer)
{
    free(pointer);
    return 0;
}

int main(void) { return 0; }
