unsigned long __clock(void);
#pragma aux __clock modify exact [eax]

unsigned long config_clock(void);
#pragma aux config_clock modify exact [eax]

unsigned long config_clock(void)
{
    return __clock();
}
