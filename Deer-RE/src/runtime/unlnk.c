extern int __set_errno_dos(unsigned);
/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_unlink(unsigned char, const char *);
#pragma aux dos_unlink = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [edx] value [eax] modify exact [eax];

int unlink(const char *path)
{
    int status = dos_unlink(0x41, path);
    if (status < 0)
        return __set_errno_dos((unsigned short)status);
    return 0;
}
