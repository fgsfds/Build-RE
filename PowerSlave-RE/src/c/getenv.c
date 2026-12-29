/* Watcom DOS runtime adapted from Deer-RE e6ace45. See docs/C-RESTORATION-PROGRESS.md. */
extern char **environ;
extern unsigned strlen(const char *);
#pragma intrinsic(strlen)

#ifdef RELEASE_EU
extern int _strnicmp(const char *, const char *, unsigned);
extern int separator(int);
#pragma aux separator = "" parm nomemory [eax] value [eax] modify exact [];
#else
extern int strnicmp(const char *, const char *, unsigned);
extern const char *entry_name(const char *);
#pragma aux entry_name = "" parm nomemory [eax] value [eax] modify exact [];
extern const char *query_name(const char *);
#pragma aux query_name = "" parm nomemory [edx] value [edx] modify exact [];
#endif

char *getenv(const char *name)
{
    char **entry, *s;
    unsigned n;
    entry = environ;
    if (entry && name) {
        n = strlen(name);
        goto check_entry;
        do {
#ifdef RELEASE_EU
            if (_strnicmp(s, name, n) == 0 && separator(s[n]) == '=')
#else
            const char *candidate = entry_name(s);
            const char *key = query_name(name);
            if (strnicmp(candidate, key, n) == 0 && s[n] == '=')
#endif
                return s + (n + 1);
            ++entry;
check_entry:;
        } while ((s = *entry) != 0);
    }
    return 0;
}
