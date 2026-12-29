/* ASCII comparison and folded public names adapted from EPB-RE 57f273e.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
/* PowerSlave keeps the cursors in EAX and EDX until the final
 * subtraction. Exhumed widens each character before comparing it. */
#ifdef RELEASE_EU
extern unsigned char in_al(unsigned char);
#pragma aux in_al = parm nomemory [al] value [al] modify exact [];
extern int in_ecx(int);
#pragma aux in_ecx = parm nomemory [ecx] value [ecx] modify exact [];
#else
extern unsigned char in_bl(unsigned char);
#pragma aux in_bl = parm [bl] value [bl] modify exact [];
extern int in_edx(int);
#pragma aux in_edx = parm [edx] value [edx] modify exact [];
extern void keep_cursors(const char *, const char *);
#pragma aux keep_cursors = parm [eax] [edx] modify exact [];
#endif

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
#ifdef RELEASE_EU
    int c;
#endif
    for (;;) {
        a = *left;
        b = *right;
#ifdef RELEASE_EU
        c = in_ecx(a);
        if (c >= 'A' && c <= 'Z')
            a += 'a' - 'A';
        c = in_ecx(b);
        if (c >= 'A' && c <= 'Z')
            b += 'a' - 'A';
#else
        if (a >= 'A' && a <= 'Z')
            a += 'a' - 'A';
        if (b >= 'A' && b <= 'Z')
            b += 'a' - 'A';
#endif
        if (a != b || !b)
            break;
        ++left;
        ++right;
    }
#ifdef RELEASE_EU
    return in_al(a) - b;
#else
    keep_cursors(left, right);
    return in_edx(in_bl(a)) - b;
#endif
}
