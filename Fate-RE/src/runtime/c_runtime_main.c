/* WLIB and the exact build use different external names for the same startup ABI. */
#ifdef FATE_CRT_MEMBER
#pragma aux argument_workspace_size "__ASTACKSIZ";
#pragma aux argument_workspace_end "__ASTACKPTR";
#pragma aux argc_value "____Argc";
#pragma aux argv_pointer "____Argv";
#endif

extern unsigned long argument_workspace_size;
extern unsigned char *argument_workspace_end;
extern int argc_value;
extern char **argv_pointer;
extern unsigned stackavail(void);
#pragma aux stackavail modify exact [eax];
extern void common_init(void);
extern int game_main(int, char **);
extern void runtime_exit(int);
#ifdef FATE_CRT_MEMBER
#pragma aux common_init "__CommonInit_" modify exact [eax];
#pragma aux game_main "main_" modify exact [eax edx];
#pragma aux runtime_exit "exit_" modify exact [eax];
#else
#pragma aux common_init modify exact [eax];
#pragma aux game_main modify exact [eax edx];
#pragma aux runtime_exit modify exact [eax];
#endif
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
    size = (argument_workspace_size + 3) & ~3UL;
    if (size < stackavail())
        workspace = reserve_argument_workspace(size);
    else
        workspace = 0;
    argument_workspace_end = (unsigned char *)((unsigned long)workspace + argument_workspace_size);
    common_init();
    runtime_exit(game_main(argc_value, argv_pointer));
}
