#ifndef LOT7P_IPXBUF_H
#define LOT7P_IPXBUF_H

/* Each 48-byte event control block describes two fragments, a 30-byte
   IPX header and a payload. The real-mode driver updates byte 8. */
extern unsigned long lot7p_dos_buffer, lot7p_buffer_segment;
extern volatile unsigned char *lot7p_send_descriptor, *lot7p_receive_descriptor;
extern unsigned char *lot7p_send_header, *lot7p_receive_header;
extern unsigned char *lot7p_send_payload, *lot7p_receive_payload;

extern unsigned lot7p_call_real_mode_interrupt(unsigned char, unsigned, unsigned, unsigned,
                                              unsigned, unsigned, unsigned);
#pragma aux lot7p_call_real_mode_interrupt modify exact [eax edx ebx ecx]

#endif
