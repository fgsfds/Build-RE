/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern int unlink(const char *);

int remove(const char *name)
{
    return unlink(name);
}
