#ifndef BUILD_SERIAL_PORT_H
#define BUILD_SERIAL_PORT_H

extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)

/* Keep the volatile address in its original register. These bindings
 * leave the access itself in C and generate no instructions. */
extern volatile short *serial_address_eax(volatile short *);
#pragma aux serial_address_eax = "" parm [eax] value [eax] modify exact [];
extern volatile short *serial_address_edx(volatile short *);
#pragma aux serial_address_edx = "" parm [edx] value [edx] modify exact [];

/* Keep MULTI.C's default argument promotions here. The UART port is
 * a signed short, and the byte count and queued value use different
 * source widths. Pass both through full registers before OUT DX,AL. */
extern void prepare_serial_byte();
#pragma aux prepare_serial_byte = "" parm [edx] [eax] modify exact [];
extern unsigned serial_byte_in_al(void);
#pragma aux serial_byte_in_al = "" value [eax] modify exact [];
extern unsigned serial_port_in_dx(void);
#pragma aux serial_port_in_dx = "" value [edx] modify exact [];

#define WRITE_SERIAL(port, value) do { \
    prepare_serial_byte((port), (value)); \
    outp(serial_port_in_dx(), serial_byte_in_al()); \
} while (0)

#endif
