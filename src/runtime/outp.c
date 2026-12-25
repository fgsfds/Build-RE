extern unsigned write_port(unsigned, unsigned char);
#pragma aux write_port = "out dx,al" parm [edx] [al] value [eax] modify exact [eax edx];

unsigned outp(unsigned port, unsigned value)
{
    return write_port(port, value);
}
