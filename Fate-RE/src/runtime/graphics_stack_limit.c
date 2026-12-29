extern const unsigned long graphics_stack_floor;

unsigned long graphics_stack_limit(void)
{
    return graphics_stack_floor;
}
