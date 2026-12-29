#ifndef LOT7P_TILEART_H
#define LOT7P_TILEART_H

/* The art loader marks a missing column-major pixel buffer with -1. */
extern short lot7p_tile_widths[4096], lot7p_tile_heights[4096];
extern unsigned long lot7p_tile_cache[4096];

extern long lot7p_tile_length[4096];
extern unsigned long lot7p_tile_file_offset[4096];
extern unsigned char lot7p_tile_archive[4096];
extern int lot7p_diagnostic_stage, lot7p_open_archive, lot7p_archive_handle;
extern char lot7p_archive_name[20];

extern long lot7p_tile_flags[4096];
extern unsigned char lot7p_tile_log_size[4096];
extern unsigned long lot7p_cache_base;
extern long lot7p_cache_size, lot7p_cache_cursor;
extern unsigned lot7p_fifo_head, lot7p_fifo_tail;
extern long lot7p_fifo_offset[4096], lot7p_fifo_tile[4096];

#endif
