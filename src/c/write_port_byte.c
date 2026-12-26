typedef char port_model[(sizeof(unsigned) == 4 && sizeof(unsigned char) == 1) ? 1 : -1];

void lot7p_port_out_byte(unsigned, unsigned char);
#pragma aux lot7p_port_out_byte = "out dx,al" parm [edx] [al] modify exact []

/* Preserve the incoming EDX value until the port is also in EBX.
   Staging the byte in ECX leaves the high 24 bits of EAX intact. */
unsigned lot7p_port_args(unsigned, unsigned);
#pragma aux lot7p_port_args = parm [ebx] [edx] value [edx] modify exact []
unsigned lot7p_byte_arg(unsigned);
#pragma aux lot7p_byte_arg = parm [ecx] value [ecx] modify exact []

void lot7p_write_port_byte(unsigned, unsigned);
#pragma aux lot7p_write_port_byte parm [eax] [edx] modify exact [eax edx]
void lot7p_write_port_byte(unsigned port, unsigned value)
{
    value = lot7p_port_args(port, value);
    lot7p_port_out_byte(port, (unsigned char)lot7p_byte_arg(value));
}
