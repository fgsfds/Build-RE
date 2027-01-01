/* CLIB3R places the byte writer alone in OUTP, separate from the
 * input and word I/O entries in the game's port_word_io.c. */
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)
extern unsigned port_in_edx(unsigned);
#pragma aux port_in_edx = parm [edx] value [edx] modify exact [];

/* Preserve the original ordering of the port and byte register moves. */
extern unsigned value_in_ecx(unsigned byte);
#pragma aux value_in_ecx = parm [ecx] value [ecx] modify exact [];

unsigned runtime_outp(unsigned port, unsigned byte);
#pragma aux runtime_outp "outp_" modify exact [eax edx];
unsigned runtime_outp(unsigned port, unsigned byte)
{
    unsigned value, address;

    value = value_in_ecx(byte);
    address = port_in_edx(port);
    return outp(address, value);
}
