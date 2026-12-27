/* Adapted from Deer-RE 0b7e2a3. Load the comparison count first. */
extern char **environ;
extern unsigned strlen(const char *);
#pragma intrinsic(strlen)
extern int compare_name(unsigned, const char *, const char *);
#pragma aux compare_name "strnicmp_" parm [ebx] [edx] [eax] modify exact [eax ebx edx];

char *getenv(const char *);
#pragma aux getenv modify exact [eax];
char *getenv(const char *name)
{
    char **entry, *s;
    unsigned n;
    entry = environ;
    if (entry && name) {
        n = strlen(name);
        goto check_entry;
        do {
            if (compare_name(n, name, s) == 0 && s[n] == '=')
                return s + (n + 1);
            ++entry;
check_entry:;
        } while ((s = *entry) != 0);
    }
    return 0;
}
