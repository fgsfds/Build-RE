/* The zero subfunction uses MOV AL,0. A C zero generates XOR AL,AL. */
extern unsigned char query_code(int descriptor);
#pragma aux query_code = "mov al,0" parm [eax] value [al] modify exact [];

/* DOS ioctl 4400h returns the device flags in DX. */
extern int dos_device_flags(unsigned char service, unsigned char query, int descriptor);
#pragma aux dos_device_flags = "int 21h" "rcl edx,1" "ror edx,1" parm [ah] [al] [ebx] value [edx] modify exact [eax ecx edx];
int isatty(int);
#pragma aux isatty parm routine [eax] modify exact [eax];
int isatty(int descriptor)
{
    return (dos_device_flags(0x44, query_code(descriptor), descriptor) & 0x80) != 0;
}
