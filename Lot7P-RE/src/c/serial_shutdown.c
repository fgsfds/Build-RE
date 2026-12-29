// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"

/* Empty helpers keep the 16-bit cursor and UART operands in their
   original registers. The volatile pointers are reread as the IRQ drains. */
extern short port(short);
#pragma aux port = parm [ax] value [ax] modify exact []
extern int lot7p_serial_irq;
extern volatile unsigned char lot7p_serial_stop;
extern unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]
extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void lot7p_restore_serial_vectors(void);
extern void serial_out(unsigned, unsigned);
#pragma aux serial_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned serial_in(unsigned);
#pragma aux serial_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]

extern unsigned char status_byte(unsigned char);
#pragma aux status_byte = parm [bl] value [bl] modify exact []
extern int out_index(int);
#pragma aux out_index = parm [ebx] value [ebx] modify exact []
extern volatile unsigned char *data_address(volatile unsigned char *);
#pragma aux data_address = parm [eax] value [eax] modify exact []
extern short cursor_word(short);
#pragma aux cursor_word = parm [bx] value [bx] modify exact []
extern int control_port(int, unsigned char);
#pragma aux control_port = parm [edx] [bl] value [edx] modify exact []
extern volatile short *read_head(volatile short *);
#pragma aux read_head = parm [ebx] value [ebx] modify exact []
extern volatile short *cursor_address(volatile short *);
#pragma aux cursor_address = parm [eax] value [eax] modify exact []

void lot7p_shutdown_serial(void)
{
    unsigned mask;

    for (;;) {
        volatile short *out = read_head(lot7p_send_head);
        volatile short *end = lot7p_send_tail;
        if (cursor_word(*out) == *end || lot7p_serial_stop)
            break;
        if ((lot7p_read_port_byte(*lot7p_uart + 5) & 0x40) > 0) {
            if (*lot7p_serial_status > 0) {
                if (*lot7p_serial_status == 2)
                    serial_out(port(*lot7p_uart), 0x81);
                if (*lot7p_serial_status == 1) {
                    unsigned char control = *lot7p_control_byte;
                    int uart = port(*lot7p_uart);
                    serial_out(control_port(uart, control), control);
                }
                {
                    volatile unsigned char *p = lot7p_serial_status;
                    *p = status_byte(*p) - 1;
                }
            } else {
                serial_out(port(*lot7p_uart),
                           *data_address(lot7p_send_buffer + out_index(*cursor_address(lot7p_send_head))));
                {
                    volatile short *head = lot7p_send_head;
                    *head = (cursor_word(*head) + 1) & 4095;
                }
            }
        }
    }
    lot7p_disable_interrupts();
    /* Mask the IRQ before disabling the UART and restoring its vectors. */
    mask = 1U << (lot7p_serial_irq & 7);
    serial_out(0x21, serial_in(0x21) | mask);
    serial_out(*lot7p_uart + 1, 0);
    serial_out(*lot7p_uart + 4, 0);
    lot7p_enable_interrupts();
    lot7p_restore_serial_vectors();
}
