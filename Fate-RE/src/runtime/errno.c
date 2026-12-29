extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
extern unsigned *__get_doserrno_ptr(void);
#pragma aux __get_doserrno_ptr modify exact [eax];
extern void set_errno(int);
#pragma aux set_errno modify exact [eax];
/* Keep these entries around set_errno so Watcom shares its body. */
void set_permission_denied(void)
{
    set_errno(13);
}

void set_errno(int value)
{
    *__get_errno_ptr() = value;
}

void set_bad_address(void)
{
    set_errno(14);
}

int bad_file_descriptor(void)
{
    set_errno(9);
    return -1;
}

void set_runtime_error(int value)
{
    *__get_doserrno_ptr() = value;
}

extern int (*stream_hook)(void);
int call_stream_hook(void)
{
    return stream_hook();
}
