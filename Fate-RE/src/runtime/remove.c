extern int unlink(const char *);

int remove(const char *name)
{
    return unlink(name);
}
