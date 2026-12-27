/* The normal exit path falls through to the independent low-level exit
   entry. Each stage invokes the break hook and preserves the status. */
typedef void ExitHook(void);
#pragma aux ExitHook modify exact [eax]
extern ExitHook *lot7p_exit_hook;
extern ExitHook *lot7p_break_exit;
extern ExitHook *lot7p_fpu_exit;
extern void lot7p_terminate_process(int);
#pragma aux lot7p_terminate_process parm [eax] modify exact [eax edx]

#pragma aux lot7p_exit_after_hooks aborts modify exact [eax edx]
void lot7p_exit_after_hooks(int);
#pragma aux lot7p_exit modify exact [eax edx]
void lot7p_exit(int status)
{
    lot7p_exit_hook();
    lot7p_break_exit();
    lot7p_exit_after_hooks(status);
}

void lot7p_exit_after_hooks(int status)
{
    lot7p_break_exit();
    lot7p_fpu_exit();
    lot7p_terminate_process(status);
}
