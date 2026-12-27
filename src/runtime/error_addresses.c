/* Watcom allocates the DOS error before errno in this module. */
#pragma aux last_dos_error "__doserrno";
int errno;
unsigned last_dos_error;

int *__get_errno_ptr(void)
{
    return &errno;
}

unsigned *__get_doserrno_ptr(void)
{
    return &last_dos_error;
}
