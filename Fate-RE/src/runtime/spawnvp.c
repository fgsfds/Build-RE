extern char **environ;
extern int spawnvpe(int, const char *, const char *const *, char **);
#pragma aux spawnvpe modify exact [eax ecx];

int spawnvp(int, const char *, const char *const *);
#pragma aux spawnvp modify exact [eax];
int spawnvp(int mode, const char *file, const char *const *arguments)
{
    return spawnvpe(mode, file, arguments, environ);
}
