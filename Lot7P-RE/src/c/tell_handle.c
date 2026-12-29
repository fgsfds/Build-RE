/* Seek by zero from the current position. The XOR and add preserve the runtime's
   treatment of the upper two bits of the result. */
int lot7p_set_dos_error(unsigned long);
long dos_tell(unsigned short, unsigned long, unsigned char);
#pragma aux dos_tell = "mov ah,42h" 0x8b 0xca "shr ecx,16" "int 21h" "rcl dx,1" "ror dx,1" "shl edx,16" 0x66 0x8b 0xd0 \
    parm [bx] [edx] [al] value [edx] modify exact [eax ebx ecx edx]

unsigned long lot7p_tell_handle(int handle)
{
    long position = dos_tell(handle, 0, 1);
    if (position < 0) {
        lot7p_set_dos_error((unsigned short)position);
        return -1UL;
    }
    return (position ^ 0xc0000000UL) + 0x40000000UL;
}
