extern char *_LpCmdLine;
extern char *_LpPgmName;
extern char **_argv;
extern int _argc;
extern char **___Argv;
extern int ___Argc;
extern void *malloc(unsigned);
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);

static int _SplitParms(char *, char **, char **);

void __Init_Argv(void)
{
    char *end;
    char *args;
    int argc;
    unsigned len;

    /* First count the arguments without writing to the DOS command line.
       The string copy precedes the pointer array in the same allocation. */
    argc = _SplitParms(_LpCmdLine, 0, &end) + 1;
    len = end - _LpCmdLine + 1;
    args = malloc((argc + 1) * sizeof(char *) + len);
    if (args != 0) {
        _argv = (char **)(args + len);
        memcpy(args, _LpCmdLine, len);
        _argv[0] = _LpPgmName;
        _SplitParms(args, _argv + 1, &end);
        _argc = argc;
        _argv[argc] = 0;
    } else {
        _argv = 0;
        _argc = 0;
    }
    /* The startup copy retains the count even if allocation failed. */
    ___Argc = argc;
    ___Argv = _argv;
}

static int _SplitParms(char *p, char **argv, char **end)
{
    int argc = 0;
    char *start;
    char *out;

    /* Quoted tokens also allow escaped backslashes. Cast character
       comparisons to int to preserve the original register widths. */
    for (;;) {
        while ((int)*p == ' ' || (int)*p == '\t')
            ++p;
        if (*p == '\0')
            break;
        if ((int)*p == '"') {
            ++p;
            out = start = p;
            while ((int)*p != '"' && *p != '\0') {
                if ((int)*p == '\\' && ((int)p[1] == '"' || (int)p[1] == '\\'))
                    ++p;
                if (argv)
                    *out++ = *p++;
                else
                    ++p;
            }
        } else {
            out = start = p;
            while (*p != '\0' && (int)*p != ' ' && (int)*p != '\t') {
                if ((int)*p == '\\' && (int)p[1] == '"')
                    ++p;
                if (argv)
                    *out++ = *p++;
                else
                    ++p;
            }
        }
        if (argv) {
            argv[argc] = start;
            ++argc;
            if (*p == '\0') {
                *out = '\0';
                break;
            }
            ++p;
            *out = '\0';
        } else {
            ++argc;
            if (*p == '\0')
                break;
            ++p;
        }
    }
    *end = p;
    return argc;
}
