// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* The planar map uses an 8-pixel mask per VGA byte. The first read
   fills the plane latches. Writes use the low byte of the span length. */
extern long lot7p_planar_height, lot7p_video_offset;
extern void lot7p_draw_vga_line(long, long, long, long, char);
#pragma aux lot7p_draw_vga_line modify exact [eax ebx ecx edx]
extern long mulscale(long, long, int);
#pragma aux mulscale = "imul ebx" "shrd eax,edx,cl" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern void setcolor16(long);
#pragma aux setcolor16 = "mov dx,0x3ce" "shl ax,8" "out dx,ax" parm [eax] modify exact [eax edx]
extern void koutp();
#pragma aux koutp = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern void vlin16first(long, long);
#pragma aux vlin16first = \
    "mov al,[edi]" \
    "mov eax,ecx" \
    "shr ecx,2" \
    "group4: mov [edi],al" \
    "mov [edi+80],al" \
    "mov [edi+160],al" \
    "mov [edi+240],al" \
    "add edi,320" \
    "loop group4" \
    "mov ecx,eax" \
    "and ecx,3" \
    "jz done" \
    "tail: mov [edi],al" \
    "add edi,80" \
    "loop tail" \
    "done:" \
    parm [edi] [ecx] modify exact [eax ecx esi edi]
extern void release_grid(void);
#pragma aux release_grid = "add esp,32" modify exact []
extern void lot7p_return_grid(void);
#pragma aux lot7p_return_grid aborts modify exact []

void lot7p_draw_map_grid(long x, long y, short angle, long zoom, short grid)
{
    long i, left, top, right, bottom, height, address;
    unsigned char mask;

    if (grid > 0) {
        top = 200UL - mulscale(y + 65536UL, zoom, 14);
        if (top < 0)
            top = 0;
        bottom = 200UL - mulscale(y - 65536UL, zoom, 14);
        if (bottom >= lot7p_planar_height)
            bottom = lot7p_planar_height - 1;

        if (top < lot7p_planar_height && bottom >= 0 && bottom >= top) {
            setcolor16(8);
            koutp(0x3ce, 8);
            address = ((top * 640 + lot7p_video_offset) >> 3) + 0xa0000;
            height = bottom - top + 1;
            mask = 0;
            left = 320UL - mulscale(x + 65536UL, zoom, 14);
            i = -65536;
            do {
                right = left;
                left = 320UL - mulscale((unsigned long)x - i, zoom, 14);
                if (left >= 640)
                    break;
                if (left >= 0) {
                    if ((left | 7) != (right | 7)) {
                        koutp(0x3cf, mask);
                        if ((right >> 3) >= 0 && (right >> 3) < 80)
                            vlin16first(address + (right >> 3), height);
                        mask = 0;
                    }
                    mask |= 1 << ((left & 7) ^ 7);
                }
                i += 2048 >> grid;
            } while (i <= 65536);
            if (i >= 65536 && left < 640)
                right = left;
            if (mask && (right >> 3) >= 0 && (right >> 3) < 80) {
                koutp(0x3cf, mask);
                vlin16first(address + (right >> 3), height);
            }
        }

        /* Horizontal rows use only the low 32 bits of the product. */
        left = mulscale(x + 65536UL, zoom, 14);
        right = mulscale(x - 65536UL, zoom, 14);
        height = 0x80000000UL;
        i = -65536;
        do {
            top = (long)(((unsigned long)y - i) * zoom) >> 14;
            if (top != height && top > -200 && top <= 200) {
                lot7p_draw_vga_line(320UL - left, 200 - top, 320UL - right, 200 - top, 8);
                height = top;
            }
            i += 2048 >> grid;
        } while (i <= 65536);
    }
    release_grid();
    lot7p_return_grid();
}
