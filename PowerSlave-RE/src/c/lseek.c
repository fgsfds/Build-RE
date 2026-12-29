/* Watcom DOS runtime adapted from Deer-RE 1a00edd and its Fate-RE sources.
 * See docs/C-RESTORATION-PROGRESS.md for release differences. */
extern unsigned service_in_eax(unsigned);
#pragma aux service_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned offset_in_ecx(unsigned);
#pragma aux offset_in_ecx = parm [ecx] value [ecx] modify exact [];
#ifdef RELEASE_EU
extern long status_in_edx(long);
#pragma aux status_in_edx = parm [edx] value [edx] modify exact [];
#endif
extern int __set_errno_dos(unsigned);
#pragma aux __set_errno_dos modify exact [eax];
extern int handle_in_ebx(int);
#pragma aux handle_in_ebx = parm [ebx] value [ebx] modify exact [];
extern long *position_in_edi(long *);
#pragma aux position_in_edi = parm [edi] value [edi] modify exact [];

typedef union { unsigned word; unsigned char bytes[4]; } SeekRequest;

/* DOS returns the position in DX:AX and reports failure in carry. */
extern long dos_seek(unsigned, int, unsigned, unsigned, long *);
#pragma aux dos_seek = "int 21h" "mov ss:[edi],ax" "mov ss:[edi+2],dx" "rcl eax,1" "ror eax,1" \
    parm [eax] [ebx] [ecx] [edx] [edi] value [eax] modify exact [eax ebx edx];

long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];

/* Watcom folds the two exported names at the same address. */
long _lseek(int, long, int);
#pragma aux _lseek modify exact [eax edx ebx];

long _lseek(int handle, long offset, int origin)
{
    return lseek(handle, offset, origin);
}

long lseek(int handle, long offset, int origin)
{
    long position;
    long status;
    long *result;
    unsigned high;
    SeekRequest request;

    /* DOS takes the origin in AL, function in AH and offset in CX:DX.
     * Exhumed writes AL while the original handle still occupies EAX. */
#ifdef RELEASE_EU
    request.word = service_in_eax(handle);
    request.bytes[0] = (unsigned char)origin;
#else
    request.word = service_in_eax(origin);
#endif
    result = position_in_edi(&position);
    handle = handle_in_ebx(handle);
    request.bytes[1] = 0x42;
    request.word = service_in_eax(request.word);
    high = offset_in_ecx((unsigned)offset);
    high >>= 16;
    status = dos_seek(request.word, handle, high, offset, result);
    if (status < 0) {
#ifdef RELEASE_EU
        __set_errno_dos((unsigned short)status_in_edx(status));
#else
        __set_errno_dos((unsigned)status & 0xffff);
#endif
        return -1;
    }
    return position;
}
