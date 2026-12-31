#ifdef FATE_CRT_MEMBER
#pragma aux close_descriptor "__close_";
#endif

#include "dosmode.h"

extern int keep_descriptor_index(int);
#pragma aux keep_descriptor_index = parm [edx] value [edx] modify exact [];

/* DOS close reports failure in carry. Move it to the sign bit. */
extern int dos_close_descriptor(unsigned char service, int descriptor);
#pragma aux dos_close_descriptor = "int 21h" "rcl eax,1" "ror eax,1" parm [ah] [ebx] value [eax] modify exact [eax];
extern void reset_descriptor_mode(DescriptorMode, int);
#ifdef FATE_CRT_MEMBER
#pragma aux reset_descriptor_mode "__SetIOMode_" parm [edx] [eax] modify exact [eax edx];
#else
#pragma aux reset_descriptor_mode "set_io_mode_" parm [edx] [eax] modify exact [eax edx];
#endif
extern void set_errno(int);
#ifdef FATE_CRT_MEMBER
#pragma aux set_errno "__set_errno_" modify exact [eax];
#else
#pragma aux set_errno modify exact [eax];
#endif

int close_descriptor(int descriptor)
{
    int saved = keep_descriptor_index(descriptor);
    DescriptorMode mode;
    if (dos_close_descriptor(0x3e, descriptor) >= 0) {
        mode.value = 0;
        reset_descriptor_mode(mode, keep_descriptor_index(saved));
        return 0;
    }
    set_errno(4);
    return -1;
}
