// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"

extern volatile unsigned long lot7p_tick;

extern unsigned char *lot7p_allocate_dos_memory(long);
#pragma aux lot7p_allocate_dos_memory modify exact [eax]
extern int lot7p_print_formatted(const char *, ...);
#pragma aux lot7p_print_formatted parm caller [] modify exact [eax]
extern void *lot7p_copy_bytes(void *, const void *, unsigned);
#pragma aux lot7p_copy_bytes modify exact [eax edx ebx]
extern const char lot7p_no_conventional_memory[];
extern const unsigned char lot7p_serial_template[];
extern long lot7p_return_serial(unsigned long);
#pragma aux lot7p_return_serial aborts parm [ecx] modify exact []

long lot7p_prepare_serial_buffers(void)
{
    /* Keep the DOS linear address even on the original error path,
       where the diagnostic returns and the offsets still get installed. */
    unsigned long buffer;

    buffer = (unsigned long)lot7p_allocate_dos_memory(0x2180);
    if (!buffer)
        lot7p_print_formatted(lot7p_no_conventional_memory);

    lot7p_receive_buffer = (unsigned char *)(buffer + 0x180);
    lot7p_send_buffer = (unsigned char *)(buffer + 0x1180);
    lot7p_receive_head = (short *)buffer;
    lot7p_receive_tail = (short *)(buffer + 2);
    lot7p_send_head = (short *)(buffer + 4);
    lot7p_send_tail = (short *)(buffer + 6);
    lot7p_uart = (short *)(buffer + 8);
    lot7p_fifo_depth = (unsigned char *)(buffer + 10);
    lot7p_serial_status = (unsigned char *)(buffer + 11);
    lot7p_control_byte = (unsigned char *)(buffer + 12);
    lot7p_last_receive = (struct serial_time *)(buffer + 13);
    lot7p_serial_tick = (struct serial_time *)(buffer + 17);
    lot7p_serial_tick->ticks = lot7p_tick;
    lot7p_last_receive->ticks = lot7p_serial_tick->ticks;
    /* The handler begins at 0x15, after the state prefix. Copying the
       template also overwrites the two ticks initialized above. */
    lot7p_copy_bytes((void *)buffer, lot7p_serial_template, 0x180);
    return lot7p_return_serial(buffer);
}
