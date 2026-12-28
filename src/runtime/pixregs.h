#ifndef GRAPH_PIXEL_REGISTERS_H
#define GRAPH_PIXEL_REGISTERS_H

/* The low and high bytes are separately addressable on the DOS target. */
typedef union { unsigned short word; unsigned char byte[2]; } PixelWord;

/* Keep the scanline product in EDX while adding the X coordinate. */
extern int coordinate_in_eax(int y);
#pragma aux coordinate_in_eax = "" parm [eax] value [eax] modify exact [];
extern int byte_offset_in_edx(int offset);
#pragma aux byte_offset_in_edx = "" parm [edx] value [edx] modify exact [];

extern short load_selector_in_dx(short selector);
#pragma aux load_selector_in_dx = "" parm [dx] value [dx] modify exact [];
extern short x_in_ecx(short);
#pragma aux x_in_ecx = parm [cx] value [cx] modify exact [];
extern unsigned long bank_address_in_eax(unsigned long);
#pragma aux bank_address_in_eax = parm [eax] value [eax] modify exact [];
extern unsigned count_in_ecx(unsigned);
#pragma aux count_in_ecx = parm [ecx] value [ecx] modify exact [];
/* The original byte rotations carry an operand-size prefix. Only the
 * rotate is inline. The caller widens the result from AL to AX. */
extern unsigned char rotate_vga_byte(unsigned char value, unsigned char count);
#pragma aux rotate_vga_byte = 0x66 "ror al,cl" parm [al] [cl] value [al] modify exact [al];
extern unsigned char count_in_dl(unsigned char count);
#pragma aux count_in_dl = "" parm [dl] value [dl] modify exact [];
extern unsigned char color_count_in_cl(unsigned char count);
#pragma aux color_count_in_cl = parm [cl] value [cl] modify exact [];
/* The mask calculation retains only the low word after shifting.
 * Treat ECX as unavailable after this operation: the color rotation
 * prepares its own count from the byte still held in DL. */
extern unsigned char rotate_vga_mask_byte(unsigned char value, unsigned char count);
#pragma aux rotate_vga_mask_byte = 0x66 "ror al,cl" parm [al] [cl] value [al] modify exact [al ecx];

/* Only the low word survives the shift into the packed mask. */
extern unsigned mask_in_ax(unsigned short);
#pragma aux mask_in_ax = "" parm [ax] value [eax] modify exact [];
extern unsigned long offset_to_eax(unsigned short offset);
#pragma aux offset_to_eax = "" parm [eax] value [eax] modify exact [];

#endif
