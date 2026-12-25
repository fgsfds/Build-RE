extern unsigned write_port(unsigned, unsigned);
#pragma aux write_port = "out dx,ax" parm [edx] [eax] value [eax] modify exact [eax edx];

unsigned outpw(unsigned port, unsigned value)
{
    return write_port(port, value);
}
