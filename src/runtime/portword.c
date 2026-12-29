/* Compiler intrinsics preserve the original port access width. */
extern unsigned inpw(unsigned);
extern unsigned outpw(unsigned,unsigned);
#pragma intrinsic(inpw,outpw);
#pragma aux read_port_word "inpw_";
#pragma aux write_port_word "outpw_";
unsigned read_port_word(unsigned port) {return inpw(port);}
void write_port_word(unsigned port,unsigned value) {outpw(port,value);}
