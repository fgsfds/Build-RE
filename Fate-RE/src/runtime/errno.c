#ifdef FATE_CRT_MEMBER
#pragma aux set_permission_denied "__set_EDOM_";
#pragma aux set_bad_address "__set_ERANGE_";
#pragma aux bad_file_descriptor "__set_EINVAL_";
#pragma aux set_runtime_error "__set_doserrno_";
#pragma aux call_stream_hook "__FPE_exception_";
#pragma aux stream_hook "___FPE_handler";
#endif

extern int *__get_errno_ptr(void);
#pragma aux __get_errno_ptr modify exact [eax];
extern unsigned *__get_doserrno_ptr(void);
#pragma aux __get_doserrno_ptr modify exact [eax];
extern void set_errno(int);
#ifdef FATE_CRT_MEMBER
#pragma aux set_errno "__set_errno_" modify exact [eax];
#else
#pragma aux set_errno modify exact [eax];
#endif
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
