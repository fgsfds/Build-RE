/* Argument parsing adapted from Deer-RE e6ace45 and Fate-RE 1253732.
 * See docs/C-RESTORATION-PROGRESS.md. */
extern char **last_arg(char **);
#ifdef RELEASE_EU
#pragma aux last_arg = "" parm nomemory [ecx] value [ecx] modify exact [];
#define argument_copy(p) (p)
#define ARG_CHAR(c) ((int)(c))
#else
#pragma aux last_arg = "" parm nomemory [edx] value [edx] modify exact [];
/* The earlier runtime carries the allocation in EDX across the text copy. */
extern char *argument_copy(char *);
#pragma aux argument_copy = "" parm nomemory [edx] value [edx] modify exact [];
#define ARG_CHAR(c) (c)
#endif

extern char *_LpCmdLine;
extern char *_LpPgmName;
extern char **_argv;
extern int _argc;
extern char **___Argv;
extern int ___Argc;
extern void *_nmalloc(unsigned);
extern void *memcpy(void *, const void *, unsigned);
#pragma intrinsic(memcpy);

static int _SplitParms(char *, char **, char **);

void __Init_Argv(void)
{
    char *end;
    char *args;
    char **vector;
    int argc;
    unsigned len;

    /* First count the arguments without writing to the DOS command line.
       The string copy precedes the pointer array in the same allocation. */
    argc = _SplitParms(_LpCmdLine, 0, &end) + 1;
    len = end - _LpCmdLine + 1;
    args = argument_copy(_nmalloc((argc + 1) * sizeof(char *) + len));
    if (args != 0) {
        _argv = (char **)(args + len);
        memcpy(args, _LpCmdLine, len);
        vector = _argv;
        vector[0] = _LpPgmName;
        _SplitParms(argument_copy(args), vector + 1, &end);
        _argc = argc;
        *last_arg(_argv + argc) = 0;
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

    /* Quoted tokens also allow escaped backslashes. Only Exhumed
       compares the promoted characters in full registers. */
    for (;;) {
        while (ARG_CHAR(*p) == ' ' || ARG_CHAR(*p) == '\t')
            ++p;
        if (*p == '\0')
            break;
        if (ARG_CHAR(*p) == '"') {
            ++p;
            out = start = p;
            while (ARG_CHAR(*p) != '"' && *p != '\0') {
                if (ARG_CHAR(*p) == '\\' && (ARG_CHAR(p[1]) == '"' || ARG_CHAR(p[1]) == '\\'))
                    ++p;
                if (argv)
                    *out++ = *p++;
                else
                    ++p;
            }
        } else {
            out = start = p;
            while (*p != '\0' && ARG_CHAR(*p) != ' ' && ARG_CHAR(*p) != '\t') {
                if (ARG_CHAR(*p) == '\\' && ARG_CHAR(p[1]) == '"')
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
