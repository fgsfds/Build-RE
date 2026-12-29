#include "formatcb.h"
#include "fmtstate.h"

/* Keep the byte in BL while EDX takes the old cursor. No instruction body. */
extern unsigned char output_byte(unsigned char);
#pragma aux output_byte = parm [bl] value [bl] modify exact []

void lot7p_buffer_emit_byte(struct lot7p_output_state *state, int value)
{
    unsigned char ch = output_byte((unsigned char)value);
    *state->output.cursor++ = ch;
    ++state->count;
}
