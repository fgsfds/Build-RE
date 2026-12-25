/* The CRT port primitives retain the original Watcom register ABI. */
extern unsigned input_word(unsigned, unsigned);
#pragma aux input_word = "sub eax,eax" "in ax,dx" parm [eax] [edx] value [eax] modify exact [eax];
unsigned inpw(unsigned port);
#pragma aux inpw modify exact [eax];
unsigned inpw(unsigned port)
{
    return input_word(port, port);
}
