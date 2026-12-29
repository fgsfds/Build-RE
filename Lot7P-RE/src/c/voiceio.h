#ifndef LOT7P_VOICE_IO_H
#define LOT7P_VOICE_IO_H

/* Page, register selection, data low and data high, in port order. */
extern unsigned short lot7p_voice_page_port;
extern unsigned short lot7p_voice_select_port;
extern unsigned short lot7p_voice_address_port;
extern unsigned short lot7p_voice_data_port;
extern unsigned short lot7p_voice_value_port;

void lot7p_write_port_byte(unsigned, unsigned);
#pragma aux lot7p_write_port_byte parm [eax] [edx] modify exact [eax edx]
void lot7p_write_port_word(unsigned, unsigned);
#pragma aux lot7p_write_port_word parm [eax] [edx] modify exact [eax edx]
unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]

/* Keep the full address in EBX through register selection. Shift a copy. */
unsigned address_bits(unsigned);
#pragma aux address_bits = parm [eax] value [eax] modify exact []

#endif
