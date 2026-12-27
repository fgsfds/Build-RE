/* _heapenable returns the previous setting, including non-boolean values. */
int __heap_enabled = 1;

int _heapenable(int enable)
{
    int previous = __heap_enabled;
    __heap_enabled = enable;
    return previous;
}
