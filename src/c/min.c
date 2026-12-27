/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
int min(int a, int b)
{
#ifdef RELEASE_EU
    if (a < b)
        return a;
    return b;
#else
    if (a >= b)
        a = b;
    return a;
#endif
}
