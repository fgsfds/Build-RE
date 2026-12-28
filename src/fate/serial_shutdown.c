extern volatile short *outbufplc, *outbufend, *comport;
extern long comvect;
extern unsigned char serial_uses_uart;
extern int startcom(void), uninstallbicomhandlers(void);
extern void disable_interrupts(void), enable_interrupts(void);
#pragma aux startcom modify exact [eax];
#pragma aux disable_interrupts modify exact [eax ebx];
#pragma aux enable_interrupts modify exact [eax];
#pragma aux uninstallbicomhandlers modify exact [eax];
/* The PIC read invalidates the port register. */
extern unsigned int port_in(unsigned int);
#pragma aux port_in = "in al, dx" parm [edx] value [eax] modify exact [eax edx];
/* The UART address is calculated before EAX is cleared for OUT. */
extern unsigned uart_port(unsigned);
#pragma aux uart_port = "" parm [edx] value [edx] modify exact [];
extern unsigned uart_value(unsigned);
#pragma aux uart_value = "" parm [eax] value [eax] modify exact [];

/* Register bindings for the original transmit drain and PIC mask sequence. */
extern long drain_budget(long);
#pragma aux drain_budget = parm [edx] value [edx] modify exact [];
extern unsigned long irq_bit(unsigned long);
#pragma aux irq_bit = parm [ebx] value [ebx] modify exact [];

extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)

void shutdown_serial_network(void)
{
    long budget = drain_budget(0x100000);
    while (*outbufplc != *outbufend && budget >= 0) {
        startcom();
        --budget;
    }

    /* Mask the serial IRQ at the primary PIC before uninstalling its handler. */
    disable_interrupts();
    {
        unsigned long mask = irq_bit(1UL);
        unsigned long irq = *(volatile long *)&comvect & 7UL;
        unsigned int current = port_in(0x21);
        outp(0x21, current | (mask << irq));
    }
    if (serial_uses_uart) {
        unsigned port = uart_port(*comport + 1);
        outp(port, uart_value(0));  /* Disable UART interrupts. */
        port = uart_port(*comport + 4);
        outp(port, uart_value(0));  /* Drop the modem control lines. */
    }
    enable_interrupts();
    uninstallbicomhandlers();
}
