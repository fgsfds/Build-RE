typedef void ExitHook(void);
#pragma aux ExitHook modify exact [eax];

#ifdef FATE_CRT_MEMBER
/* The two empty handlers share a RET. Only the INT 23h slot names
 * the public routine. All three pointers are replaceable at runtime. */
static void _null_exit_rtn(void)
{
}

void __null_int23_exit(void)
{
}

#pragma aux atexit_hook "___atexit";
#pragma aux int23_exit_hook "___int23_exit";
#pragma aux fpe_exit_hook "___FPE_handler_exit";
ExitHook *atexit_hook = _null_exit_rtn;
ExitHook *int23_exit_hook = __null_int23_exit;
ExitHook *fpe_exit_hook = _null_exit_rtn;
#else
extern ExitHook *atexit_hook, *int23_exit_hook, *fpe_exit_hook;
#endif
extern void terminate_process(int status);
#pragma aux terminate_process "_exit_" modify exact [eax];

void exit_wrapper(int code);
#pragma aux exit_wrapper "exit_";
void exit_wrapper(int code)
{
    atexit_hook();
    int23_exit_hook();
    terminate_process(code);
}

/* Watcom emits the original tail jump for the non-returning startup exit. */
extern void startup_exit(int status);
#ifdef FATE_CRT_MEMBER
#pragma aux startup_exit "__exit_" aborts modify exact [eax edx];
#else
#pragma aux startup_exit aborts modify exact [eax edx];
#endif
void exit_after_runtime_hooks(int code);
#pragma aux exit_after_runtime_hooks "_exit_";
void exit_after_runtime_hooks(int code)
{
    int23_exit_hook();
    fpe_exit_hook();
    startup_exit(code);
}
