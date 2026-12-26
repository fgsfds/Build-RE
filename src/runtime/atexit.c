#include "rtexit.h"

#define EXIT_LIMIT 32

ExitHook *_ExitList[EXIT_LIMIT];
int _ExitCount;

void _Full_at_exit_rtn(void)
{
    int count = _ExitCount;

    /* Reject registrations made while unwinding the list in reverse. */
    _ExitCount = EXIT_LIMIT;
    while (count) {
        ExitHook *fn = _ExitList[--count];
        fn();
    }
}

extern ExitHook *hook_in_ebx(ExitHook *);
#pragma aux hook_in_ebx = parm nomemory [ebx] value [ebx] modify exact [];

int atexit(ExitHook *hook)
{
    hook = hook_in_ebx(hook);
    __atexit = _Full_at_exit_rtn;
    if (_ExitCount < EXIT_LIMIT) {
        _ExitList[_ExitCount++] = hook;
        return 0;
    }
    return -1;
}
