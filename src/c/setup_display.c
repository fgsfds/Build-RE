// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Switch to the 200-line view. Modes 5 and 6 use a copy buffer and
   retime PIT channel zero. The other paths clear VGA memory directly. */
extern long lot7p_mode_height, lot7p_mode_change;
extern long lot7p_copy_flags, lot7p_copy_phase, lot7p_copy_page;
extern unsigned char lot7p_setup[6];
extern long lot7p_requested_mode;
extern unsigned char lot7p_rgb_palette[768];
extern void lot7p_setup_copy_display(void);
extern long lot7p_measure_retrace(void);
extern void lot7p_setup_effect_palette(void);

extern void video_mode(unsigned);
#pragma aux video_mode = "int 10h" parm [eax] modify exact [eax]
extern unsigned vga_in(unsigned);
#pragma aux vga_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern void clear_display(unsigned, unsigned, unsigned);
#pragma aux clear_display = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx eax]
extern void lot7p_return_five(void);
#pragma aux lot7p_return_five aborts modify exact []

#define CRTC(reg, value) do { vga_out(0x3d4, reg); vga_out(0x3d5, value); } while (0)
#define DRAW_MODE lot7p_setup[0]

/* Keep DX live while promoting the palette byte in AL. No instructions. */
extern unsigned char dac_channel(unsigned char, unsigned);
#pragma aux dac_channel = parm [al] [edx] value [al] modify exact []

void lot7p_setup_display(void)
{
    long i;

    if (lot7p_mode_height != 200) {
        video_mode(0x13);
        if (lot7p_requested_mode == 5 || lot7p_requested_mode == 6) {
            lot7p_setup_copy_display();
            vga_out(0x43, 0x34);
            vga_out(0x40, 0xff);
            vga_out(0x40, 0xff);
            lot7p_mode_change = lot7p_measure_retrace();
            vga_out(0x43, 0x34);
            vga_out(0x40, lot7p_mode_change & 255);
            vga_out(0x40, lot7p_mode_change >> 8);
            lot7p_copy_flags = 0;
            lot7p_copy_phase = 0;
            lot7p_copy_page = 0;
            if (lot7p_requested_mode == 6)
                lot7p_setup_effect_palette();
            else {
                vga_out(0x3c8, 0);
                i = 0;
                do {
                    vga_out(0x3c9, dac_channel(lot7p_rgb_palette[i], 0x3c9));
                } while (++i < 768);
            }
        } else {
            if (DRAW_MODE == 0) {
                vga_out(0x3c4, 4);
                vga_out(0x3c5, 6);
                CRTC(0x14, 0);
                CRTC(0x17, 0xe3);
                vga_out(0x3c4, 2);
                vga_out(0x3c5, 15);
                clear_display(0xa0000, 0x4000, 0);
            }
            if (DRAW_MODE == 2) {
                i = 0;
                do {
                    vga_out(0x3cd, i);
                    clear_display(0xa0000, 16000, 0);
                } while (++i < 4);
            }
            if (DRAW_MODE == 3) {
                vga_out(0x3ce, 15);
                vga_out(0x3cf, 5);
                CRTC(0x29, 0x85);
                vga_out(0x3c4, 6);
                vga_out(0x3c5, 0x48);
                CRTC(0x2f, 0);
                i = 0;
                do {
                    vga_out(0x3ce, 9);
                    vga_out(0x3cf, i << 4);
                    clear_display(0xa0000, 16000, 0);
                } while (++i < 4);
            }
            if (DRAW_MODE == 4) {
                CRTC(0x38, 0x48);
                CRTC(0x39, 0xa5);
                CRTC(0x31, vga_in(0x3d5) | 9);
                i = 0;
                do {
                    CRTC(0x35, i);
                    clear_display(0xa0000, 16000, 0);
                } while (++i < 4);
            }
            vga_out(0x3c8, 0);
            i = 0;
            do {
                vga_out(0x3c9, dac_channel(lot7p_rgb_palette[i], 0x3c9));
            } while (++i < 768);
        }
    }
    lot7p_mode_height = 200;
    lot7p_return_five();
}
