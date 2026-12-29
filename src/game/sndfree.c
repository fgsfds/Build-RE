extern void free(void *);

int USRHOOKS_FreeMem(void *memory)
{
    free(memory);
    return 0;
}
