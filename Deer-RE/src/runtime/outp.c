extern int outp(unsigned, int);
#pragma intrinsic(outp);

unsigned runtime_outp(unsigned port, unsigned value);
#pragma aux runtime_outp "outp_";

unsigned runtime_outp(unsigned port, unsigned value)
{
    return outp(port, (int)value);
}
