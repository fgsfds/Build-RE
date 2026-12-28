/* The CRT entry points call Watcom's native port intrinsics. */
extern unsigned inp(unsigned);
extern unsigned outpw(unsigned, unsigned);
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(inp, outpw, outp)

unsigned runtime_inp(unsigned port);
#pragma aux runtime_inp "inp_" modify exact [eax];
unsigned runtime_inp(unsigned port)
{
    return inp(port);
}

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
