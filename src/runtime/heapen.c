int __heap_enabled = 1;

int _heapenable(int enable)
{
    int previous = __heap_enabled;
    __heap_enabled = enable;
    return previous;
}
