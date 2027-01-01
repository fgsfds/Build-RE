/* CLIB3R keeps the word output intrinsic in its own member. */
extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outpw)

extern unsigned hold_port_word(unsigned);
#pragma aux hold_port_word = parm [ebx] value [ebx] modify exact [];
extern unsigned port_in_edx(unsigned);
#pragma aux port_in_edx = parm [edx] value [edx] modify exact [];
extern unsigned word_after_port(unsigned, unsigned);
#pragma aux word_after_port = parm [ebx] [edx] value [ebx] modify exact [];

unsigned runtime_outpw(unsigned port, unsigned word);
#pragma aux runtime_outpw "outpw_" modify exact [eax edx];
unsigned runtime_outpw(unsigned port, unsigned word)
{
    unsigned saved = hold_port_word(word);
    unsigned address = port_in_edx(port);
    return outpw(address, word_after_port(saved, address));
}
