// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See BUILDLIC.TXT for license info.
#include "vesa.h"

/* Initial video state follows the real-mode IPX callback.
 * Keep the packed, occasionally unaligned global fields in linker order. */
unsigned short video_alignment = 0;
unsigned video_dos_buffer_size = 1024;
unsigned video_dos_allocation = 0;
char *software_framebuffer = 0;
unsigned char vesa_probe_attempted = 0;
VesaEntry vesa_pm_set_window = 0;
VesaEntry vesa_pm_set_display_start = 0;
char permanentupdate = 0;
long current_vesa_bank = 0;
char moustat = 0;
char chainstat = 0;
long chainnumpages = 0;
long transarea = 0;
long totalarea = 0;
long beforedrawrooms = 1;
long stereofps = 0;
long current_brightness = 0;
unsigned char palette_lock = 255;
long art_tile_cache = 0;
long art_size = 0;
long art_cache_bytes = 0;

char pow2char[8] = {1, 2, 4, 8, 16, 32, 64, 128};
#define BIT(n) (1L << (n))
volatile long pow2long[32] = {
    BIT(0), BIT(1), BIT(2), BIT(3), BIT(4), BIT(5), BIT(6), BIT(7),
    BIT(8), BIT(9), BIT(10), BIT(11), BIT(12), BIT(13), BIT(14), BIT(15),
    BIT(16), BIT(17), BIT(18), BIT(19), BIT(20), BIT(21), BIT(22), BIT(23),
    BIT(24), BIT(25), BIT(26), BIT(27), BIT(28), BIT(29), BIT(30), 0x7fffffffL
};
#undef BIT

long smostwallcnt = -1;
long xdimen = -1;
char tablesloaded = 0;
long qsetmode = 0;
unsigned char *translucency_table = 0;
unsigned char paletteloaded = 0;
unsigned char coldist[8] = {0, 1, 2, 3, 4, 3, 2, 1};
long permhead = 0;
long permtail = 0;
short capture_sequence = 0;

/* PCX scanline headers use little-endian words. The initial screen
 * is 320 by 200, with one eight-bit plane and a 16-step grey ramp. */
#define WORD_LE(n) ((n) & 255), ((n) >> 8)
#define GREY(n) (8 * (n)), (8 * (n)), (8 * (n))
unsigned char pcx_header[128] = {
    10, 5, 1, 8, WORD_LE(0), WORD_LE(0), WORD_LE(319), WORD_LE(199),
    WORD_LE(320), WORD_LE(200),
    GREY(0), GREY(1), GREY(2), GREY(3), GREY(4), GREY(5), GREY(6), GREY(7),
    GREY(8), GREY(9), GREY(10), GREY(11), GREY(12), GREY(13), GREY(14), GREY(15),
    0, 1, WORD_LE(320)
};
#undef GREY
#undef WORD_LE
unsigned char capture_palette16[48] = {
    0, 0, 0,  0, 0, 42,  0, 42, 0,  0, 42, 42,
    42, 0, 0,  42, 0, 42,  42, 21, 0,  42, 42, 42,
    21, 21, 21,  21, 21, 63,  21, 63, 21,  21, 63, 63,
    63, 21, 21,  63, 21, 63,  63, 63, 21,  63, 63, 63
};
short editstatus = 0;
long picking_x = -1;
long shutdown_art_handle = -1;
unsigned char debug_tile_loads = 0;
long view_stack_depth = 0;
