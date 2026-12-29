#ifndef LOT7P_DOSWRITE_H
#define LOT7P_DOSWRITE_H

/* DOS 42h returns DX:AX and DOS 40h returns EAX. Move the carry into
   bit 31 before interpreting the low word as an error. The two MOVs use
   this library's load-form encoding, like seek_handle.c. */
int lot7p_set_dos_error(unsigned long);
int *lot7p_errno_address(void);
unsigned long lot7p_get_handle_flags(int);

long dos_seek(unsigned short, unsigned long, unsigned char);
#pragma aux dos_seek = "mov ah,42h" 0x8b 0xca "shr ecx,16" "int 21h" "rcl dx,1" "ror dx,1" "shl edx,16" 0x66 0x8b 0xd0 \
    parm [bx] [edx] [al] value [edx] modify exact [eax ebx ecx edx]

int dos_write(unsigned short, const void *, unsigned);
#pragma aux dos_write = "mov ah,40h" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [bx] [edx] [ecx] value [eax] modify exact [eax ebx edx ecx]

#endif
