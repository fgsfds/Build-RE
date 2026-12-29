extern const char lot7p_no_floating_support[];
extern void lot7p_runtime_fatal(const char *, int);
#pragma aux lot7p_runtime_fatal aborts parm [eax] [edx] modify exact [eax edx]

/* Both floating I/O slots initially enter this nonreturning diagnostic. */
void lot7p_no_floating_point(void)
{
    lot7p_runtime_fatal(lot7p_no_floating_support, 1);
}
