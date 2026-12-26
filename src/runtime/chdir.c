extern int __set_errno_dos(unsigned);
/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_chdir(unsigned char, const char *);
#pragma aux dos_chdir = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [edx] value [eax] modify exact [eax];

int chdir(const char *path)
{
    int status = dos_chdir(0x3b, path);
    if (status < 0)
        return __set_errno_dos((unsigned short)status);
    return 0;
}
