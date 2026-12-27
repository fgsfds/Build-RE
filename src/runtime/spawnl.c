extern char **environ;
/* Parameter order preserves the original stack-to-register forwarding. */
extern int spawn_environment(const char *const *, const char *, int, char **);
#pragma aux spawn_environment "spawnve_" parm [ebx] [edx] [eax] [ecx] modify exact [eax ebx ecx edx];
int spawnl(int, const char *, const char *, ...);
#pragma aux spawnl parm caller [] modify exact [eax];
int spawnl(int mode, const char *file, const char *first, ...)
{
    /* The variadic stack slots form the null-terminated argument vector. */
    return spawn_environment(&first, file, mode, environ);
}
