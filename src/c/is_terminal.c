/* Test bit 7 of DL from DOS IOCTL 4400h. Carry is folded into the high bit. */
unsigned device_information(unsigned short);
#pragma aux device_information = "mov al,0" "mov ah,44h" "int 21h" "rcl edx,1" "ror edx,1" \
    parm [bx] value [edx] modify exact [eax ebx ecx edx]

int lot7p_is_terminal(int handle)
{
    return (device_information(handle) & 0x80) != 0;
}
