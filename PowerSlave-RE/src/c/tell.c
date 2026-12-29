/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];

long tell(int fd)
{
    return lseek(fd, 0, 1);
}
