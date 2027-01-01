/* Reconstructed EPB configuration selection and name lookup. */
#define MAX_CONFIGS 20
#define NUMGAMEFUNCTIONS 52
/* Watcom DOS find_t places the short filename at byte 30. */
struct DOSFile {
    unsigned char info[30];
    char name[256];
    unsigned char padding[2];
};
extern char *strcpy(char *, const char *);
extern unsigned wrap_strlen(const char *);
extern int stricmp(const char *, const char *);
extern int printf(const char *, ...);
extern char CheckParm(char *);
extern void *SafeMalloc(unsigned long);
extern void SafeFree(void *);
extern int _dos_findfirst(char *, unsigned, struct DOSFile *), _dos_findnext(struct DOSFile *);
extern void KB_FlushKeyboardQueue(void), KB_ClearKeysDown(void);
extern long KB_KeyWaiting(void);
extern char KB_Getch(void);
extern int flush_buffer(void *);
extern unsigned long clock(void);
extern unsigned char console_out[];
extern char setup_file[], default_setup[], parm_setup[], **_argv;
extern char setup_title[], setup_underline[], setup_choice[], setup_letter[];
extern char setup_row[], setup_default_row[], setup_break[], setup_prompt[], setup_seconds[];
extern char setup_end[], using_setup[];
extern char *function_names[], analog_turning[], analog_strafing[], analog_moving[], analog_look[];
void CONFIG_GetSetupFilename(void)
{
    long i, count;
    char *names[MAX_CONFIGS];
    char pattern[12];
    char *ext;
    struct DOSFile found;
    unsigned long end, next;
    long seconds;
    /* PaintB.CFG supplies the mandatory extension and DOS 8.3 results
     * fit the original 128-byte allocations. */
    strcpy(setup_file, default_setup);
    ext = setup_file + wrap_strlen(setup_file) - 1;
    while (*ext != '.')
        ext--;
    strcpy(pattern + 1, ext);
    pattern[0] = '*';
    count = 0;
    if (!_dos_findfirst(pattern, 0, &found)) {
        do {
            names[count] = SafeMalloc(128);
            strcpy(names[count], found.name);
            count++;
            if (count == MAX_CONFIGS)
                break;
        } while (!_dos_findnext(&found));
    }
    i = CheckParm(parm_setup);
    if (i) {
        /* A supplied SETUPFILE argument suppresses both the chooser
         * and the final frees by resetting the count. */
        strcpy(setup_file, _argv[i + 1]);
        count = 0;
    }
    if (count > 1) {
        printf(setup_title);
        printf(setup_underline);
        printf(setup_choice);
        printf(setup_letter);
        for (i = 0; i < count; i++) {
            if (stricmp(names[i], default_setup))
                printf(setup_row, 'a' + (unsigned char)i, names[i]);
            else
                printf(setup_default_row, 'a' + (unsigned char)i, names[i]);
        }
        printf(setup_break);
        printf(setup_prompt, default_setup);
        KB_FlushKeyboardQueue();
        KB_ClearKeysDown();
        seconds = 9;
        next = clock();
        end = clock() + 1000;
        while (clock() < end) {
            if (clock() > next) {
                printf(setup_seconds, seconds);
                flush_buffer(console_out);
                seconds -= 1UL;
                next = clock() + 100;
            }
            if (KB_KeyWaiting()) {
                i = KB_Getch() - 'a';
                if (i >= 0 && i < count) {
                    strcpy(setup_file, names[i]);
                    break;
                }
            }
        }
        printf(setup_end);
    }
    if (count == 1)
        strcpy(setup_file, names[0]);
    printf(using_setup, setup_file);
    i = clock() + 75;
    while (clock() < (unsigned long)i)
        ;
    for (i = 0; i < count; i++)
        SafeFree(names[i]);
}

long CONFIG_FunctionNameToNum(char *name)
{
    long i;
    for (i = 0; i < NUMGAMEFUNCTIONS; i++)
        if (!stricmp(name, function_names[i]))
            return i;
    return -1;
}

/* Public input is a nonnegative ordinal. The release only tests
 * the upper bound. */
char *CONFIG_FunctionNumToName(long i)
{
    if (i < NUMGAMEFUNCTIONS)
        return function_names[i];
    return 0;
}

long CONFIG_AnalogNameToNum(char *name)
{
    if (!stricmp(name, analog_turning))
        return 0;
    if (!stricmp(name, analog_strafing))
        return 1;
    if (!stricmp(name, analog_moving))
        return 5;
    if (!stricmp(name, analog_look))
        return 2;
    return -1;
}
