/* DOS 3Fh returns the count or a flagged error. Only AX is the DOS error code. */
int lot7p_set_dos_error(unsigned long);
int dos_read(unsigned short, void *, unsigned long);
#pragma aux dos_read = "mov ah,3fh" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [bx] [edx] [ecx] value [eax] modify exact [eax ebx]

unsigned long lot7p_read_stream_handle(int handle, void *buffer, unsigned long count)
{
    int result = dos_read(handle, buffer, count);
    if (result < 0) return lot7p_set_dos_error((unsigned short)result);
    return result;
}
