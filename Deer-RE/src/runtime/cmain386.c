extern unsigned long _ASTACKSIZ;
extern unsigned char *_ASTACKPTR;
extern int ___Argc;
extern char **___Argv;
extern unsigned stackavail(void);
#pragma aux stackavail modify exact [eax];
extern void common_init(void);
#pragma aux common_init "__CommonInit_" modify exact [eax];
extern int game_main(int, char **);
#pragma aux game_main "main_" modify exact [eax edx];
extern void runtime_exit(int);
#pragma aux runtime_exit "exit_" modify exact [eax];
/* Watcom's 386 alloca convention. Declaring the ESP change lets the
   compiler keep the workspace alive until the entry frame unwinds. */
extern void *reserve_argument_workspace(unsigned);
#pragma aux reserve_argument_workspace = "sub esp,eax" parm nomemory [eax] value [esp] modify exact nomemory [esp];

void runtime_main(void);
#pragma aux runtime_main "__CMain" modify exact [eax];
void runtime_main(void)
{
    unsigned long size;
    unsigned char *workspace;
    size = (_ASTACKSIZ + 3) & ~3UL;
    if (size < stackavail())
        workspace = reserve_argument_workspace(size);
    else
        workspace = 0;
    _ASTACKPTR = (unsigned char *)((unsigned long)workspace + _ASTACKSIZ);
    common_init();
    runtime_exit(game_main(___Argc, ___Argv));
}
