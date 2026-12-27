// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "serial.h"
#include "ipxbuf.h"
#include "netnodes.h"

typedef void __far *vector_address;
extern vector_address lot7p_ipx_timer;
extern unsigned char *lot7p_node_request, *lot7p_node_reply, *lot7p_timer_stub;
extern short lot7p_local_node, lot7p_local_slot;
extern const char lot7p_ipx_allocation_error[];

extern long lot7p_prepare_serial_buffers(void);
#pragma aux lot7p_prepare_serial_buffers modify exact [eax]
extern unsigned char *lot7p_allocate_dos_memory(long);
#pragma aux lot7p_allocate_dos_memory modify exact [eax]
extern int lot7p_print_formatted(const char *, ...);
#pragma aux lot7p_print_formatted parm caller [] modify exact [eax]
extern vector_address lot7p_get_interrupt_vector(unsigned long);
#pragma aux lot7p_get_interrupt_vector parm [eax] modify exact [eax edx]
extern void lot7p_runtime_set_interrupt_vector(unsigned, vector_address);
#pragma aux lot7p_runtime_set_interrupt_vector parm [eax] [ebx ecx] modify exact [eax ecx]
extern void lot7p_disable_interrupts(void);
extern void lot7p_enable_interrupts(void);
extern void __interrupt lot7p_ipx_receive_interrupt(void);

extern unsigned multiplex(unsigned, unsigned, unsigned, unsigned);
#pragma aux multiplex = "int 2fh" parm [eax] [ebx] [ecx] [edx] value [eax] modify exact [eax ebx ecx edx]
extern unsigned dos_call(unsigned, unsigned, unsigned, unsigned);
#pragma aux dos_call = "int 21h" parm [eax] [ebx] [ecx] [edx] value [eax] modify exact [eax ebx ecx edx]
extern unsigned ipx_socket(unsigned, unsigned, unsigned, unsigned);
#pragma aux ipx_socket = "int 7ah" parm [eax] [ebx] [ecx] [edx] value [eax] modify exact [eax ebx ecx edx]

#define STUB lot7p_timer_stub
#define ECB lot7p_receive_descriptor
#define HEADER lot7p_receive_header
#define PAYLOAD lot7p_receive_payload
#define BUFFER lot7p_dos_buffer
#define SEGMENT ((long)lot7p_buffer_segment)
#define OFFSET(p) ((long)((unsigned long)(p) - BUFFER))

int lot7p_initialize_ipx(void)
{
    short i;
    unsigned char low;

    if ((multiplex(0x7a00, 0, 0, 0) & 255) != 255)
        return -1;
    lot7p_prepare_serial_buffers();
    BUFFER = (unsigned long)lot7p_allocate_dos_memory(0x5a0);
    /* Preserve the original fall-through after the diagnostic. */
    if (!BUFFER)
        lot7p_print_formatted(lot7p_ipx_allocation_error);
    lot7p_buffer_segment = (long)BUFFER >> 4;

    /* Two ECBs, padded headers, two 560-byte payloads and the node query. */
    ECB = (unsigned char *)BUFFER;
    lot7p_send_descriptor = (unsigned char *)(BUFFER + 48);
    HEADER = (unsigned char *)(BUFFER + 96);
    lot7p_send_header = (unsigned char *)(BUFFER + 128);
    PAYLOAD = (unsigned char *)(BUFFER + 160);
    lot7p_send_payload = (unsigned char *)(BUFFER + 720);
    lot7p_node_request = (unsigned char *)(BUFFER + 1280);
    lot7p_node_reply = (unsigned char *)(BUFFER + 1296);
    STUB = (unsigned char *)(BUFFER + 1376);

    /* Build the 17-byte real-mode service routine. It chains through
       INT 1Ch, then reposts the descriptor via IPX function 4.
       STI, INT 1Ch, MOV BX,4 */
    STUB[0] = 0xfb;
    STUB[1] = 0xcd;
    STUB[2] = 0x1c;
    STUB[3] = 0xbb;
    STUB[4] = 4;
    STUB[5] = 0;
    /* Set ES:SI to the receive descriptor. */
    STUB[6] = 0xbe;
    low = SEGMENT;
    STUB[7] = low;
    STUB[8] = SEGMENT >> 8;
    STUB[9] = 0x8e;
    STUB[10] = 0xc6;
    STUB[11] = 0xbe;
    STUB[12] = OFFSET(ECB);
    STUB[13] = OFFSET(ECB) >> 8;
    /* INT 7Ah, RETF */
    STUB[14] = 0xcd;
    STUB[15] = 0x7a;
    STUB[16] = 0xcb;

    /* The protected-mode vector points at the start of the IPX ISR. */
    lot7p_ipx_timer = lot7p_get_interrupt_vector(0x1c);
    lot7p_disable_interrupts();
    lot7p_runtime_set_interrupt_vector(0x1c, (vector_address)lot7p_ipx_receive_interrupt);
    lot7p_enable_interrupts();
    lot7p_local_node = dos_call(0xdc00, 0, 0, 0) & 255;
    ipx_socket(0, 1, 0, 0x4949);
    if (ipx_socket(255, 0, 0, 0x4949) & 255)
        return -2;

    ECB[8] = 1;
    lot7p_send_descriptor[8] = 0;
    *lot7p_receive_head = 0;
    *lot7p_receive_tail = 0;
    lot7p_register_node(lot7p_local_node);
    lot7p_local_slot = lot7p_node_to_slot[lot7p_local_node];

    i = 0;
    do {
        HEADER[i] = 0;
    } while (++i < 30);
    i = 0;
    do {
        ECB[i] = 0;
    } while (++i < 48);
    /* Real-mode service address, socket 4949h and two fragments.
       Receive at most 30 header bytes and 0x222 bytes of data. */
    ECB[4] = OFFSET(STUB);
    ECB[5] = OFFSET(STUB) >> 8;
    low = SEGMENT;
    ECB[6] = low;
    ECB[7] = SEGMENT >> 8;
    ECB[10] = 0x49;
    ECB[11] = 0x49;
    ECB[34] = 2;
    ECB[35] = 0;
    ECB[36] = OFFSET(HEADER);
    ECB[37] = OFFSET(HEADER) >> 8;
    low = SEGMENT;
    ECB[38] = low;
    ECB[39] = SEGMENT >> 8;
    ECB[40] = 30;
    ECB[41] = 0;
    ECB[42] = OFFSET(PAYLOAD);
    ECB[43] = OFFSET(PAYLOAD) >> 8;
    low = SEGMENT;
    ECB[44] = low;
    ECB[45] = SEGMENT >> 8;
    ECB[46] = 0x22;
    ECB[47] = 2;
    lot7p_call_real_mode_interrupt(0x7a, 0, 4, 0, 0, (unsigned)ECB, 0);
    return 0;
}
