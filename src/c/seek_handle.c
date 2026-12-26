/* Pass CX:DX to DOS 42h and return DX:AX with the carry flag in bit 31.
   The two load-form MOV encodings match the register direction of this library. */
int lot7p_set_dos_error(unsigned long);
long dos_seek(unsigned short, unsigned long, int);
#pragma aux dos_seek = "mov al,cl" "mov ah,42h" 0x8b 0xca "shr ecx,16" "int 21h" "rcl dx,1" "ror dx,1" "shl edx,16" 0x66 0x8b 0xd0 \
    parm [bx] [edx] [ecx] value [edx] modify exact [eax ebx ecx edx]

unsigned long lot7p_seek_handle(int handle, unsigned long offset, int origin)
{
    long position = dos_seek(handle, offset, origin);
    if (position < 0) {
        lot7p_set_dos_error((unsigned short)position);
        return -1UL;
    }
    return position;
}
