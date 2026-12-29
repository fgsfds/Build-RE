// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "sprlist.h"
#include "tileart.h"
#include "engtabs.h"

extern long lot7p_projected_depth[], lot7p_projected_x[];
extern short lot7p_projected_sprite[], lot7p_projected_tile[];
extern long lot7p_view_z, lot7p_view_center_y;

/* This earlier Build uses EBX for the divisor and multiplier. Preserve
   both halves of the signed product through the variable shift. */
extern long divscale(long, long, int);
#pragma aux divscale = "mov edx,eax" "sar edx,31" "shld edx,eax,cl" "shl eax,cl" "idiv ebx" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern long mulscale(long, long, int);
#pragma aux mulscale = "imul ebx" "shrd eax,edx,cl" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]

void lot7p_project_sprite_anchor(short n, long *x, long *y)
{
    long scale;

    /* The Y output is scratch space. Reload the sprite after the store
       so aliased callers observe the same ordering. */
    scale = divscale(131072, lot7p_projected_depth[n], 18);
    *x = lot7p_projected_x[n] >> 8;
    *y = (unsigned long)lot7p_sprites[lot7p_projected_sprite[n]].z - lot7p_view_z;
    *y = (unsigned long)*y - lot7p_sprites[lot7p_projected_sprite[n]].y_repeat
                           * lot7p_tile_heights[lot7p_projected_tile[n]] * 2;
    *y = (unsigned long)lot7p_view_center_y + mulscale(scale, *y, 24);
}

extern unsigned char lot7p_font[1024], lot7p_small_font[1024];
extern long lot7p_video_page;
extern unsigned char *lot7p_linear_framebuffer;
extern unsigned lot7p_strlen(const char *);
#pragma aux lot7p_strlen modify exact [eax]
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern void write_pixel(unsigned char *, unsigned);
#pragma aux write_pixel = "mov [edi],al" parm [edi] [eax] modify exact []
extern void lot7p_return_screen_text(void);
#pragma aux lot7p_return_screen_text aborts modify exact []
extern void release_text(void);
#pragma aux release_text = "add esp,36" modify exact []

/* Keep the sign-extended color live in EDX across both address paths. */
extern int screen_color(int);
#pragma aux screen_color = parm [edx] value [edx] modify exact []

void lot7p_draw_screen_text(long x, long y, short fg, short bg, const char *msg, char small)
{
    const unsigned char *font;
    long cursor, i, row, col, width, px, py;
    short ch, color;

    cursor = x;
    if (small == 1) {
        font = lot7p_small_font;
        width = 4;
    } else {
        font = lot7p_font;
        width = 8;
    }
    /* Recompute the length for each character. Either color may be
       negative to leave the corresponding pixels untouched. */
    for (i = 0; i < lot7p_strlen(msg); ++i) {
        ch = msg[i];
        row = 0;
        do {
            for (col = 0; col < width; ++col) {
                if (((1 << (7 - col)) & font[(ch << 3) + row]) > 0)
                    color = fg;
                else if (bg >= 0)
                    color = bg;
                else
                    continue;
                if (color >= 0) {
                    py = (unsigned long)y + row;
                    px = (unsigned long)cursor + col;
                    if (!lot7p_setup[0]) {
                        vga_out(0x3c4, 2);
                        vga_out(0x3c5, 1 << (px & 3));
                        write_pixel((unsigned char *)((unsigned long)py * 80 + (px >> 2)
                                    + ((unsigned long)lot7p_video_page << 14) + 0xa0000), screen_color(color));
                    } else {
                        write_pixel((unsigned char *)((unsigned long)py * 320 + px
                                    + (unsigned long)lot7p_linear_framebuffer), screen_color(color));
                    }
                }
            }
        } while (++row < 8);
        cursor += width;
    }
    release_text();
    lot7p_return_screen_text();
}

/* Build's krand_. Both operands in the 1995 ENGINE.OBJ name the
 * same engine seed, independent of the runtime random generator. */
extern unsigned long lot7p_engine_seed;

unsigned long lot7p_next_random(void)
{
    lot7p_engine_seed = (lot7p_engine_seed * 21 + 1) & 65535;
    return lot7p_engine_seed;
}
