/* Compiler intrinsics preserve the original port access width. */
extern int inp(unsigned);
extern int outp(unsigned,int);
#pragma intrinsic(inp,outp);
/* Match the public entry names used by the GF1 driver. The C names
 * distinguish the entry points from the intrinsics in their bodies. */
#pragma aux write_port_byte "outp_";
#pragma aux read_port_byte "inp_";
void write_port_byte(unsigned port,unsigned value) {outp(port,(int)value);}
unsigned read_port_byte(unsigned port) {return inp(port);}
