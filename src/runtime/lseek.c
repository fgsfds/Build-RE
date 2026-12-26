/* Adapted from Fate-RE for Deer's CLIB3R. See README.md. */
extern unsigned kind_in_al(unsigned char);
#pragma aux kind_in_al = parm [al] value [eax] modify exact [];
extern long status_in_edx(long);
#pragma aux status_in_edx = parm [edx] value [edx] modify exact [];
extern long set_dos_errno(unsigned);
#pragma aux set_dos_errno "__set_errno_dos_" modify exact [eax];
extern int handle_in_ebx(int);
#pragma aux handle_in_ebx = parm [ebx] value [ebx] modify exact [];
extern long *position_in_edi(long *);
#pragma aux position_in_edi = parm [edi] value [edi] modify exact [];
extern unsigned seek_service(unsigned);
#pragma aux seek_service = "mov ah,42h" parm [eax] value [eax] modify exact [ecx];
/* DOS returns the position in DX:AX and reports failure in carry. */
extern long dos_seek(unsigned, int, unsigned, unsigned, long *);
#pragma aux dos_seek = "int 21h" "mov ss:[edi],ax" "mov ss:[edi+2],dx" "rcl eax,1" "ror eax,1" parm [eax] [ebx] [ecx] [edx] [edi] value [eax] modify exact [eax ebx edx];

long lseek(int, long, int);
#pragma aux lseek modify exact [eax edx ebx];

long lseek(int handle, long offset, int origin)
{
    long position;
    long status;
    long *result;
    unsigned high;

    result = position_in_edi(&position);
    origin = kind_in_al((unsigned char)origin);
    handle = handle_in_ebx(handle);
    origin = seek_service(origin);
    /* DOS accepts the offset in CX:DX. */
    high = (unsigned)offset;
    high >>= 16;
    status = dos_seek(origin, handle, high, offset, result);
    if (status < 0) {
        set_dos_errno((unsigned short)status_in_edx(status));
        return -1;
    }
    return position;
}
