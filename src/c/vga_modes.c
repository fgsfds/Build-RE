// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

extern long lot7p_mode_height, lot7p_mode_change, lot7p_video_offset, lot7p_planar_height;
extern void video_mode(unsigned);
#pragma aux video_mode = "int 10h" parm [eax] modify exact [eax]
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned vga_in(unsigned);
#pragma aux vga_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]
extern void clear_planes(long, long, long);
#pragma aux clear_planes = "mov dx,0x3ce" "shl ax,8" "out dx,ax" "mov ax,0xff08" \
    "out dx,ax" "shr ecx,5" "add edi,0xa0000" "rep stosd" \
    parm [edi] [eax] [ecx] modify exact [eax ecx edx edi]

#define CRTC(reg, value) do { vga_out(0x3d4, reg); vga_out(0x3d5, value); } while (0)
#define PLANES(reg) do { vga_out(0x3ce, reg); vga_out(0x3cf, 15); } while (0)

void lot7p_set_vga_350(void)
{
    if (lot7p_mode_height != 350) {
        if (lot7p_mode_change)
            lot7p_mode_change = 1;
        video_mode(0x10);
        lot7p_video_offset = 0;
        lot7p_planar_height = 350;
        CRTC(12, lot7p_video_offset >> 11);
        PLANES(0);
        PLANES(1);
        clear_planes(0, 0, 640 * 350);
    }
    lot7p_mode_height = 350;
}

/* Split the 480-line display after row 335. The low 144 rows occupy
   the start of VGA memory. The map page follows them. */
void lot7p_set_vga_480_split(void)
{
    if (lot7p_mode_height != 480) {
        if (lot7p_mode_change)
            lot7p_mode_change = 1;
        video_mode(0x12);
        CRTC(24, 79);
        CRTC(7, (vga_in(0x3d5) & 0xef) | 0x10);
        CRTC(9, vga_in(0x3d5) & 0xbf);
        lot7p_video_offset = 640 * 144;
        CRTC(12, lot7p_video_offset >> 11);
        PLANES(0);
        PLANES(1);
        clear_planes(0, 8, 640 * 144);
        clear_planes(80 * 144, 0, 640 * 336);
        lot7p_video_offset = 640 * 144;
        lot7p_planar_height = 336;
    }
    lot7p_mode_height = 480;
}

void lot7p_clear_planar_screen(void)
{
    long address = lot7p_video_offset >> 3;
    if (lot7p_mode_height == 350)
        clear_planes(address, 0, 640 * 350);
    else if (lot7p_mode_height == 480)
        clear_planes(address, 0, 640 * 336);
}
