/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
static unsigned long next = 1;

static unsigned long *initrandnext(void)
{
    return &next;
}

int rand(void)
{
    unsigned long *seed = initrandnext();
    if (seed)
        return ((*seed = *seed * 0x41c64e6dUL + 0x3039) >> 16) & 0x7fff;
    return 0;
}

void srand(unsigned seed_value)
{
    unsigned long *seed = initrandnext();
    if (seed)
        *seed = seed_value;
}
