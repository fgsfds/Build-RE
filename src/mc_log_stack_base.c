#include "MCRUN.H"

extern uint32 mc_stack_base_count;
extern const char mc_stack_base_format[];
extern void main(int, char **);
extern int __cdecl mc_log_printf(const char *, ...);

void mc_log_stack_base(void);
#pragma aux mc_log_stack_base modify exact [eax ecx edx]

void mc_log_stack_base(void)
{
    /* MCMAP reads the %Fp argument as CS and the offset of main. */
    if (++mc_stack_base_count == 1)
        mc_log_printf(mc_stack_base_format, (const void __far *)main);
}
