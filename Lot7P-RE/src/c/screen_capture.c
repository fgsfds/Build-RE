// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "artio.h"
#include "engtabs.h"

extern long lot7p_video_offset, lot7p_mode_height;
extern void vga_out(unsigned, unsigned);
#pragma aux vga_out = "out dx,al" parm [edx] [eax] modify exact [eax edx]
extern unsigned vga_in(unsigned);
#pragma aux vga_in = "in al,dx" parm [edx] value [eax] modify exact [eax edx]
extern long lot7p_return_pixel(long);
#pragma aux lot7p_return_pixel aborts parm [eax] modify exact []

/* The planar read uses EDI for the aperture and zero-extends each
   sample in EAX before applying the bit mask. */
extern volatile unsigned char *plane_address(volatile unsigned char *);
#pragma aux plane_address = parm [edi] value [edi] modify exact []
extern int pixel_byte(int);
#pragma aux pixel_byte = parm [eax] value [eax] modify exact []

#define PIXEL(p) (*plane_address((volatile unsigned char *)((unsigned long)(p) + 0xa0000)))
#define BIT(p) ((pixel_byte(PIXEL(p)) & mask) > 0)

long lot7p_read_planar_pixel(long p)
{
    long mask, color, address;

    mask = 1L << ((p & 7) ^ 7);
    address = (unsigned long)p + lot7p_video_offset;
    /* The bottom 144 lines of the tall mode restart at aperture zero. */
    if (lot7p_mode_height == 480 && p >= 640 * 336)
        p -= 640 * 336;
    else
        p = address;
    p >>= 3;
    vga_out(0x3ce, 4);
    vga_out(0x3cf, 0);
    color = BIT(p);
    vga_out(0x3cf, 1);
    color += BIT(p) << 1;
    vga_out(0x3cf, 2);
    color += BIT(p) << 2;
    vga_out(0x3cf, 3);
    color += BIT(p) << 3;
    return lot7p_return_pixel(color);
}

struct capture_name { char text[13]; };
extern const struct capture_name lot7p_capture_name;
extern short lot7p_capture_number;
extern unsigned char lot7p_pcx_header[128], lot7p_effect_remap[4096], lot7p_planar_palette[48];
extern long lot7p_video_page;
extern unsigned char *lot7p_linear_framebuffer;
extern int lot7p_write_handle(int, const void *, unsigned);
#pragma aux lot7p_write_handle modify exact [eax edx ebx]

/* ESI holds the byte count through both the RLE and palette loops.
   The writer drops its scan state before entering the ART loader exit. */
extern int queued_bytes(int);
#pragma aux queued_bytes = parm [esi] value [esi] modify exact []
extern int release_capture(int);
#pragma aux release_capture = "add esp,32" parm [eax] value [eax] modify exact []
extern int lot7p_return_capture(int);
#pragma aux lot7p_return_capture aborts parm [eax] modify exact []

#define HEIGHT lot7p_mode_height
#define HEADER lot7p_pcx_header
#define BUFFER lot7p_effect_remap
#define LINEAR lot7p_setup[0]
#define SELECT_PLANE(p) do { vga_out(0x3ce, 4); vga_out(0x3cf, (p) & 3); } while (0)
#define QUEUE(value) do { \
    BUFFER[used++] = (value); \
    if (used == 256) { \
        if (lot7p_write_handle(file, BUFFER, used) < used) \
            goto failed; \
        used = 0; \
    } \
} while (0)

