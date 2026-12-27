// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

/* Select the frontmost wall group, draw it and replace it with
   the last group. The stereo path changes the eye before scanning. */
extern int lot7p_diagnostic_stage, lot7p_current_palette;
extern long lot7p_view_x, lot7p_view_y, lot7p_view_z, lot7p_view_center_y;
extern long lot7p_view_cos, lot7p_view_sin, lot7p_unscaled_horizon;
extern short lot7p_view_angle, *lot7p_view_sector, lot7p_sine[2048];
extern volatile unsigned long lot7p_tick;
extern long lot7p_animation_tick, lot7p_view_width, lot7p_width_ratio;
extern long lot7p_mode_change, lot7p_pan_step, lot7p_pan_distance;
extern long lot7p_copy_page, lot7p_requested_mode;
extern volatile unsigned char lot7p_input_state[256];
extern unsigned long lot7p_shade_tables[16];
extern short lot7p_sector_count;
extern unsigned char lot7p_visited_sectors[1024], lot7p_effect_remap[4096];
extern long lot7p_initial_upper[320], lot7p_initial_lower[320];
extern int lot7p_clip_upper[320], lot7p_clip_lower[320];
extern long lot7p_column_depth[320];
extern short lot7p_open_columns, lot7p_scan_count, lot7p_wall_group_count;
extern short lot7p_masked_scan_count, lot7p_occlusion_count, lot7p_saved_clip_count;
extern long lot7p_visible_sprite_count;
extern unsigned char lot7p_record_walls, lot7p_wall_visibility[512];
extern short lot7p_group_first[], lot7p_group_last[], lot7p_next_scan[], lot7p_scan_wall[];

extern void lot7p_set_shade_table(unsigned long);
#pragma aux lot7p_set_shade_table modify exact [eax]
extern void lot7p_update_sector(long, long, short *);
extern void lot7p_scan_visible_sectors(short);
extern long lot7p_compare_wall_groups(short, short);
extern void lot7p_draw_wall_group(short);
extern void lot7p_draw_portal_walls(short);
extern long mulscale(long, long, int);
#pragma aux mulscale = "imul ebx" "shrd eax,edx,cl" parm [eax] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern void clearbuf(void *, long, long);
#pragma aux clearbuf = "rep stosd" parm [edi] [ecx] [eax] modify exact [edi ecx eax]
extern void copybuf(const void *, void *, long);
#pragma aux copybuf = "rep movsd" parm [esi] [edi] [ecx] modify exact [esi edi ecx]

/* The palette setup uses the first 256 bytes of this scratch buffer.
   Here it holds one byte per wall group, cleared in whole dwords. */
#define COMPARED lot7p_effect_remap
#define KEY(k) lot7p_input_state[k]

void lot7p_draw_rooms(long x, long y, long z, short angle, long horizon, short *sector)
{
    long i, front, order, scan;

    lot7p_diagnostic_stage = 1;
    lot7p_view_x = x;
    lot7p_view_y = y;
    lot7p_view_z = z;
    lot7p_view_center_y = horizon;
    lot7p_view_angle = angle & 2047;
    lot7p_view_sector = sector;
    lot7p_animation_tick = lot7p_tick;
    lot7p_view_cos = lot7p_sine[(lot7p_view_angle + 512) & 2047];
    lot7p_view_sin = lot7p_sine[lot7p_view_angle & 2047];
    lot7p_unscaled_horizon = horizon;
    if (lot7p_view_width != 320)
        lot7p_view_center_y = mulscale(horizon - 100, lot7p_width_ratio, 16) + 100;

    /* Shift with the bracket keys changes the display panning step.
       The brackets alone change the eye separation. */
    if (lot7p_mode_change) {
        if ((KEY(42) | KEY(54)) > 0) {
            if (KEY(26) > 0) --lot7p_pan_step;
            if (KEY(27) > 0) ++lot7p_pan_step;
        } else {
            if (KEY(26) > 0) lot7p_pan_distance -= 512;
            if (KEY(27) > 0) lot7p_pan_distance += 512;
        }
        if (!lot7p_copy_page) {
            lot7p_view_x += mulscale(lot7p_view_sin, lot7p_pan_distance, 24);
            lot7p_view_y -= mulscale(lot7p_view_cos, lot7p_pan_distance, 24);
            if (lot7p_requested_mode == 6) {
                lot7p_current_palette = 14;
                lot7p_set_shade_table(lot7p_shade_tables[14]);
            }
        } else {
            lot7p_view_x -= mulscale(lot7p_view_sin, lot7p_pan_distance, 24);
            lot7p_view_y += mulscale(lot7p_view_cos, lot7p_pan_distance, 24);
            if (lot7p_requested_mode == 6) {
                lot7p_current_palette = 15;
                lot7p_set_shade_table(lot7p_shade_tables[15]);
            }
        }
    }

    clearbuf(lot7p_visited_sectors, (lot7p_sector_count + 3) >> 2, 0);
    copybuf(lot7p_initial_upper, lot7p_clip_upper, lot7p_view_width);
    copybuf(lot7p_initial_lower, lot7p_clip_lower, lot7p_view_width);
    clearbuf(lot7p_column_depth, lot7p_view_width, 0x7fffffff);
    lot7p_update_sector(lot7p_view_x, lot7p_view_y, lot7p_view_sector);
    lot7p_open_columns = lot7p_view_width;
    lot7p_scan_count = 0;
    lot7p_wall_group_count = 0;
    lot7p_masked_scan_count = 0;
    lot7p_occlusion_count = 0;
    lot7p_saved_clip_count = 0;
    lot7p_visible_sprite_count = 0;
    lot7p_scan_visible_sectors(*lot7p_view_sector);
    while (lot7p_wall_group_count > 0 && lot7p_open_columns > 0) {
        lot7p_diagnostic_stage = 2;
        clearbuf(COMPARED, (lot7p_wall_group_count + 3) >> 2, 0);
        COMPARED[0] = 1;
        front = 0;
        for (i = 1; i < lot7p_wall_group_count; ++i) {
            order = lot7p_compare_wall_groups(i, front);
            if (order >= 0)
                COMPARED[i] = 1;
            if (order == i) {
                COMPARED[front] = 1;
                front = i;
            }
        }
        /* Revisit groups that could not be ordered against an earlier
           candidate. A new front group restarts the comparison. */
        for (i = 0; i < lot7p_wall_group_count; ++i) {
            if (COMPARED[i])
                continue;
            order = lot7p_compare_wall_groups(i, front);
            if (order >= 0)
                COMPARED[i] = 1;
            if (order == i) {
                COMPARED[front] = 1;
                front = i;
                i = 0;
            }
        }
        lot7p_diagnostic_stage = 1;
        lot7p_draw_wall_group(front);
        lot7p_draw_portal_walls(front);
        if (lot7p_record_walls == 1) {
            /* Mark every wall in this chain on the automap. */
            scan = lot7p_group_first[front];
            do {
                i = lot7p_scan_wall[scan];
                lot7p_wall_visibility[i >> 3] |= 1 << (i & 7);
                scan = lot7p_next_scan[scan];
            } while (scan != -1);
        }
        --lot7p_wall_group_count;
        lot7p_group_first[front] = lot7p_group_first[lot7p_wall_group_count];
        lot7p_group_last[front] = lot7p_group_last[lot7p_wall_group_count];
    }
    lot7p_diagnostic_stage = 0;
}
