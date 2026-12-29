int errno;
unsigned _doserrno;

int *__get_errno_ptr(void)
{
    return &errno;
}

unsigned *__get_doserrno_ptr(void)
{
    return &_doserrno;
}
