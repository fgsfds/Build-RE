extern int in_eax(int);
#pragma aux in_eax = parm nomemory [eax] value [eax] modify exact [];

extern char **environ;
extern unsigned strlen(const char *);
#pragma intrinsic(strlen)
extern int strnicmp(const char *, const char *, unsigned);

char *getenv(const char *name)
{
    char **entry, *s;
    unsigned n;
    entry = environ;
    if (entry && name) {
        n = strlen(name);
        goto check_entry;
        do {
            if (strnicmp(s, name, n) == 0 && in_eax(s[n]) == '=')
                return s + (n + 1);
            ++entry;
check_entry:;
        } while ((s = *entry) != 0);
    }
    return 0;
}
