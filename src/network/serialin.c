// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// See ../engine/BUILDLIC.TXT. Modified from the pinned historical MULTI.C.

/* The two exits use initialize_ipx's five-pop epilogue. */
extern long comvect, comescape, comreset, syncbufleng, outcnt;
extern volatile unsigned char *comtype, *comerror, *comresend, *incnt;
extern volatile short *inbufplc, *inbufend, *outbufplc, *outbufend, *comport;
extern void installbicomhandlers(void), _disable(void), _enable(void);
extern int inp(unsigned);
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)
extern unsigned uart_port(unsigned);
#pragma aux uart_port = "" parm [edx] value [edx] modify exact [];

/* Read the volatile port before loading the full command into EAX.
 * A bare outp with a literal can write AL without clearing the high bits. */
#define WRITE_UART(reg, value) do { \
    int port = *comport; \
    outp(port + (reg), hold_int(value)); \
} while (0)

/* Set the divisor through the data register, then configure 8N1.
 * Clearing the FIFO and the interrupt mask computes the entire port
 * address before clearing EAX. Keep the PIC mask in ECX across IN. */
extern volatile short *divisor_address(volatile short *);
#pragma aux divisor_address = "" parm [edx] value [edx] modify exact [];
extern int pic_mask(int);
#pragma aux pic_mask = "" parm [ecx] value [ecx] modify exact [];
#define CLEAR_UART(reg) do { \
    unsigned port = uart_port(*comport + (reg)); \
    outp(port, hold_int(0)); \
} while (0)

/* The original IN leaves the high bytes of EAX intact. */
extern int kinp();
#pragma aux kinp = "in al, dx" parm [edx];
int initialize_serial_network(void)
{
	long divisor, cnt;
	short *ptr;

	if ((comnum < 1) || (comnum > 4)) return(-1);
	comvect = ((((long)comrateoption)>>4)+0x8+2);
	installbicomhandlers();

	*incnt = 0; outcnt = 0;
	*inbufplc = 0; *inbufend = 0; *outbufplc = 0; *outbufend = 0;

	ptr = (short *)(0x400L+(long)((comnum-1)<<1));
	*comport = *ptr;
	if (*comport == 0)
	{
		switch(comnum)
		{
			case 1: *comport = 0x3f8; break;
			case 2: *comport = 0x2f8; break;
			case 3: *comport = 0x3e8; break;
			case 4: *comport = 0x2e8; break;
		}
		if ((inp((*comport)+5)&0x60) != 0x60) { *comport = 0; return(-1); }
	}
	if ((comspeed <= 0) || (comspeed > 115200)) return(-1);

	  // Baud-Setting,?,?,Parity O/E,Parity Off/On, Stop-1/2,Bits-5/6/7/8
	  // The programmed value below selects no parity, one stop bit, eight bits.

	_disable();
	WRITE_UART(3, 0x80);                       //enable latch registers
	divisor = 115200 / comspeed;
	outp(*divisor_address(comport), divisor & 255);
	outp(uart_port(*comport) + 1, divisor >> 8);
	{
		int port = *comport + 3;
		outp(uart_port(port), hold_int(0x03));  // 8 data bits, no parity, 1 stop bit
	}

	WRITE_UART(2, 0x87);        //check for a 16550   0=1,64=4,128=8,192=14
	if ((kinp((*comport)+2)&0xf8) == 0xc0)
	{
		*comtype = 16;
	}
	else
	{
		*comtype = 1;
		CLEAR_UART(2);
	}
	cnt = *comtype;                        //Clear any junk already in FIFO
	while (((kinp((*comport)+5)&0x1) > 0) && (cnt > 0))
		{ kinp(*comport); cnt--; }

	WRITE_UART(4, 0x0b);                  //setup for interrupts (modem control)
	CLEAR_UART(1);                //com interrupt disable
	outp(0x21, kinp(0x21) & (pic_mask(255) - (1 << (comvect & 7)))); //Unmask vector
	kinp((*comport)+6);
	kinp((*comport)+5);
	kinp((*comport)+0);
	kinp((*comport)+2);
	WRITE_UART(1, 0x03);                  //com interrupt enable
	outp(0x20, hold_int(0x20));

	comescape = 0; comreset = 0;
	*comerror = 0; *comresend = 0;
	_enable();

	syncbufleng = 0;

	return(0);
}

#undef CLEAR_UART
#undef WRITE_UART
