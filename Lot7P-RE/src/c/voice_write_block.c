#include "voiceirq.h"

const unsigned char *incoming_source(const unsigned char *);
#pragma aux incoming_source = parm [edx] value [edx] modify exact []
const unsigned char *source_cursor(const unsigned char *);
#pragma aux source_cursor = parm [esi] value [esi] modify exact []

/* The caller supplies a complete 15-byte source buffer. */
void lot7p_voice_write_block(unsigned address, const unsigned char *buffer);
#pragma aux lot7p_voice_write_block parm [eax] [edx] modify exact [eax edx]
void lot7p_voice_write_block(unsigned address, const unsigned char *buffer)
{
    unsigned i;
    const unsigned char *cursor;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    cursor = source_cursor(incoming_source(buffer));
    for (i = 0; i < 15; i++) {
        /* On little-endian x86 the low byte goes in DL after zeroing EDX. */
        unsigned word = 0;
        *(unsigned char *)&word = *cursor++;
        lot7p_voice_write(address++, word);
    }
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
}

/* Supply the original four-byte function alignment. */
void lot7p_write_voice_tail(void) {}
