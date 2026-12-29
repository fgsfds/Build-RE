/* Exit hooks adapted from Fate-RE. See README.md. */
#include "rtexit.h"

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

extern void terminate_process(int status);
#pragma aux terminate_process "_exit_" modify exact [eax];

void exit_wrapper(int code);
#pragma aux exit_wrapper "exit_";
void exit_wrapper(int code)
{
    __atexit();
    __int23_exit();
    terminate_process(code);
}

/* Watcom emits the original tail jump for the non-returning startup exit. */
extern void __exit(int status);
#pragma aux __exit aborts modify exact [eax edx];
void exit_after_runtime_hooks(int code);
#pragma aux exit_after_runtime_hooks "_exit_";
void exit_after_runtime_hooks(int code)
{
    __int23_exit();
    __FPE_handler_exit();
    __exit(code);
}
