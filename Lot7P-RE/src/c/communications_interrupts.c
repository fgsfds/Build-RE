// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"
#include "ipxbuf.h"

extern volatile unsigned long lot7p_tick;
extern long lot7p_receive_length, lot7p_receive_copy_index;
extern long lot7p_uart_reason, lot7p_transmit_budget;
extern unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]
extern void serial_out(unsigned, unsigned);
#pragma aux serial_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned serial_in(unsigned);
#pragma aux serial_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]

/* Register constraints retain Watcom's argument evaluation order for port I/O. */
extern short port(short);
#pragma aux port = parm [ax] value [ax] modify exact []
extern int data_port(int, unsigned char);
#pragma aux data_port = parm [edx] [bl] value [edx] modify exact []
extern void lot7p_interrupt_return(void);
#pragma aux lot7p_interrupt_return aborts modify exact []
extern unsigned char pending(unsigned char);
#pragma aux pending = parm [dl] value [dl] modify exact []
extern int send_position(int);
#pragma aux send_position = parm [edx] value [edx] modify exact []
extern int rx_position(int);
#pragma aux rx_position = parm [edx] value [edx] modify exact []
extern int check_index(int);
#pragma aux check_index = parm [eax] value [eax] modify exact []

#define LENGTH lot7p_receive_length
#define INDEX lot7p_receive_copy_index
#define RECEIVE lot7p_receive_buffer
#define TAIL (*lot7p_receive_tail)
#define HEAD (*lot7p_send_head)
#define UART (*lot7p_uart)
#define BUDGET lot7p_transmit_budget
#define REASON lot7p_uart_reason

void __interrupt lot7p_ipx_receive_interrupt(void)
{
    lot7p_last_receive->ticks = lot7p_tick;
    LENGTH = ((short)lot7p_receive_header[2] << 8) + (short)lot7p_receive_header[3] - 30;
    RECEIVE[(unsigned)TAIL & 4095U] = LENGTH & 255;
    RECEIVE[(TAIL + 1) & 4095] = (LENGTH >> 8) & 255;
    for (INDEX = 0; INDEX < LENGTH; ++INDEX)
        RECEIVE[(TAIL + INDEX + 2) & 4095] = lot7p_receive_payload[INDEX];
    TAIL = (TAIL + LENGTH + 2) & 4095;
    /* Both interrupts use the register restore and IRETD at the serial exit. */
    lot7p_interrupt_return();
}

void __interrupt lot7p_serial_handler(void)
{
    do {
        REASON = serial_in(UART + 2) & 7;
        if (REASON == 2) {
            BUDGET = *lot7p_fifo_depth;
            while (BUDGET > 0) {
                --BUDGET;
                if (*lot7p_serial_status > 0) {
                    if (*lot7p_serial_status == 2)
                        serial_out(port(UART), 0x81);
                    if (*lot7p_serial_status == 1) {
                        unsigned char control = *lot7p_control_byte;
                        int uart = port(UART);
                        serial_out(data_port(uart, control), control);
                    }
                    {
                        volatile unsigned char *status = lot7p_serial_status;
                        *status = pending(*status) - 1;
                    }
                    continue;
                }
                if (HEAD == *lot7p_send_tail)
                    break;
                serial_out(port(UART), lot7p_send_buffer[send_position(HEAD)]);
                HEAD = (HEAD + 1) & 4095;
            }
        } else if (REASON == 4) {
            do {
                RECEIVE[rx_position(TAIL)] = serial_in(port(UART));
                if (RECEIVE[check_index(TAIL)] == 0x7e)
                    lot7p_last_receive->ticks = lot7p_serial_tick->ticks;
                TAIL = (TAIL + 1) & 4095;
            } while (*lot7p_fifo_depth == 16 && (lot7p_read_port_byte(UART + 5) & 1) > 0);
        }
    } while (!(REASON & 1));
    serial_out(0x20, 0x20);
}
