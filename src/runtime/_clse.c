extern void __SetIOMode(int, unsigned);
extern void __set_errno(int);
/* Rotate the DOS carry flag into bit 31, preserving the low error word. */
extern int dos_close(unsigned char, int);
#pragma aux dos_close = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] value [eax] modify exact [eax];

int __close(int handle)
{
    if (dos_close(0x3e, handle) >= 0) {
        __SetIOMode(handle, 0);
        return 0;
    }
    __set_errno(4); /* EBADF */
    return -1;
}
