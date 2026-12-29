#include "pixregs.h"

extern unsigned short pixel_bit_offset, pixel_color, pixel_selector, current_buffer_selector;
extern unsigned long pixel_address, current_buffer_offset;

void address_vga_byte_pixel(short x, short y, short color)
{
    int row_offset, column;
    unsigned long address;
    unsigned short selector;

    row_offset = byte_offset_in_edx(coordinate_in_eax(y) * 320);
    pixel_bit_offset = 0;
    column = x;
    pixel_color = color;
    address = column + row_offset;
    selector = current_buffer_selector;
    address += current_buffer_offset;
    pixel_selector = selector;
    pixel_address = address;
}

extern unsigned short pixel_mask;

extern short planar_x_in_si(short x);
#pragma aux planar_x_in_si = "" parm [si] value [si] modify exact [];

void address_vga_mono_pixel(short x, short y, short color)
{
    int row, column;
    short saved_x;
    unsigned short bit, selector;
    unsigned long address;
    unsigned char count;
    unsigned mask;
    unsigned char color_count;

    saved_x = x_in_ecx(x);
    row = byte_offset_in_edx(coordinate_in_eax(y) * 80);
    column = coordinate_in_eax(saved_x);
    {
        PixelWord coordinate;
        coordinate.word = saved_x;
        coordinate.byte[0] &= 7;
        coordinate.byte[1] = 0;
        bit = (unsigned short)x_in_ecx(coordinate.word);
    }
    column >>= 3;
    pixel_bit_offset = bit;
    address = bank_address_in_eax(column + row);
    selector = load_selector_in_dx(*(volatile unsigned short *)&current_buffer_selector);
    address = bank_address_in_eax(address + current_buffer_offset);
    pixel_selector = selector;
    count = count_in_dl(*(volatile unsigned char *)&pixel_bit_offset);
    pixel_address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfe, count));
    mask = bank_address_in_eax((mask << 8) + 1);
    color_count = color_count_in_cl(count);
    pixel_mask = mask;
    pixel_color = rotate_vga_byte(color, color_count);
}

extern int save_hercules_row(int row);
#pragma aux save_hercules_row = "" parm [ecx] value [ecx] modify exact [];
/* The low two row bits choose one of four interleaved 8 KiB banks. */
extern unsigned short low_row_word(void);
#pragma aux low_row_word = value [ax] modify exact [];
extern short masked_hercules_row(unsigned short);
#pragma aux masked_hercules_row = "ror ax,cl" parm [ax] value [ax] modify exact [eax];

void address_hercules_pixel(short x, int y, short color)
{
    int row, bank, column, saved_y;
    short saved_x;
    unsigned short selector, bit;
    unsigned long address;
    unsigned char count, color_count;
    unsigned mask;

    saved_x = planar_x_in_si(x);
    saved_y = save_hercules_row(y);
    row = byte_offset_in_edx((coordinate_in_eax((short)y) >> 2) * 90);
    /* Load the 16-bit bank-rotation count through the original ECX write. */
    coordinate_in_eax(saved_y);
    count_in_ecx(3);
    {
        PixelWord bank_bits;
        bank_bits.word = low_row_word();
        bank_bits.byte[0] &= 3;
        bank_bits.byte[1] = 0;
        bank = masked_hercules_row(bank_bits.word);
    }
    row = byte_offset_in_edx(row + bank);
    column = coordinate_in_eax(saved_x);
    bit = saved_x & 7;
    column >>= 3;
    pixel_bit_offset = bit;
    address = bank_address_in_eax(row + column);
    selector = load_selector_in_dx(current_buffer_selector);
    address = offset_to_eax(address);
    *(volatile unsigned short *)&pixel_selector = selector;
    address = bank_address_in_eax(address + current_buffer_offset);
    count = count_in_dl(*(volatile unsigned char *)&pixel_bit_offset);
    /* Publish the address before incrementing the rotation count. */
    *(volatile unsigned long *)&pixel_address = address;
    count = count_in_dl(count + 1);
    mask = mask_in_ax(rotate_vga_mask_byte(0xfe, count));
    mask = bank_address_in_eax((mask << 8) | 1);
    color_count = color_count_in_cl(count);
    pixel_mask = mask;
    pixel_color = rotate_vga_byte(color, color_count);
}
