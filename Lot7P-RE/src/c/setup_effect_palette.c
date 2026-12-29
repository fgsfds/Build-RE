#include "palettes.h"

extern unsigned char lot7p_effect_remap[4096];

/* Keep the RGB offset, blue value and shade column in their
   original registers. Only the DAC write emits inline code. */
extern int blue_value(int);
#pragma aux blue_value = parm [ecx] value [ecx] modify exact []
extern int rgb_offset(int);
#pragma aux rgb_offset = parm [eax] value [eax] modify exact []
extern int blue_color(int);
#pragma aux blue_color = parm [ebx] value [ebx] modify exact []
extern unsigned long column(unsigned long);
#pragma aux column = parm [edx] value [edx] modify exact []

extern void palette_out(unsigned, unsigned);
#pragma aux palette_out = "out dx, al" parm [edx] [eax] modify exact [eax edx]

void lot7p_setup_effect_palette(void)
{
    int i, j, level, color;
    unsigned long out;

    /* VGA entries 0..63 are red and 64..127 are blue. */
    palette_out(0x3c8, 0);
    for (i = 0; i < 64; ++i) {
        palette_out(0x3c9, i);
        palette_out(0x3c9, 0);
        palette_out(0x3c9, 0);
    }
    for (i = 0; i < 64; ++i) {
        palette_out(0x3c9, 0);
        palette_out(0x3c9, 0);
        palette_out(0x3c9, i);
    }

    /* Let the remapper allocate the two tables before filling all
       32 shades of each column from the base RGB intensities. */
    lot7p_remap_palette(14, lot7p_effect_remap);
    lot7p_remap_palette(15, lot7p_effect_remap);

    for (i = 0; i < 256; ++i) {
        int offset = rgb_offset(3 * i);
        int red_green = lot7p_rgb_palette[offset] + lot7p_rgb_palette[offset + 1];
        level = (red_green + blue_value(lot7p_rgb_palette[offset + 2])) >> 1;
        out = column(lot7p_shade_tables[14] + i);
        for (j = 0; j < 32; ++j) {
            color = ((31 - j) * level) >> 5;
            if (color > 63)
                color = 63;
            *(unsigned char *)out = color;
            out += 256;
        }
    }

    for (i = 0; i < 256; ++i) {
        int offset = rgb_offset(3 * i);
        int red_green = lot7p_rgb_palette[offset] + lot7p_rgb_palette[offset + 1];
        level = (blue_value(lot7p_rgb_palette[offset + 2]) + red_green) >> 1;
        out = column(lot7p_shade_tables[15] + i);
        for (j = 0; j < 32; ++j) {
            color = ((31 - j) * level) >> 5;
            if (color > 63)
                color = 63;
            *(unsigned char *)out = blue_color(color) + 64;
            out += 256;
        }
    }
}
