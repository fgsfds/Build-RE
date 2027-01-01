/* Link-only renderer storage. The startup build supplies the shared game
 * state, main and the timer callback. Do not run either trial image. */
#include "bgeom.h"
#include "bsprite.h"
#include "vesa.h"
#include "buildmsg.h"

#ifndef WITH_MENUS
sectortype sector[1024];
walltype wall[8192];
spritetype sprite[4096], tsprite[1024];
#endif
spritetype tempsprite;
#ifndef WITH_MENUS
short numsectors, numwalls;
#endif
short globalcursectnum;
/* Index 1024 heads the unused list in each of the two sprite chains. */
#ifndef WITH_MENUS
short headspritesect[1025], headspritestat[1025];
short prevspritesect[4096], nextspritesect[4096];
short prevspritestat[4096], nextspritestat[4096];
#endif
long map_version;
char tablesloaded;
short clipsectnum, clipsectorlist[1024], scan_sector_stack[1024], scan_sector_depth;
#ifdef WITH_MENUS
short editstatus, clipnum, clipobjectval[512], hitwalls[4];
long clipx1[512], clipx2[512], clipy1[512], clipy2[512];
#endif
short bunchfirst[2048], bunchlast[2048], thewall[2048], scan_sector[2048], p2[2048];
short numhits, numscans, numbunches, maskwall[2048], maskwallcnt, smostcnt;
short smost[51200], smoststart[2048];
long smostwall[2048], smostwallcnt;
char smostwalltype[2048];
#ifndef WITH_MENUS
char gotsector[128];
#endif
char showinvisibility;
#ifndef WITH_MENUS
char automapping;
char show2dsector[128], show2dwall[1024], show2dsprite[512];
long spritesortcnt;
#endif
long spritesx[1024], spritesy[1024], picking_x, searchy;
short searchit, searchsector, searchstat, searchwall;
long xb1[2048], xb2[2048], rx1[2048], ry1[2048], rx2[2048], ry2[2048];
long scan_left_depth[2048], scan_right_depth[2048];
long rxi[8], ryi[8], rzi[8], rxi2[8], ryi2[8], rzi2[8], xsi[8], ysi[8];

long globalposx, globalposy, globalposz, globalhoriz, globaluclip, globaldclip;
long cosglobalang, singlobalang;
#ifndef WITH_MENUS
long visibility, parallaxvisibility;
#endif
long totalarea;
long globalvisibility, globalhisibility, globalpisibility, globalcisibility, globvis;
long globalorientation, globalpal, globalshade, globalyscale, globalbufplc;
long globalx, globalx1, globalx2, globalx3, globaly, globaly1, globaly2, globaly3;
long globalz, globalzd, globalzx, globalxpanning, globalypanning;
short globalang, globalpicnum, globalshiftval;
#ifndef WITH_MENUS
short sintable[2048], radarang[1280];
#endif
long asm1, asm2, asm3, asm4, ebpbak, espbak, fpuasm, reciptable[2048], slopalookup[2048], pow2long[32];
#ifndef WITH_MENUS
unsigned short sqrtable[2048];
#endif
char globalpolytype, pow2char[9];
#ifndef WITH_MENUS
char parallaxtype;
long parallaxyoffs;
#endif
long parallaxyscale, sky_values[1600], sky_columns[1600];
#ifndef WITH_MENUS
short pskyoff[256], pskybits_fate;
#endif
short column_angles[1600];

#ifndef WITH_MENUS
long xdim, ydim;
#endif
long xdimen, ydimen, xdimenrecip, xdimenscale, xdimscale, halfxdimen;
long xyaspect;
#ifndef WITH_MENUS
long yxaspect, windowx1, windowy1, windowx2, windowy2;
#endif
long ylookup[1201], lastx[1200], horizycent, *horizlookup, *horizlookup2;
short umost[1600], dmost[1600], startumost[1600], startdmost[1600];
short uplc[1600], dplc[1600], uwall[1600], dwall[1600], *dotp1[1200], *dotp2[1200];
long swall[1600], lwall[1600], vplce[4], vince[4], bufplce[4], palookupoffse[4];
char *palookup[256], *current_palookup, tile_x_shift, tile_y_shift;
#ifndef WITH_MENUS
short numpalookups;
#endif
short mirror_sector;
long mirror_row, mirror_z, transarea, current_brightness;
unsigned char brightness_table[16][64];

