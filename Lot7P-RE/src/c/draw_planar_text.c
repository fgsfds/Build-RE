// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Build printext16. Use VGA write mode 2 and prime the plane latches
   before every store. Narrow glyphs retain the middle five bits of the row. */
extern unsigned char lot7p_small_font[1024], lot7p_font[1024];
extern unsigned long mul5(unsigned long);
#pragma aux mul5 = "lea eax,[eax+eax*4]" parm [eax] value [eax] modify exact [eax]
/* Both output helpers rely on default integer promotions in 9.5b. */
extern void koutp();
#pragma aux koutp = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern long kinp(unsigned);
#pragma aux kinp = "in al,dx" parm [edx] value [eax] modify exact [eax edx]
extern void read_ega_latch(long);
#pragma aux read_ega_latch = "xor eax,eax" "mov al,[edi]" parm [edi] modify exact [eax edi]
extern void drawpixel();
#pragma aux drawpixel = "mov [edi],al" parm [edi] [eax] modify exact []
extern void lot7p_return_screen_text(void);
#pragma aux lot7p_return_screen_text aborts modify exact []
extern void release_planar(void);
#pragma aux release_planar = "add esp,48" modify exact []

/* Keep the combined row and column in EBX before adding the aperture. */
extern long row_address(long);
#pragma aux row_address = parm [ebx] value [ebx] modify exact []

void lot7p_draw_planar_text(long xpos, long ypos, short col, short backcol,
                            const char *name, char fontsize)
{
    long p, zz, charxsiz, daxpos;
    int z;
    unsigned long line;
    char ch, dat;
    short mask;
    const unsigned char *fontptr;

    daxpos = xpos;
    koutp(0x3ce, 5);
    koutp(0x3cf, (kinp(0x3cf) & 0xfc) + 2);
    koutp(0x3ce, 8);

    if (fontsize == 1) {
        fontptr = lot7p_small_font;
        charxsiz = 4;
    } else {
        fontptr = lot7p_font;
        charxsiz = 8;
    }

    z = 0;
    while (name[z] != 0) {
        ch = name[z];
        z++;
        mask = (1 << (8 - (daxpos & 7))) - 1;
        line = mul5((unsigned long)ypos << 4);
        p = row_address(line + (daxpos >> 3)) + 0xa0000;

        if ((daxpos & 7) == 0) {
            zz = 0;
            do {
                if (backcol >= 0) {
                    koutp(0x3cf, 0xff);
                    if (charxsiz == 4)
                        koutp(0x3cf, 0x7c);
                    read_ega_latch(p);
                    drawpixel(p, (long)backcol);
                }
                koutp(0x3cf, fontptr[((long)ch << 3) + zz]);
                if (charxsiz == 4)
                    koutp(0x3cf, 0x7c & fontptr[((long)ch << 3) + zz]);
                read_ega_latch(p);
                drawpixel(p, col);
                p += 80;
            } while (++zz < 8);
        } else {
            /* A split glyph spans two adjacent bytes on each plane. */
            zz = 0;
            do {
                if (backcol >= 0) {
                    if (charxsiz == 8) {
                        koutp(0x3cf, mask);
                        read_ega_latch(p);
                        drawpixel(p, backcol);
                        koutp(0x3cf, 255 - mask);
                        read_ega_latch(p + 1);
                        drawpixel(p + 1, backcol);
                    } else {
                        koutp(0x3cf, 0x7c >> (daxpos & 7));
                        read_ega_latch(p);
                        drawpixel(p, backcol);
                        koutp(0x3cf, 0x7c << (8 - (daxpos & 7)));
                        read_ega_latch(p + 1);
                        drawpixel(p + 1, backcol);
                    }
                }
                dat = fontptr[((long)ch << 3) + zz];
                if (charxsiz == 8) {
                    koutp(0x3cf, mask & (dat >> (daxpos & 7)));
                    read_ega_latch(p);
                    drawpixel(p, col);
                    koutp(0x3cf, (255 - mask) & (dat << (8 - (daxpos & 7))));
                    read_ega_latch(p + 1);
                    drawpixel(p + 1, col);
                } else {
                    koutp(0x3cf, (0x7c & dat) >> (daxpos & 7));
                    read_ega_latch(p);
                    drawpixel(p, col);
                    koutp(0x3cf, (0x7c & dat) << (8 - (daxpos & 7)));
                    read_ega_latch(p + 1);
                    drawpixel(p + 1, col);
                }
                p += 80;
            } while (++zz < 8);
        }
        daxpos += charxsiz;
    }
    koutp(0x3ce, 5);
    koutp(0x3cf, kinp(0x3cf) & 0xfc);
    release_planar();
    lot7p_return_screen_text();
}

/* Erase the tail of the previous message by padding to 56 cells. */
void lot7p_draw_status_message(const char *message)
{
    char text[57];
    long i;

    i = 0;
    while (message[i] && i < 56) {
        text[i] = message[i];
        ++i;
    }
    while (i < 56)
        text[i++] = ' ';
    text[56] = 0;
    lot7p_draw_planar_text(184, 8, 0, 6, text, 0);
}
