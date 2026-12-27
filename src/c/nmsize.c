/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
/* The preceding size includes the header and uses bit zero for allocation. */
unsigned _nmsize(void *block)
{
    return (((unsigned *)block)[-1] & ~1U) - sizeof(unsigned);
}

unsigned _msize(void *block)
{
    return _nmsize(block);
}
