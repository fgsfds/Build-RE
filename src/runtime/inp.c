/* The CRT port primitives retain the original Watcom register ABI. */
extern unsigned input_byte(unsigned, unsigned);
#pragma aux input_byte = "sub eax,eax" "in al,dx" parm [eax] [edx] value [eax] modify exact [eax];
unsigned inp(unsigned port);
#pragma aux inp modify exact [eax];
unsigned inp(unsigned port)
{
    return input_byte(port, port);
}
