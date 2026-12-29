// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "tileart.h"
#include "engtabs.h"

extern void lot7p_load_tile(short);
#pragma aux lot7p_load_tile parm [eax] modify exact [eax]
extern unsigned char *lot7p_linear_framebuffer;
extern long lot7p_video_page;
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern void vga_out_word(unsigned, unsigned);
#pragma aux vga_out_word = "out dx,ax" parm [edx] [eax] modify exact [eax edx]

/* Return via the same RET 4 as the number formatter. */
extern void release_atlas(void);
#pragma aux release_atlas = "add esp,40" modify exact []
extern void lot7p_return_text(void);
#pragma aux lot7p_return_text aborts modify exact []

/* Build PRAGMAS.H drawpixel and mul5. */
extern void write_pixel(unsigned char *, unsigned);
#pragma aux write_pixel = "mov [edi],al" parm [edi] [eax] modify exact []

extern unsigned long mul5(unsigned long);
#pragma aux mul5 = "lea eax,[eax+eax*4]" parm [eax] value [eax] modify exact [eax]

/* Empty aux contracts keep the planar coordinates and glyph byte in
   their live registers. In the opaque case the store address reaches
   EDI before the selected byte in AL is extended to a dword. */
extern unsigned char advance_plane(unsigned char);
#pragma aux advance_plane = parm [dl] value [dl] modify exact []
extern long planar_x(long);
#pragma aux planar_x = parm [ebx] value [ebx] modify exact []
extern unsigned char glyph_index(unsigned char);
#pragma aux glyph_index = parm [al] value [al] modify exact []
extern unsigned char opaque_value(unsigned char *, unsigned char);
#pragma aux opaque_value = parm [edi] [al] value [al] modify exact []
extern unsigned char *screen_column(unsigned char *);
#pragma aux screen_column = parm [esi] value [esi] modify exact []

#define MODE lot7p_setup[0]
#define SET_BANK(bank) do { \
    if (MODE == 2) \
        vga_out(0x3cd, ((unsigned long)(bank) << 4) + (bank)); \
    if (MODE == 3) { \
        vga_out(0x3ce, 9); \
        vga_out(0x3cf, (unsigned long)(bank) << 4); \
    } \
    if (MODE == 4) { \
        vga_out(0x3d4, 0x35); \
        vga_out(0x3d5, bank); \
    } \
} while (0)

void lot7p_draw_atlas_text(long x, long y, const unsigned char *message,
                           short tile, unsigned char background)
{
    unsigned char *base, *dest, *column, *glyph;
    unsigned char plane, color;
    short stride, i, j, k;
    long page, pages, code;
    unsigned long line;

    if (lot7p_tile_cache[tile] == ~0UL)
        lot7p_load_tile(tile);
    base = (unsigned char *)lot7p_tile_cache[tile];
    pages = 4;
    if (MODE == 1)
        pages = 1;
    for (page = 0; page < pages; ++page) {
        if (MODE == 0) {
            line = mul5((unsigned long)y << 4);
            dest = (unsigned char *)(0xa0000 + (line + (planar_x(x) >> 2)) + (page << 14));
            plane = x & 3;
            stride = 80;
        } else {
            dest = lot7p_linear_framebuffer + (mul5((unsigned long)y << 6) + x);
            stride = 320;
            SET_BANK(page);
        }
        i = 0;
        for (;;) {
            if (!message[i])
                break;
            code = glyph_index(message[i]);
            /* Each glyph spans eight columns of a 64-row atlas. */
            glyph = base + ((code & 15) << 9) + ((code >> 4) << 3);
            j = 0;
            do {
                column = screen_column(dest);
                if (MODE == 0)
                    vga_out_word(0x3c4, (256 << (plane & 3)) + 2);
                if (background == 255) {
                    k = 0;
                    do {
                        color = *glyph;
                        if (color != 255)
                            write_pixel(column, color);
                        column += stride;
                        ++glyph;
                    } while (++k < 8);
                } else {
                    k = 0;
                    do {
                        color = *glyph;
                        write_pixel(column, opaque_value(column,
                                    color == 255 ? background : color));
                        column += stride;
                        ++glyph;
                    } while (++k < 8);
                }
                if (MODE == 0) {
                    if (!((plane = advance_plane(plane) + 1) & 3))
                        ++dest;
                } else
                    ++dest;
                glyph += 56;
            } while (++j < 8);
            ++i;
        }
    }
    SET_BANK(lot7p_video_page);
    release_atlas();
    lot7p_return_text();
}
