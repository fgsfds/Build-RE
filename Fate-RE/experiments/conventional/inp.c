/* The original INP member has just the byte input intrinsic.
 * The exact build combines it with OUTPW and OUTP in port_word_io.c. */
extern unsigned inp(unsigned);
#pragma intrinsic(inp)

unsigned runtime_inp(unsigned port);
#pragma aux runtime_inp "inp_" modify exact [eax];
unsigned runtime_inp(unsigned port)
{
    return inp(port);
}
