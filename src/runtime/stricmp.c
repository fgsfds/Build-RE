extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
extern int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact [];

/* Watcom folds these public entry points onto the same CODE offset. */
int stricmp(const char *, const char *);
int strcmpi(const char *left, const char *right)
{
    return stricmp(left, right);
}

int _stricmp(const char *left, const char *right)
{
    return stricmp(left, right);
}

int stricmp(const char *left, const char *right)
{
    char a, b;
    int c;
    for (;;) {
        a = *left;
        b = *right;
        c = in_ecx(a);
        if (c >= 'A' && c <= 'Z')
            a += 'a' - 'A';
        c = in_ecx(b);
        if (c >= 'A' && c <= 'Z')
            b += 'a' - 'A';
        if (a != b || !b)
            break;
        ++left;
        ++right;
    }
    return in_al(a) - b;
}
