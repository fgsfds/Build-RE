/* Watcom DOS runtime adapted from Deer-RE e6ace45. See docs/C-RESTORATION-PROGRESS.md. */
typedef void ExitHook(void);

/* Watcom merges both empty hooks at the same entry. */
static void _null_exit_rtn(void)
{
}

void __null_int23_exit(void)
{
}

ExitHook *__atexit = _null_exit_rtn;
ExitHook *__int23_exit = __null_int23_exit;
ExitHook *__FPE_handler_exit = _null_exit_rtn;

void _exit(int);

void exit(int code)
{
    __atexit();
    __int23_exit();
    _exit(code);
}

/* Watcom emits the original tail jump for the non-returning startup exit. */
extern void __exit(int status);
#pragma aux __exit aborts;

void _exit(int code)
{
    __int23_exit();
    __FPE_handler_exit();
    __exit(code);
}