#ifndef WITH_MENUS
long picanm[4096], waloff[4096];
#endif
long art_tile_offsets[4096], loaded_art_number;
#ifndef WITH_MENUS
short tilesizx[4096], tilesizy[4096];
#endif
unsigned char art_tile_file[4096], walock[4096], picsiz[4096], debug_tile_loads;
char gotpic[512], art_filename[16];
long shutdown_art_handle, art_file_position, art_file_count, art_header_version;
long art_header_total_tiles, art_size, art_cache_bytes, art_tile_cache;
#ifndef WITH_MENUS
long totalclock, totalclocklock;
#endif
long beforedrawrooms, stereofps, stereopage, stereowidth;
#ifndef WITH_MENUS
long qsetmode;
#endif
long ydim16, ooption0, chainnumpages, frameplace, chainplace, pageoffset;
long viewoffset, display_page_bytes, current_vesa_bank, skip_bank_switch;
long linear_framebuffer_enabled, use_software_framebuffer, source_rows[1200];
unsigned long screen, linear_page_addresses[64];
PageOffset page_offsets[64];
VesaEntry vesa_pm_set_window, vesa_pm_set_display_start;
long bank_shift, video_width, video_height, video_pitch, video_page_count;
unsigned char draw_single_page_sprite, vesa_probe_attempted;
VesaController vesa_controller_info;
short vesa_mode_list[512];
void __far *framebuffer;
char *mapped_video_base;
unsigned video_dos_buffer_size, video_dos_allocation, video_dos_segment;
typedef void (*ExitCallback)(void);
#ifndef WITH_MENUS
ExitCallback exit_callbacks[32], atexit_hook;
int exit_callback_count;
#endif
char chainstat;
struct EngineMessage kensmessage;
char textfont[2048], smalltextfont[2048], tempbuf[16384];
unsigned char pcx_header[128], capture_palette16[48];
short capture_sequence;
short highlightcnt, pointhighlight, linehighlight;
long view_left_scaled, view_right_scaled, view_top_scaled, view_bottom_scaled;
long view_stack_depth, saved_window_top[4], saved_window_right[4];
long saved_window_left[4], saved_window_bottom[4], saved_tile_width[4], saved_tile_height[4];
long saved_stereo_mode[4], saved_video_backend[4], saved_frameplace[4], saved_chainstat[4];
short saved_startumost[1600], saved_startdmost[1600];

/* Permanent sprite ring shared by the rotation and presentation code. */
typedef struct {
    long x, y, z;
    short angle, tile;
    signed char shade;
    unsigned char palette, flags, pagesleft;
    long x1, y1, x2, y2;
} PermanentSprite;
typedef char CheckPermanentSprite[sizeof(PermanentSprite) == 36 ? 1 : -1];
PermanentSprite permfifo[512];
long permhead, permtail, numpages, page;
unsigned char video_backend;

long stereopixelwidth, chainsiz, lastageclock;
#ifndef WITH_MENUS
long numframes;
unsigned char palette[768];
#endif
unsigned char coldist[8], colhere[125], colhead[1000];
long colnext[256], colscan[27], rdist[129], gdist[129], bdist[129];
char permanentlock, paletteloaded;
unsigned char *translucency_table;

#ifndef WITH_MENUS
void faketimerhandler(void) {}

extern void drawrooms(long, long, long, short, long, short);
extern void drawmasks(void);
int main(void)
{
    drawrooms(0, 0, 0, 0, 0, 0);
    drawmasks();
    return 0;
}
#endif
