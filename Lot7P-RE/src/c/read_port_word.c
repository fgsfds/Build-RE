typedef char port_model[(sizeof(unsigned) == 4 && sizeof(unsigned short) == 2) ? 1 : -1];

extern unsigned inpw(unsigned);
#pragma intrinsic(inpw)

unsigned lot7p_read_port_word(unsigned);
#pragma aux lot7p_read_port_word parm [eax] value [eax] modify exact [eax]
unsigned lot7p_read_port_word(unsigned port)
{
    return inpw(port);
}

int lot7p_word_read_end(void) { return 0; }
