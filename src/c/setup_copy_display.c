// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern int lot7p_set_vesa_mode(short);
#pragma aux lot7p_set_vesa_mode modify exact [eax]
extern const char lot7p_video_mode_error[];
/* Transfer with the message on the stack to the common print/exit
   sequence within display initialization. */
extern void lot7p_report_mode_error(const char *);
#pragma aux lot7p_report_mode_error aborts parm caller [] modify exact []
extern void video_mode(unsigned);
#pragma aux video_mode = "int 10h" parm [eax] modify exact [eax]
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned vga_in(unsigned);
#pragma aux vga_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]

#define CRTC(reg, value) do { vga_out(0x3d4, reg); vga_out(0x3d5, value); } while (0)

void lot7p_setup_copy_display(void)
{
    video_mode(0x13);
    if (lot7p_set_vesa_mode(0x101) == -1)
        lot7p_report_mode_error(lot7p_video_mode_error);

    /* Unlock protected CRTC registers, then set vertical timing. */
    vga_out(0x3d4, 0x11);
    vga_out(0x3d5, vga_in(0x3d5) & 0x7f);
    CRTC(0x06, 0xbf);
    CRTC(0x07, 0x1f);
    CRTC(0x10, 0x9c);
    CRTC(0x11, 0x0e);
    CRTC(0x12, 0x8f);
    CRTC(0x15, 0x96);
    CRTC(0x16, 0xb9);
    CRTC(0x09, 0x41);

    /* Disable chain four and switch the CRTC to byte addressing. */
    vga_out(0x3c4, 4);
    vga_out(0x3c5, 6);
    CRTC(0x14, 0);
    CRTC(0x17, 0xe3);
}
