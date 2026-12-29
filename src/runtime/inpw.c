extern unsigned inpw(unsigned);
#pragma intrinsic(inpw);

unsigned runtime_inpw(unsigned port);
#pragma aux runtime_inpw "inpw_" modify exact [eax];

unsigned runtime_inpw(unsigned port)
{
    return inpw(port);
}
