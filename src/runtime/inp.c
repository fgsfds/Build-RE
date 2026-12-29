extern int inp(unsigned);
#pragma intrinsic(inp);

unsigned runtime_inp(unsigned port);
#pragma aux runtime_inp "inp_" modify exact [eax];

unsigned runtime_inp(unsigned port)
{
    return inp(port);
}
