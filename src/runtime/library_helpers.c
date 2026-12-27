extern const unsigned long graphics_stack_floor;

unsigned long graphics_stack_limit(void)
{
    return graphics_stack_floor;
}

long min(long a, long b)
{
    if (a >= b)
        a = b;
    return a;
}
