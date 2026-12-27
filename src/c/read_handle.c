/* Keep the DOS error in AX and use bit 31 as the carry result. */
unsigned long lot7p_get_handle_flags(int);
#pragma aux lot7p_get_handle_flags parm [eax] value [eax] modify exact [eax edx esi]
int *lot7p_errno_address(void);
int lot7p_set_dos_error(unsigned long);

/* Preserve the destination and count through the descriptor lookup. */
extern unsigned char *target_in_edi(unsigned char *);
#pragma aux target_in_edi = parm [edi] value [edi] modify exact []
extern unsigned count_in_ecx(unsigned);
#pragma aux count_in_ecx = parm [ecx] value [ecx] modify exact []

int dos_read(unsigned short, void *, unsigned);
#pragma aux dos_read = "mov ah,3fh" "int 21h" "rcl eax,1" "ror eax,1" \
    parm [bx] [edx] [ecx] value [eax] modify exact [eax ebx edx ecx]

int lot7p_read_handle(int handle, void *destination, unsigned count)
{
    unsigned remaining;
    unsigned total;
    unsigned long flags;
    int status;
    unsigned char *buffer = target_in_edi(destination);
    unsigned char *in, *out, *end;
    unsigned copied;
    int received;

    count = count_in_ecx(count);
    flags = lot7p_get_handle_flags(handle);
    if (!flags) {
        *lot7p_errno_address() = 4;
        return -1;
    }
    if (!(flags & 1)) {
        *lot7p_errno_address() = 6;
        return -1;
    }
    if (flags & 0x40) {
        status = dos_read(handle, buffer, count);
        total = status;
        if (status < 0)
            return lot7p_set_dos_error((unsigned short)status);
    } else {
        /* Compact in place. Ctrl-Z ends this chunk without undoing DOS
           read-ahead. A terminal returns after a single service call. */
        total = 0;
        remaining = count;
        do {
            status = dos_read(handle, buffer, remaining);
            received = status;
            if (status < 0)
                return lot7p_set_dos_error((unsigned short)status);
            if (!received)
                break;
            in = buffer;
            out = buffer;
            copied = 0;
            end = buffer + received;
            for (; in < end; ++in) {
                if (*in == 0x1a)
                    break;
                if (*in != 13) {
                    *out++ = *in;
                    ++copied;
                }
            }
            total += copied;
            remaining -= copied;
            buffer += copied;
            if (flags & 0x2000)
                break;
        } while (remaining);
    }
    return total;
}
