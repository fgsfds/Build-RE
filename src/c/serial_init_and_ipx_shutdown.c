// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"

extern int lot7p_serial_irq;
extern long lot7p_com, lot7p_baud, lot7p_serial_state, lot7p_receive_state;
extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void lot7p_install_serial_vectors(void);

/* Preserve AX for the drain read and EAX for the two port pointers. */
extern volatile short *uart_base(volatile short *);
#pragma aux uart_base = parm [eax] value [eax] modify exact []
extern short *bios_port(short *);
#pragma aux bios_port = parm [eax] value [eax] modify exact []
extern short port(short);
#pragma aux port = parm [ax] value [ax] modify exact []

extern void serial_out(unsigned, unsigned);
#pragma aux serial_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned serial_in(unsigned);
#pragma aux serial_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]

typedef void __far *vector_address;
extern vector_address lot7p_ipx_timer;
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]
extern void close_socket(unsigned, unsigned, unsigned, unsigned);
#pragma aux close_socket = "int 7ah" parm [eax] [ebx] [ecx] [edx] modify exact [eax ebx ecx edx]

int lot7p_initialize_serial(void)
{
    int divisor, pending;

    if (lot7p_com < 1 || lot7p_com > 4)
        return -1;
    lot7p_serial_irq = (lot7p_com & 1) + 11;
    lot7p_install_serial_vectors();
    *lot7p_receive_head = 0;
    *lot7p_receive_tail = 0;
    *lot7p_send_head = 0;
    *lot7p_send_tail = 0;
    /* COM1 through COM4 are words in the BIOS data area. */
    *lot7p_uart = *bios_port((short *)(0x400 + ((lot7p_com - 1) << 1)));
    if (!*lot7p_uart || lot7p_baud <= 0 || lot7p_baud > 115200)
        return -1;

    /* Set the baud divisor, 8N1 framing and FIFO depth. */
    lot7p_disable_interrupts();
    serial_out(*lot7p_uart + 3, 0x80);
    divisor = 115200 / lot7p_baud;
    serial_out(*lot7p_uart, divisor & 255);
    serial_out(*lot7p_uart + 1, divisor >> 8);
    serial_out(*lot7p_uart + 3, 3);
    serial_out(*lot7p_uart + 2, 0x87);
    if ((serial_in(*lot7p_uart + 2) & 0xf8) == 0xc0)
        *lot7p_fifo_depth = 16;
    else {
        *lot7p_fifo_depth = 1;
        serial_out(*lot7p_uart + 2, 0);
    }
    pending = *lot7p_fifo_depth;
    for (;;) {
        if ((int)(serial_in(*lot7p_uart + 5) & 1) <= 0 || pending <= 0)
            break;
        serial_in(port(*uart_base(lot7p_uart)));
        --pending;
    }
    serial_out(*lot7p_uart + 4, 11);
    serial_out(*lot7p_uart + 1, 0);

    /* Unmask the interrupt and drain pending UART status. */
    pending = 255 - (1 << (lot7p_serial_irq & 7));
    serial_out(0x21, serial_in(0x21) & pending);
    serial_in(*lot7p_uart + 6);
    serial_in(*lot7p_uart + 5);
    serial_in(*uart_base(lot7p_uart));
    serial_in(*lot7p_uart + 2);
    serial_out(*lot7p_uart + 1, 3);
    serial_out(0x20, 0x20);
    *lot7p_serial_status = 0;
    lot7p_serial_state = 0;
    lot7p_receive_state = 0;
    lot7p_enable_interrupts();
    return 0;
}

void lot7p_shutdown_ipx(void)
{
    close_socket(0, 1, 0, 0x4949);
    lot7p_disable_interrupts();
    lot7p_runtime_set_interrupt_vector(0x1c, lot7p_ipx_timer);
    lot7p_enable_interrupts();
}
