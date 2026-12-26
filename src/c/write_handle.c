/* Text-mode buffering follows the Watcom descriptor writer also seen
   in Deer-RE and Fate-RE. Lot7P checks for 48 spare stack bytes and
   stores errno directly. The frame must survive the dynamic buffer. */
#include "doswrite.h"

unsigned count_in_esi(unsigned);
#pragma aux count_in_esi = parm [esi] value [esi] modify exact []
unsigned last_count(unsigned);
#pragma aux last_count = parm [edx] value [edx] modify exact []
#pragma aux lot7p_get_handle_flags parm [eax] value [eax] modify exact [eax ebx ecx edx esi edi]

unsigned lot7p_available_stack_bytes(void);
void lot7p_stack_overflow(void);
/* Allocate only after the stack check. LEAVE releases this buffer. */
void *reserve(unsigned);
#pragma aux reserve = "sub esp,eax" "mov eax,esp" parm [eax] value [eax] modify exact [esp eax]

/* A partial write counts bytes through the last complete flush plus
   the DOS count for the current chunk, including any inserted CR. */
#define FLUSH() do { \
    f.status = dos_write(handle, f.chunk, capacity); \
    used = f.status; \
    if (f.status < 0) return lot7p_set_dos_error((unsigned short)f.status); \
    if (used != capacity) { \
        *lot7p_errno_address() = 12; \
        return f.done + used; \
    } \
    f.done = f.i; \
    used = 0; \
} while (0)

int lot7p_write_handle(int handle, const void *buffer, unsigned count)
{
    struct {
        long status;
        unsigned long flags;
        unsigned char *chunk;
        const unsigned char *cursor;
        unsigned done, i;
    } f;
    unsigned available, capacity, used, written;

    f.flags = lot7p_get_handle_flags(handle);
    if (!f.flags) {
        *lot7p_errno_address() = 4;
        return -1;
    }
    if (!(f.flags & 2)) {
        *lot7p_errno_address() = 6;
        return -1;
    }
    if (f.flags & 0x80) {
        f.status = dos_seek(handle, 0, 2);
        if (f.status < 0)
            return lot7p_set_dos_error((unsigned short)f.status);
    }
    if (f.flags & 0x40) {
        f.status = dos_write(handle, buffer, count);
        written = count_in_esi(f.status);
        if (f.status < 0)
            return lot7p_set_dos_error((unsigned short)f.status);
        if (written != count) {
            *lot7p_errno_address() = 12;
            count = written;
        }
    } else {
        available = lot7p_available_stack_bytes();
        if (available < 176)
            lot7p_stack_overflow();
        capacity = 512;
        if (available < 560)
            capacity = 128;
        f.chunk = reserve(capacity);
        f.i = 0;
        f.done = 0;
        f.cursor = buffer;
        used = 0;
        while (f.i < count) {
            if (*f.cursor == '\n') {
                f.chunk[used++] = '\r';
                if (used == capacity)
                    FLUSH();
            }
            f.chunk[used++] = *f.cursor++;
            ++f.i;
            if (used == capacity)
                FLUSH();
        }
        if (used) {
            f.status = dos_write(handle, f.chunk, used);
            written = last_count(f.status);
            if (f.status < 0)
                return lot7p_set_dos_error((unsigned short)f.status);
            if (written != used) {
                *lot7p_errno_address() = 12;
                return f.done + written;
            }
        }
    }
    return count;
}
