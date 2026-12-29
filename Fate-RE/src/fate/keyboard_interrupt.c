// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "../engine/BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release.
/* Adapted from the GAME.C keyboard handler. Fate acknowledges IRQ1
 * before reading the scan code. The ring stores a key and a state. */
#define KEY_FIFO_MASK 63
extern volatile unsigned char key_state[256], key_fifo[64], key_fifo_write;
extern volatile unsigned char scan_code, previous_scan_code;
extern volatile unsigned char extended_scan_offset, keyboard_port_scratch;

/* The output intrinsic only consumes AL. Keep the original full
 * accumulator load for the PIC command and both keyboard strobes. */
extern unsigned outp(unsigned, unsigned);
#pragma intrinsic(outp)
extern unsigned port_value(unsigned);
#pragma aux port_value = "" parm [eax] value [eax] modify exact [];
extern unsigned char released_key(unsigned char);
#pragma aux released_key = "" parm [al] value [al] modify exact [];

/* Watcom inp adds an accumulator clear before the port read. */
extern unsigned char read_port(unsigned);
#pragma aux read_port = "in al, dx" parm nomemory [edx] value [al] modify exact [eax];

void __interrupt __far keyboard_interrupt(void)
{
    outp(0x20, port_value(0x20));
    previous_scan_code = scan_code;
    scan_code = read_port(0x60);
    keyboard_port_scratch = read_port(0x61);
    outp(0x61, port_value(keyboard_port_scratch | 128));
    outp(0x61, port_value(keyboard_port_scratch & 127));

    if ((unsigned)(scan_code | 1) == 0xe1) {
        extended_scan_offset = 128;
        return;
    }
    if (previous_scan_code != scan_code) {
        if ((unsigned)(scan_code & 128) == 0) {
            keyboard_port_scratch = scan_code + extended_scan_offset;
            if (!key_state[keyboard_port_scratch]) {
                key_state[keyboard_port_scratch] = 1;
                key_fifo[key_fifo_write] = keyboard_port_scratch;
                key_fifo[(key_fifo_write + 1) & KEY_FIFO_MASK] = 1;
                key_fifo_write = (key_fifo_write + 2) & KEY_FIFO_MASK;
            }
        } else {
            keyboard_port_scratch = released_key(scan_code & 127) + extended_scan_offset;
            key_state[keyboard_port_scratch] = 0;
            key_fifo[key_fifo_write] = keyboard_port_scratch;
            key_fifo[(key_fifo_write + 1) & KEY_FIFO_MASK] = 0;
            key_fifo_write = (key_fifo_write + 2) & KEY_FIFO_MASK;
        }
    }
    extended_scan_offset = 0;
}
