/* The runtime installs real handlers as each service starts. */
typedef void ExitHook(void);
#pragma aux ExitHook modify exact [eax];
extern ExitHook null_int23_exit;
#pragma aux null_int23_exit "__null_int23_exit_";

ExitHook *atexit_hook = null_int23_exit;
ExitHook *int23_exit_hook = null_int23_exit;
ExitHook *fpe_exit_hook = null_int23_exit;
