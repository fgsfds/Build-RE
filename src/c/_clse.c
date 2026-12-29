/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern void __SetIOMode(int, unsigned);
extern void __set_errno(int);

/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_close(unsigned char, int);
#pragma aux dos_close = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] value [eax] modify exact [eax];

#ifndef RELEASE_EU
/* The PowerSlave caller preserves the handle in EDX across INT 21h. */
extern int saved_handle(int);
#pragma aux saved_handle = parm [edx] value [edx] modify exact [];
#endif

int __close(int handle)
{
    if (dos_close(0x3e, handle) >= 0) {
#ifdef RELEASE_EU
        __SetIOMode(handle, 0);
#else
        __SetIOMode(saved_handle(handle), 0);
#endif
        return 0;
    }
    __set_errno(4); /* EBADF */
    return -1;
}
