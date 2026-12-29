/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern int __set_errno_dos(unsigned);

/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_read(unsigned char, int, void *, unsigned);
#pragma aux dos_read = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] [edx] [ecx] value [eax] modify exact [eax];

#ifndef RELEASE_EU
extern int saved_status(int);
#pragma aux saved_status = parm [edx] value [edx] modify exact [];
#endif

int __qread(int handle, void *buffer, unsigned count)
{
    int status = dos_read(0x3f, handle, buffer, count);
#ifdef RELEASE_EU
    if (status < 0)
        return __set_errno_dos((unsigned short)status);
    return status;
#else
    int saved = saved_status(status);
    if (status < 0)
        return __set_errno_dos((unsigned)status & 0xffff);
    return saved;
#endif
}
