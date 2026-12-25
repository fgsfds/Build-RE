/* The preceding size includes the header and uses bit zero for allocation. */
unsigned _nmsize(void *block)
{
    return (((unsigned *)block)[-1] & ~1U) - sizeof(unsigned);
}
