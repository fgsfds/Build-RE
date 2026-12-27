/* Watcom DOS runtime adapted from Deer-RE 3ce42f6. See docs/C-RESTORATION-PROGRESS.md. */
/* Watcom DOS error numbers. The compiler shares the errno store. */
enum { EINVAL = 9, EDOM = 13, ERANGE = 14 };

extern int *__get_errno_ptr(void);
extern unsigned *__get_doserrno_ptr(void);
void __set_errno(int);

void __set_EDOM(void)
{
    __set_errno(EDOM);
}

void __set_errno(int value)
{
    *__get_errno_ptr() = value;
}

void __set_ERANGE(void)
{
    __set_errno(ERANGE);
}

int __set_EINVAL(void)
{
    __set_errno(EINVAL);
    return -1;
}

void __set_doserrno(unsigned value)
{
    *__get_doserrno_ptr() = value;
}

#ifndef RELEASE_EU
/* The emulator passes the exception number in EAX. */
extern void (*_FPE_handler)(int);

void __FPE_exception(int code)
{
    _FPE_handler(code);
}
#endif
