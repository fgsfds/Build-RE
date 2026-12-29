extern unsigned outpw(unsigned, unsigned);
#pragma intrinsic(outpw);

unsigned runtime_outpw(unsigned port, unsigned value);
#pragma aux runtime_outpw "outpw_";

unsigned runtime_outpw(unsigned port, unsigned value)
{
    return outpw(port, value);
}
