/* Storage for the separately linked engine modules. These BSS definitions
   use the map and art dimensions of Lot7P. Their order here has no bearing
   on placement in either game. */
#include "maptypes.h"
#include "animlist.h"
#include "sprlist.h"
#include "tileart.h"
#include "engtabs.h"
#include "palettes.h"
#include "mapio.h"
#include "netnodes.h"
#include "serial.h"
#include "ipxbuf.h"
#include "vectors.h"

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

short lot7p_radar_angle[320];
unsigned lot7p_sqrt_table[2048];
unsigned char lot7p_setup[6];
long lot7p_mode_height, lot7p_mode_change, lot7p_video_offset, lot7p_planar_height;
unsigned char *lot7p_linear_framebuffer;
long lot7p_video_page;
unsigned char lot7p_font[1024], lot7p_small_font[1024];
long lot7p_projected_depth[MAX_SPRITES], lot7p_projected_x[MAX_SPRITES];
short lot7p_projected_sprite[MAX_SPRITES], lot7p_projected_tile[MAX_SPRITES];
long lot7p_view_z, lot7p_view_center_y;
unsigned long lot7p_engine_seed;
unsigned char lot7p_palette_loaded, lot7p_rgb_palette[768], lot7p_effect_remap[4096];
short lot7p_shade_count;
unsigned long lot7p_shade_tables[16];

unsigned char lot7p_setup_extra[17];
volatile unsigned char lot7p_input_state[256];
long lot7p_turn_axis, lot7p_strafe_axis, lot7p_forward_axis;

/* Archive index and the temporary visibility maps. */
unsigned long lot7p_tile_file_offset[4096];
unsigned char lot7p_tile_archive[4096];
int lot7p_diagnostic_stage, lot7p_open_archive, lot7p_archive_handle;
char lot7p_archive_name[20];
long lot7p_archive_number, lot7p_art_version, lot7p_tile_count;
long lot7p_first_tile[260], lot7p_last_tile[260];
unsigned long lot7p_total_tile_bytes;
/* Archive stream and 34 directory entries read by the game loader. */
struct stream *lot7p_map_file;
unsigned long lot7p_map_offsets[34];
short lot7p_sector_queue[512];
long lot7p_map_version;
short lot7p_wall_count;
unsigned char lot7p_sprite_visibility[512], lot7p_wall_visibility[512];

/* Video and communications use distinct DPMI register images. */
long lot7p_copy_phase;
unsigned char lot7p_vesa_bank_shift, lot7p_current_bank;
struct real_regs lot7p_real_mode_registers, lot7p_network_regs;
unsigned long lot7p_dos_buffer, lot7p_buffer_segment;
int lot7p_serial_irq;
unsigned lot7p_dos_segment, lot7p_dos_offset;
unsigned lot7p_dpmi_segment, lot7p_dpmi_offset;
short lot7p_network_ready, lot7p_node_head, lot7p_first_node;
short lot7p_slot_to_node[17], lot7p_next_slot[16], lot7p_node_to_slot[100];
unsigned char *lot7p_node_request, *lot7p_node_reply;
unsigned char lot7p_node_names[16][50], lot7p_network_addresses[16][12], lot7p_node_addresses[16][6];

/* The serial transmit ring and the IPX descriptor are allocated in DOS
   memory. Only the pointers and the retransmit history live in BSS. */
volatile unsigned char *lot7p_send_buffer, *lot7p_send_descriptor;
volatile unsigned char *lot7p_serial_status, *lot7p_control_byte;
volatile short *lot7p_send_head, *lot7p_send_tail, *lot7p_uart;
unsigned char *lot7p_send_header, *lot7p_send_payload;
long lot7p_packet_offsets[64], lot7p_packet_sequence;
short lot7p_local_node, lot7p_local_slot;
unsigned char lot7p_network_mode;
volatile unsigned char lot7p_serial_stop;

/* The 320-column view tables and 512-line collision workspace have
   independent lifetimes. Each projected wall occupies one scan slot. */
short lot7p_view_angles[320];
long lot7p_initial_upper[320], lot7p_initial_lower[320];
long lot7p_view_left, lot7p_view_top, lot7p_view_right, lot7p_view_bottom;
long lot7p_view_left_copy, lot7p_view_width, lot7p_view_frame_offset;
long lot7p_width_ratio, lot7p_inverse_width_ratio;
long lot7p_view_x, lot7p_view_y, lot7p_view_sin, lot7p_view_cos;
short lot7p_sector_stack[256], lot7p_sector_stack_count;
unsigned char lot7p_visited_sectors[1024];
short lot7p_scan_count, lot7p_scan_wall[4096], lot7p_scan_sector[4096];
long lot7p_scan_left[4096], lot7p_scan_right[4096];
long lot7p_scan_left_depth[4096], lot7p_scan_right_depth[4096];
long lot7p_scan_left_x[4096], lot7p_scan_right_x[4096];
long lot7p_scan_left_z[4096], lot7p_scan_right_z[4096];
short lot7p_clip_count;
long lot7p_clip_x1[512], lot7p_clip_x2[512], lot7p_clip_y1[512], lot7p_clip_y2[512];

/* Shared game sample loader, mixer and DMA state. */
volatile unsigned char lot7p_audio_device;
unsigned char *lot7p_sample_cache;
char lot7p_channel_names[4][13];
int lot7p_channel_lengths[4];
volatile unsigned lot7p_audio_dma_cursor, lot7p_audio_dma_end;
volatile unsigned short lot7p_dsp_base_port;
volatile int lot7p_channel_positions[4], lot7p_channel_steps[4], lot7p_channel_ends[4];
int lot7p_channel_volume_tables[4][256];

/* AudioLib track list and live count. */
struct midi_track *lot7p_midi_tracks;
unsigned lot7p_midi_active_tracks;

/* Shared timer counters and the unaligned clocks in the serial prefix. */
long lot7p_profile_counts[10], lot7p_frame_count;
volatile unsigned long lot7p_tick;
struct serial_time *lot7p_last_receive, *lot7p_serial_tick;
