/* Storage for the separately linked engine modules. These BSS definitions
   use the map and art dimensions of Lot7P. Their order here has no bearing
   on placement in either game. */
#include "maptypes.h"
#include "animlist.h"
#include "sprlist.h"
#include "tileart.h"

long lot7p_animation_tick;
short lot7p_tile_widths[4096], lot7p_tile_heights[4096];
unsigned long lot7p_tile_cache[4096];
long lot7p_tile_length[4096];
long lot7p_tile_flags[4096];
unsigned char lot7p_tile_log_size[4096];
unsigned long lot7p_cache_base;
long lot7p_cache_size, lot7p_cache_cursor;
unsigned lot7p_fifo_head, lot7p_fifo_tail;
long lot7p_fifo_offset[4096], lot7p_fifo_tile[4096];
unsigned long lot7p_packet_checksum_table[256];
short lot7p_sector_count;
short lot7p_sine[2048];
struct sector lot7p_sectors[1024];
struct wall lot7p_walls[4096];

union animation_count lot7p_animation_count;
int *lot7p_animation_pointers[512];
int lot7p_animation_goals[512];
int lot7p_animation_speeds[512];

struct sprite lot7p_sprites[MAX_SPRITES];
short lot7p_sector_heads[MAX_LISTS + 1], lot7p_status_heads[MAX_LISTS + 1];
short lot7p_next_sector[MAX_SPRITES], lot7p_prev_sector[MAX_SPRITES];
short lot7p_next_status[MAX_SPRITES], lot7p_prev_status[MAX_SPRITES];
