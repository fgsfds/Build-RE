typedef char port_model[(sizeof(unsigned) == 4 && sizeof(unsigned char) == 1) ? 1 : -1];

extern unsigned inp(unsigned);
#pragma intrinsic(inp)

unsigned lot7p_read_port_byte(unsigned);
#pragma aux lot7p_read_port_byte parm [eax] value [eax] modify exact [eax]
unsigned lot7p_read_port_byte(unsigned port)
{
    return inp(port);
}

int lot7p_port_read_end(void) { return 0; }
