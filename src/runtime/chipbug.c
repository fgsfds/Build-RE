extern unsigned char _real87;
extern unsigned char __chipbug;

/* On affected Pentiums the rounded quotient leaves a large residual. */
void verify_pentium_fdiv_bug(void)
{
    volatile double a = 4195835.0;
    volatile double b = 3145727.0;

    if ((int)_real87 >= 3 && a - (a / b) * b > 1.0e-8)
        __chipbug |= 1;
}

/* Watcom's anonymous priority-3 initializer lives in XI. */
struct InitEntry { unsigned char kind, priority; void (*callback)(void); };
#pragma data_seg("XI")
#pragma aux check_division "___anon42";
static struct InitEntry check_division = {0, 3, verify_pentium_fdiv_bug};
#pragma data_seg()