int lot7p_save_pcx(void)
{
    volatile unsigned char *ptr;
    long file, i, used, p, next, length;
#pragma pack(4)
    struct {
        struct capture_name name;
        long width;
        long color;
        volatile unsigned char *following;
        long size;
    } scan;
#pragma pack()
    int result;

    scan.name = lot7p_capture_name;
    scan.name.text[6] = lot7p_capture_number / 10 + '0';
    scan.name.text[7] = lot7p_capture_number % 10 + '0';
    ++lot7p_capture_number;
    file = lot7p_open_handle(scan.name.text, 0x261, 0x80);
    if (file == -1) {
        result = -1;
        goto undo;
    }

    if (HEIGHT == 200) {
        HEADER[8] = 63;
        HEADER[9] = 1;
        HEADER[10] = 199;
        HEADER[11] = 0;
        HEADER[12] = 64;
        HEADER[13] = 1;
        HEADER[14] = 200;
        HEADER[15] = 0;
        HEADER[66] = 64;
        HEADER[67] = 1;
    } else {
        HEADER[8] = 127;
        HEADER[9] = 2;
        HEADER[10] = (HEIGHT - 1) & 255;
        HEADER[11] = ((HEIGHT - 1) >> 8) & 255;
        HEADER[12] = 128;
        HEADER[13] = 2;
        HEADER[14] = HEIGHT & 255;
        HEADER[15] = (HEIGHT >> 8) & 255;
        HEADER[66] = 128;
        HEADER[67] = 2;
    }
    /* The original only checks writes after the header. */
    lot7p_write_handle(file, HEADER, 128);

    if (HEIGHT == 200) {
        if (!LINEAR)
            ptr = (unsigned char *)(0xa0000 + ((unsigned long)lot7p_video_page << 14));
        else
            ptr = lot7p_linear_framebuffer;
        scan.size = 320 * 200;
        scan.width = 320;
    } else {
        scan.size = ((unsigned long)HEIGHT * 5) << 7;
        scan.width = 640;
    }
    /* Reuse the effect remap table for the 256-byte output buffer.
       Look ahead before testing the end of the image. A run ends at
       the scanline boundary or after 63 equal pixels. */
    used = queued_bytes(0);
    p = 0;
    while (p < scan.size) {
        vga_out(0x61, vga_in(0x61) | 3);
        if (HEIGHT == 200) {
            scan.following = ptr + 1;
            if (!LINEAR) {
                SELECT_PLANE(p);
                scan.color = *ptr;
                ++p;
                if (!(p & 3))
                    ptr = scan.following;
            } else {
                scan.color = *ptr;
                ++p;
                ++ptr;
            }
        } else {
            scan.color = lot7p_read_planar_pixel(p);
            ++p;
        }
        length = 1;
        if (HEIGHT == 200) {
            if (!LINEAR)
                SELECT_PLANE(p);
            next = *ptr;
        } else {
            next = lot7p_read_planar_pixel(p);
        }
        while (next == scan.color && p < scan.size && length < 63 && p % scan.width != 0) {
            ++length;
            if (HEIGHT == 200) {
                if (!LINEAR) {
                    ++p;
                    if (!(p & 3))
                        ++ptr;
                    SELECT_PLANE(p);
                    next = *ptr;
                } else {
                    ++p;
                    ++ptr;
                    next = *ptr;
                }
            } else {
                ++p;
                next = lot7p_read_planar_pixel(p);
            }
        }
        vga_out(0x61, vga_in(0x61) & 0xfc);
        if (length > 1 || scan.color >= 0xc0) {
            BUFFER[used++] = length | 0xc0;
            if (used == 256) {
                if (lot7p_write_handle(file, BUFFER, used) < used) {
failed:
                    lot7p_close_handle(file);
                    result = -1;
undo:
                    --lot7p_capture_number;
                    goto done;
                }
                used = 0;
            }
        }
        QUEUE(scan.color);
    }
    QUEUE(12);
    if (HEIGHT == 200) {
        vga_out(0x3c7, 0);
        i = 0;
        do {
            QUEUE(vga_in(0x3c9) << 2);
        } while (++i < 768);
    } else {
        i = 0;
        /* Component zero always comes from the 16-color palette. */
        goto palette_byte;
        do {
            unsigned char component;
            if (i < 48) {
palette_byte:
                component = lot7p_planar_palette[i] << 2;
            } else
                component = 0;
            QUEUE(component);
        } while (++i < 768);
    }
    if (used > 0 && lot7p_write_handle(file, BUFFER, used) < used)
        goto failed;
    lot7p_close_handle(file);
    result = 0;
done:
    return lot7p_return_capture(release_capture(result));
}
