#include "voiceirq.h"

unsigned char *incoming_destination(unsigned char *);
#pragma aux incoming_destination = parm [edx] value [edx] modify exact []
unsigned char *destination_cursor(unsigned char *);
#pragma aux destination_cursor = parm [ecx] value [ecx] modify exact []

/* The caller supplies a complete 15-byte destination buffer. */
void lot7p_voice_read_block(unsigned address, unsigned char *buffer);
#pragma aux lot7p_voice_read_block parm [eax] [edx] modify exact [eax edx]
void lot7p_voice_read_block(unsigned address, unsigned char *buffer)
{
    unsigned i;
    unsigned char *cursor;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    cursor = destination_cursor(incoming_destination(buffer));
    for (i = 0; i < 15; i++) {
        *cursor++ = lot7p_voice_read(address++);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Supply the original four-byte function alignment. */
void lot7p_read_voice_tail(void) {}
