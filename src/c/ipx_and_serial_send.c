// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"
#include "ipxbuf.h"
#include "netnodes.h"

extern unsigned char lot7p_network_addresses[16][12], lot7p_node_addresses[16][6];
extern void *lot7p_copy_bytes(void *, const void *, unsigned);
#pragma aux lot7p_copy_bytes modify exact [eax edx ebx]

#define HEADER lot7p_send_header
#define ECB lot7p_send_descriptor
#define PAYLOAD lot7p_send_payload
#define OFFSET(ptr) ((long)((unsigned long)(ptr) - lot7p_dos_buffer))

void lot7p_send_ipx(short peer, short size)
{
    short i;

    /* On timeout the original driver reuses the descriptor anyway. */
    i = 0x7fff;
    while (ECB[8] && i > 0)
        --i;
    i = 0;
    do {
        HEADER[i] = 0;
    } while (++i < 30);
    i = 0;
    do {
        ECB[i] = 0;
    } while (++i < 48);
    /* Type 4 packet. Peer -1 broadcasts on the first network. */
    HEADER[5] = 4;
    if (peer == -1) {
        lot7p_copy_bytes(HEADER + 6, lot7p_network_addresses[0], 4);
        HEADER[10] = 255;
        HEADER[11] = 255;
        HEADER[12] = 255;
        HEADER[13] = 255;
        HEADER[14] = 255;
        HEADER[15] = 255;
        HEADER[16] = 0x49;
        HEADER[17] = 0x49;
    } else {
        lot7p_copy_bytes(HEADER + 6, lot7p_network_addresses[lot7p_node_to_slot[peer]], 12);
    }
    ECB[10] = 0x49;
    ECB[11] = 0x49;
    if (peer == -1) {
        ECB[28] = 255;
        ECB[29] = 255;
        ECB[30] = 255;
        ECB[31] = 255;
        ECB[32] = 255;
        ECB[33] = 255;
    } else {
        lot7p_copy_bytes((void *)(ECB + 28), lot7p_node_addresses[lot7p_node_to_slot[peer]], 6);
    }
    /* The driver takes little-endian offset, segment and byte count. */
    ECB[34] = 2;
    ECB[35] = 0;
    ECB[36] = OFFSET(HEADER) & 255;
    ECB[37] = OFFSET(HEADER) >> 8;
    ECB[38] = lot7p_buffer_segment & 255;
    ECB[39] = (long)lot7p_buffer_segment >> 8;
    ECB[40] = 30;
    ECB[41] = 0;
    ECB[42] = OFFSET(PAYLOAD) & 255;
    ECB[43] = OFFSET(PAYLOAD) >> 8;
    ECB[44] = lot7p_buffer_segment & 255;
    ECB[45] = (long)lot7p_buffer_segment >> 8;
    ECB[46] = size & 255;
    ECB[47] = size >> 8;
    lot7p_call_real_mode_interrupt(0x7a, 0, 3, 0, 0, (unsigned)ECB, 0);
}

extern int escape_index(int);
#pragma aux escape_index = parm [eax] value [eax] modify exact []
extern int data_index(int);
#pragma aux data_index = parm [edx] value [edx] modify exact []

/* Encode 81h and 7Eh as two-byte escapes in the 4 KiB transmit ring. */
int lot7p_queue_serial_byte(unsigned char byte)
{
    if (byte == 0x81) {
        lot7p_send_buffer[*lot7p_send_tail] = byte;
        *lot7p_send_tail = (*lot7p_send_tail + 1) & 4095;
        lot7p_send_buffer[escape_index(*lot7p_send_tail)] = 0x40;
    } else if (byte == 0x7e) {
        lot7p_send_buffer[escape_index(*lot7p_send_tail)] = 0x81;
        *lot7p_send_tail = (*lot7p_send_tail + 1) & 4095;
        lot7p_send_buffer[data_index(*lot7p_send_tail)] = 0x41;
    } else {
        lot7p_send_buffer[*lot7p_send_tail] = byte;
    }
    *lot7p_send_tail = (*lot7p_send_tail + 1) & 4095;
    return 0;
}
