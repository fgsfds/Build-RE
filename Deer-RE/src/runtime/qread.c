extern int __set_errno_dos(unsigned);
/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_read(unsigned char, int, void *, unsigned);
#pragma aux dos_read = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] [edx] [ecx] value [eax] modify exact [eax];

int __qread(int handle, void *buffer, unsigned count)
{
    int status = dos_read(0x3f, handle, buffer, count);
    if (status < 0)
        return __set_errno_dos((unsigned short)status);
    return status;
}
