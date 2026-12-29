/* Set binary translation for all descriptors. Only a device needs
   IOCTL 4400h/4401h to switch the underlying DOS driver into raw mode. */
unsigned long lot7p_get_handle_flags(int);
#pragma aux lot7p_get_handle_flags parm [eax] value [eax] modify exact [eax ecx]
void lot7p_set_handle_flags(int, unsigned long);
#pragma aux lot7p_set_handle_flags parm [eax] [edx] modify exact [eax edx]
int lot7p_set_dos_error(unsigned long);

int device_information(unsigned short);
#pragma aux device_information = "mov al,0" "mov ah,44h" "int 21h" "rcl edx,1" "ror edx,1" \
    parm [bx] value [edx] modify exact [eax ebx ecx edx]
int device_raw(unsigned short, unsigned char);
#pragma aux device_raw = "xor dh,dh" "mov al,1" "mov ah,44h" "int 21h" "rcl edx,1" "ror edx,1" \
    parm [bx] [dl] value [edx] modify exact [eax ebx ecx edx]

int lot7p_set_handle_raw_mode(int handle)
{
    union { int value; unsigned short low; unsigned char bytes[4]; } status;
    unsigned long flags;
    unsigned char bits;

    flags = lot7p_get_handle_flags(handle) | 0x40;
    lot7p_set_handle_flags(handle, flags);
    if (flags & 0x2000) {
        status.value = device_information(handle);
        if (status.value < 0)
            return lot7p_set_dos_error(status.low);
        bits = status.bytes[0];
        status.value = device_raw(handle, bits | 0x20);
        if (status.value < 0)
            return lot7p_set_dos_error(status.low);
    }
    return 0;
}
