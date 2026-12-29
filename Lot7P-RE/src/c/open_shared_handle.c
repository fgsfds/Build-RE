/* Watcom stack ABI. Opening and reopening use the requested sharing bits.
   DOS returns the error in AX. Each service rotates carry into bit 31. */
#include "strglob.h"

typedef union { int value; unsigned short low; unsigned char bytes[4]; } DosResult;
typedef union { unsigned long word; unsigned char bytes[4]; } Mode;

extern unsigned lot7p_file_create_mask;
extern unsigned long lot7p_get_handle_flags(int);
extern void lot7p_set_handle_flags(int, unsigned long);
#pragma aux lot7p_set_handle_flags parm [eax] [edx] modify exact [eax edx]
extern int lot7p_is_terminal(int);
#pragma aux lot7p_is_terminal parm [eax] value [eax] modify exact [eax]
extern int *lot7p_errno_address(void);
extern int lot7p_set_dos_error(unsigned long);
#pragma aux lot7p_set_dos_error parm [eax] value [eax] modify exact [eax]
#pragma aux lot7p_errno_address value [eax] modify exact [eax]
#pragma aux lot7p_get_handle_flags parm [eax] value [eax] modify exact [eax]

extern unsigned created_in_eax(unsigned);
#pragma aux created_in_eax = parm [eax] value [eax] modify exact []
extern const char *path_in_edx(const char *);
#pragma aux path_in_edx = parm [edx] value [edx] modify exact []

int dos_open(unsigned char, const char *);
#pragma aux dos_open = "mov ah,3dh" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [al] [edx] value [eax] modify exact [eax edx]
int dos_close(unsigned short);
#pragma aux dos_close = "mov ah,3eh" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [bx] value [eax] modify exact [eax ebx]
/* The original attribute check passes BX = 0 and still tests BL after
   INT 21h. Preserve the resulting carry and the encoded errno path. */
int dos_access(const char *, unsigned short);
#pragma aux dos_access = "xor eax,eax" "mov ah,43h" "int 21h" \
    "jc short finish" "test bl,2" "jz short finish" "test cl,1" "jz short finish" \
    "mov al,0" "mov ah,6" "stc" "finish:" "rcl eax,1" "ror eax,1" \
    parm [edx] [bx] value [eax] modify exact [eax ebx ecx edx]
int dos_truncate(void *, unsigned short, unsigned);
#pragma aux dos_truncate = "mov ah,40h" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [edx] [bx] [ecx] value [eax] modify exact [eax ebx ecx edx]
int dos_create(const char *, unsigned);
#pragma aux dos_create = "mov ah,3ch" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [edx] [ecx] value [eax] modify exact [eax ecx edx]

int lot7p_open_shared_handle(const char *, unsigned, unsigned, unsigned);
#pragma aux lot7p_open_shared_handle parm caller [] value [eax] modify exact [eax]
int lot7p_open_shared_handle(const char *path, unsigned flags, unsigned sharing, unsigned requested)
{
    struct {
        DosResult status;
        Mode access;
        unsigned char empty;
    } f;
    int handle;
    Mode mode;
    unsigned long binary;
    unsigned attr;
    unsigned rights;
    const unsigned *cursor;

    while (*path == ' ')
        ++path;
    f.access.word = flags & 0x83;
    handle = -1;
    f.status.value = dos_open(f.access.bytes[0] | sharing, path);
    if (f.status.value >= 0)
        handle = f.status.low;
    /* Only writable, non-device handles go through the file checks. */
    if ((flags & 3) && handle != -1 && !lot7p_is_terminal(handle)) {
        f.status.value = dos_access(path, 0);
        if (f.status.value < 0) {
            dos_close(handle);
            handle = -1;
        } else {
            if (flags & 0x400) {
                dos_close(handle);
                *lot7p_errno_address() = 7;
                return -1;
            }
            /* A zero-length write truncates the file at its current position. */
            if (flags & 0x40) {
                f.status.value = dos_truncate(&f.empty, handle, 0);
                if (f.status.value < 0) {
                    dos_close(handle);
                    return lot7p_set_dos_error(f.status.low);
                }
            }
        }
    }
    /* This version attempts creation on any failed open with CREATE set. */
    if (handle == -1) {
        if (!(flags & 0x20))
            return lot7p_set_dos_error(f.status.low);
        cursor = &requested;
        ++cursor;
        rights = cursor[-1];
        if (!rights)
            rights = 0x180;
        /* The library toggles the creation mask before testing owner write. */
        rights ^= lot7p_file_create_mask;
        attr = 0;
        if (!(rights & 0x80))
            attr = 1;
        f.status.value = dos_create(path_in_edx(path), (unsigned char)attr);
        if (f.status.value < 0)
            return lot7p_set_dos_error(f.status.low);
        f.status.value = dos_close(created_in_eax(f.status.low));
        if (f.status.value < 0)
            return lot7p_set_dos_error(f.status.low);
        f.status.value = dos_open(f.access.bytes[0] | sharing, path);
        if (f.status.value < 0)
            return lot7p_set_dos_error(f.status.low);
        handle = f.status.low;
    }

    mode.word = lot7p_get_handle_flags(handle) & 0xffffff3cUL;
    if (lot7p_is_terminal(handle))
        mode.bytes[1] |= 0x20;
    f.access.bytes[0] &= 0x7f;
    if (f.access.word == 2)
        mode.bytes[0] |= 3;
    if (f.access.word == 0)
        mode.bytes[0] |= 1;
    if (f.access.word == 1)
        mode.bytes[0] |= 2;
    if (flags & 0x10)
        mode.bytes[0] |= 0x80;
    binary = mode.word | 0x40;
    if (flags & 0x300) {
        if (flags & 0x200)
            mode.word = binary;
    } else if (lot7p_default_stream_translation.value == 0x200) {
        mode.word = binary;
    }
    lot7p_set_handle_flags(handle, mode.word);
    return handle;
}
