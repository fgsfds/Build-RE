extern int __close(int);

int close(int handle)
{
    return __close(handle);
}
