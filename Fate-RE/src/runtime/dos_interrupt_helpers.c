#if !defined(FATE_DISABLE_ONLY) && !defined(FATE_ENABLE_ONLY)
/* Shared default target for the three DOS runtime exit hooks. */
#pragma aux null_int23_exit "__null_int23_exit_";
void null_int23_exit(void)
{
}
#endif

#ifndef FATE_ENABLE_ONLY
extern void _disable(void);
#pragma intrinsic(_disable)
#pragma aux disable_interrupts "_disable_";
void disable_interrupts(void)
{
    _disable();
}
#endif

#ifndef FATE_DISABLE_ONLY
/* Watcom's _enable intrinsic would also clear the direction flag. */
extern void _enable_body(void);
#pragma aux _enable_body = "sti" modify exact [];

void enable_interrupts(void);
#pragma aux enable_interrupts "_enable_";
void enable_interrupts(void)
{
    _enable_body();
}
#endif
