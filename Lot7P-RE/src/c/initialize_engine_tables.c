// "Build Engine & Tools" Copyright (c) 1993-1997 Ken Silverman
// Ken Silverman's official web site: "http://www.advsys.net/ken"
// See the included license file "BUILDLIC.TXT" for license info.
// This file has been modified from Ken Silverman's original release

#include "artio.h"
#include "engtabs.h"

extern unsigned char lot7p_tables_ready;
extern const char lot7p_tables_filename[], lot7p_setup_filename[];
extern short lot7p_sine[2048];
extern unsigned char lot7p_table_block[4096];
extern unsigned char lot7p_font[1024], lot7p_small_font[1024];
extern unsigned char lot7p_setup_extra[17];
extern int lot7p_view_width;

extern void lot7p_build_view_angles(int);

/* Read the two files independently. Even if either open fails, the
   driver builds the view table and marks initialization complete. */
void lot7p_initialize_engine_tables(void)
{
    int i, file;

    if (lot7p_tables_ready)
        return;
    for (i = 0; i < 2048; i++)
        lot7p_sqrt_table[i] = lot7p_iterative_sqrt(i << 20);
    file = lot7p_open_handle(lot7p_tables_filename, 0x202, 0x100);
    if (file != -1) {
        lot7p_read_handle(file, lot7p_sine, sizeof(lot7p_sine));
        lot7p_read_handle(file, lot7p_table_block, sizeof(lot7p_table_block));
        lot7p_read_handle(file, lot7p_radar_angle, sizeof(lot7p_radar_angle));
        lot7p_read_handle(file, lot7p_font, sizeof(lot7p_font));
        lot7p_read_handle(file, lot7p_small_font, sizeof(lot7p_small_font));
        lot7p_close_handle(file);
    }
    file = lot7p_open_handle(lot7p_setup_filename, 0x202, 0x100);
    if (file != -1) {
        lot7p_read_handle(file, lot7p_setup, sizeof(lot7p_setup));
        lot7p_read_handle(file, lot7p_setup_extra, sizeof(lot7p_setup_extra));
        lot7p_close_handle(file);
    }
    lot7p_build_view_angles(lot7p_view_width);
    lot7p_tables_ready = 1;
}
