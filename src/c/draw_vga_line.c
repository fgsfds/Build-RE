// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* The 640-wide planar display uses a byte address for vertical and
   horizontal spans, but a bit address for diagonal stepping. */
extern long lot7p_planar_height, lot7p_video_offset;
extern void setcolor16(long);
#pragma aux setcolor16 = "mov dx,0x3ce" "shl ax,8" "out dx,ax" parm [eax] modify exact [eax edx]
extern void koutp();
#pragma aux koutp = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern long first_byte(long);
#pragma aux first_byte = parm nomemory [esi] value [esi] modify exact nomemory []
extern long left_mask(long);
#pragma aux left_mask = parm nomemory [eax] value [eax] modify exact nomemory []
/* Preserve the column in ECX across the VGA mask-index write. */
extern long mask_register(long, long, long);
#pragma aux mask_register = "out dx,al" parm [edx] [eax] [ecx] value [ecx] modify exact [eax edx]
extern void vlin16(long, long);
#pragma aux vlin16 = "mov esi,edi" "column: movsb" "add edi,79" "add esi,79" "loop column" \
    parm [edi] [ecx] modify exact [ecx esi edi]
extern long readpixel(long);
#pragma aux readpixel = "xor eax,eax" "mov al,[edi]" parm [edi] value [eax] modify exact [eax edi]
extern void drawpixel(long, long);
#pragma aux drawpixel = "mov [edi],al" parm [edi] [eax] modify exact []
extern long clearbufbyte(long, long);
#pragma aux clearbufbyte = "mov eax,ecx" "shr ecx,2" "rep stosd" "mov ecx,eax" \
    "and ecx,3" "rep stosb" "mov eax,edi" parm [edi] [ecx] value [eax] modify exact [eax ecx edi]
extern void drawpixel16(long);
#pragma aux drawpixel16 = \
    "mov cx,di" \
    "and cl,7" \
    "xor cl,7" \
    "mov ah,1" \
    "shl ah,cl" \
    "mov dx,0x3ce" \
    "mov al,8" \
    "out dx,ax" \
    "shr edi,3" \
    "mov al,[edi+0xa0000]" \
    "mov [edi+0xa0000],al" \
    parm [edi] modify exact [eax ecx edx edi]
extern void release_line(void);
#pragma aux release_line = "add esp,36" modify exact []
extern void lot7p_return_grid(void);
#pragma aux lot7p_return_grid aborts modify exact []

/* Interpolation uses the signed low 32 bits of each product. */
#define PRODUCT(a,b) ((long)((unsigned long)(a) * (b)))
#define OFFSCREEN ((x1 < 0 && x2 < 0) || (x1 >= 640 && x2 >= 640) || \
                   (y1 < 0 && y2 < 0) || (y1 >= lot7p_planar_height && y2 >= lot7p_planar_height))

void lot7p_draw_vga_line(long x1, long y1, long x2, long y2, char color)
{
    long i, dx, dy, p, pinc, d;
    unsigned char rmask, lmask;

    if (OFFSCREEN)
        goto done;
    setcolor16(color);
    if (x1 == x2) {
        if (y2 < y1) {
            i = y1; y1 = y2; y2 = i;
        }
        if (y1 < 0) y1 = 0;
        if (y2 >= lot7p_planar_height) y2 = lot7p_planar_height - 1;
        dy = y2 - y1 + 1;
        p = ((((y1 * 5) << 7) + x1 + lot7p_video_offset) >> 3) + 0xa0000;
        i = mask_register(0x3ce, 8, x1);
        koutp(0x3cf, 1 << ((i & 7) ^ 7));
        vlin16(p, dy);
        goto done;
    }
    if (y1 == y2) {
        long first, last;
        if (x2 < x1) {
            i = x1; x1 = x2; x2 = i;
        }
        if (x1 < 0) x1 = 0;
        if (x2 >= 640) x2 = 639;
        lmask = 0xff >> (x1 & 7);
        rmask = 0xff80 >> (x2 & 7);
        p = ((y1 * 640 + x1 + lot7p_video_offset) >> 3) + 0xa0000;
        koutp(0x3ce, 8);
        first = first_byte(x1 | 7);
        last = x2 | 7;
        if (first == last) {
            koutp(0x3cf, rmask & left_mask(lmask));
            drawpixel(p, readpixel(p));
            goto done;
        }
        koutp(0x3cf, lmask);
        drawpixel(p, readpixel(p));
        p++;
        koutp(0x3cf, 0xff);
        dx = ((last - first) >> 3) - 1;
        if (dx > 0) p = clearbufbyte(p, dx);
        koutp(0x3cf, rmask);
        drawpixel(p, readpixel(p));
        goto done;
    }

    /* Clip each endpoint before selecting the major axis. */
    if (x1 < 0 && x1 != x2) {
        y1 -= PRODUCT(y2 - y1, x1) / (x2 - x1);
        x1 = 0;
    }
    if (x2 < 0 && x1 != x2) {
        y2 -= PRODUCT(y2 - y1, x2) / (x2 - x1);
        x2 = 0;
    }
    if (y1 < 0 && y1 != y2) {
        x1 -= PRODUCT(x2 - x1, y1) / (y2 - y1);
        y1 = 0;
    }
    if (y2 < 0 && y1 != y2) {
        x2 -= PRODUCT(x2 - x1, y2) / (y2 - y1);
        y2 = 0;
    }
    if (x1 >= 640 && x1 != x2) {
        y1 += PRODUCT(639 - x1, y2 - y1) / (x2 - x1);
        x1 = 639;
    }
    if (x2 >= 640 && x1 != x2) {
        y2 += PRODUCT(y2 - y1, 639 - x2) / (x2 - x1);
        x2 = 639;
    }
    if (y1 >= lot7p_planar_height && y1 != y2) {
        x1 += PRODUCT(lot7p_planar_height - 1 - y1, x2 - x1) / (y2 - y1);
        y1 = lot7p_planar_height - 1;
    }
    if (y2 >= lot7p_planar_height && y1 != y2) {
        x2 += PRODUCT(x2 - x1, lot7p_planar_height - 1 - y2) / (y2 - y1);
        y2 = lot7p_planar_height - 1;
    }
    if (OFFSCREEN)
        goto done;

    dx = (x2 > x1 ? x2 - x1 : x1 - x2) + 1;
    dy = (y2 > y1 ? y2 - y1 : y1 - y2) + 1;
    if (dx >= dy) {
        if (x2 < x1) {
            i = x1; x1 = x2; x2 = i;
            i = y1; y1 = y2; y2 = i;
        }
        p = y1 * 640 + x1 + lot7p_video_offset;
        d = 0;
        if (y2 > y1) pinc = 640; else pinc = -640;
        for (i = dx; i > 0; i--) {
            drawpixel16(p);
            d += dy;
            if (d >= dx) {
                d -= dx;
                p += pinc;
            }
            p++;
        }
    }
    if (dx < dy) {
        if (y2 < y1) {
            i = x1; x1 = x2; x2 = i;
            i = y1; y1 = y2; y2 = i;
        }
        p = y1 * 640 + x1 + lot7p_video_offset;
        d = 0;
        if (x2 > x1) pinc = 1; else pinc = -1;
        for (i = dy; i > 0; i--) {
            drawpixel16(p);
            d += dx;
            if (d >= dy) {
                d -= dy;
                p += pinc;
            }
            p += 640;
        }
    }
done:
    release_line();
    lot7p_return_grid();
}
