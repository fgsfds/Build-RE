#ifndef EPB_RTWRITE_H
#define EPB_RTWRITE_H

typedef union {
    long result;
    unsigned short low;
} DosStatus;

extern int __set_errno_dos(unsigned);
extern void __set_errno(int);
#pragma aux __set_errno modify exact [eax];

extern void set_origin(unsigned char);
#pragma aux set_origin = parm [al] modify exact [];
extern int handle_in_ebx(int);
#pragma aux handle_in_ebx = parm [ebx] value [ebx] modify exact [];
extern void set_function(unsigned char);
#pragma aux set_function = parm [ah] modify exact [];
extern unsigned offset_in_edx(unsigned);
#pragma aux offset_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned long dos_seek(int, unsigned, unsigned);

/* Reconstruct the DOS DX:AX result. Carry has replaced the top bit of DX.
 * The shift makes room for AX in the low half of EDX. */
extern unsigned short low_ax(void);
#pragma aux low_ax = value [ax] modify exact [];
extern long position_with_low(unsigned short);
#pragma aux position_with_low = parm [dx] value [edx] modify exact [];

extern long dos_write(unsigned char, int, const void *, unsigned);

/* Handle append mode by seeking to the end before the first write.
 * Both Watcom entry points have their own copy of the seek path. */
#define SEEK_TO_END(descriptor, status)                                 \
    do {                                                                \
        unsigned offset;                                                \
        int handle;                                                     \
        set_origin(2);                                                  \
        handle = handle_in_ebx(descriptor);                             \
        offset = offset_in_edx(0);                                      \
        set_function(0x42);                                             \
        offset = offset_in_edx(offset);                                 \
        offset_in_edx(dos_seek(handle, offset, offset >> 16) << 16);    \
        (status).result = position_with_low(low_ax());                  \
    } while (0)

#endif
