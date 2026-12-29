/* The hook always writes the slot, including a null result on failure. */
extern void *malloc(unsigned);

int USRHOOKS_GetMem(void **slot, unsigned size)
{
    *slot = malloc(size);
    return *slot ? 0 : -1;
}
