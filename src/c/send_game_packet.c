// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"
#include "ipxbuf.h"

extern int data_port(int, unsigned char);
#pragma aux data_port = parm [edx] [bl] value [edx] modify exact []
extern short port(short);
#pragma aux port = parm [ax] value [ax] modify exact []

extern unsigned char lot7p_network_mode;
extern short lot7p_local_node;
extern long lot7p_packet_sequence, lot7p_packet_offsets[64];
extern int lot7p_queue_serial_byte(unsigned char);
#pragma aux lot7p_queue_serial_byte modify exact [eax]
extern int lot7p_packet_checksum(const unsigned char *, short);
#pragma aux lot7p_packet_checksum modify exact [eax edx]
extern void lot7p_send_ipx(short, short);
#pragma aux lot7p_send_ipx modify exact [eax edx]
extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]
extern void serial_out(unsigned, unsigned);
#pragma aux serial_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]

extern const unsigned char *message_byte(const unsigned char *);
#pragma aux message_byte = parm [eax] value [eax] modify exact []
extern unsigned history_offset(unsigned);
#pragma aux history_offset = parm [eax] value [eax] modify exact []
extern unsigned char header_size(unsigned char);
#pragma aux header_size = parm [al] value [al] modify exact []
extern int ring_cursor(int);
#pragma aux ring_cursor = parm [eax] value [eax] modify exact []
extern unsigned char *payload_address(unsigned char *);
#pragma aux payload_address = parm [edx] value [edx] modify exact []

void lot7p_send_game_packet(short peer, unsigned char *message, short length)
{
    long i;

    if (lot7p_network_mode <= 0)
        return;
    if (message[0] == 253 || message[0] == 254)
        lot7p_packet_sequence = 0;
    if (lot7p_network_mode < 5) {
        /* Record the starting cursor for a retransmission. The original
           uses a byte displacement into the 64-entry history. */
        *(long *)((unsigned char *)&lot7p_packet_offsets +
                  history_offset(lot7p_packet_sequence * sizeof(long))) = *lot7p_send_tail;
        lot7p_queue_serial_byte(header_size(length & 3) + (lot7p_packet_sequence << 2));
        for (i = 0; i < length; ++i)
            lot7p_queue_serial_byte(*message_byte(message + i));
        /* Send low byte first, then the unescaped frame delimiter. */
        i = lot7p_packet_checksum(message, length);
        lot7p_queue_serial_byte((unsigned char)i);
        lot7p_queue_serial_byte((unsigned char)(i >> 8));
        lot7p_send_buffer[*lot7p_send_tail] = 0x7e;
        *lot7p_send_tail = (*lot7p_send_tail + 1) & 4095;
        lot7p_disable_interrupts();
        if ((lot7p_read_port_byte(*lot7p_uart + 5) & 0x40) > 0 && *lot7p_send_head != *lot7p_send_tail) {
            unsigned char data = lot7p_send_buffer[ring_cursor(*lot7p_send_head)];
            int uart = port(*lot7p_uart);
            serial_out(data_port(uart, data), data);
            *lot7p_send_head = (*lot7p_send_head + 1) & 4095;
        }
        lot7p_enable_interrupts();
    } else if (lot7p_network_mode >= 5) {
        /* The IPX payload starts with the sender and sequence number. */
        i = 0x40000;
        for (; lot7p_send_descriptor[8]; ) {
            --i;
            if (i <= 0)
                break;
        }
        lot7p_send_payload[0] = lot7p_local_node;
        lot7p_send_payload[1] = lot7p_packet_sequence;
        for (i = 0; i < length; ++i)
            payload_address(lot7p_send_payload)[i + 2] = message[i];
        lot7p_send_ipx(peer, length + 2);
    }
    lot7p_packet_sequence = (lot7p_packet_sequence + 1) & 63;
}
