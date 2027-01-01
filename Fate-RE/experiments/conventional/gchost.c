/* Link-only providers for modules outside the startup experiment. Never
 * execute this image. These capacities are local to the trial. Several
 * field views still have separate storage, pending shared structure types.
 * The game supplies main, Build supplies ksqrt and Watcom supplies the CRT. */
char main_group_name[80], main_load_error[80], main_default_selection[80];
#ifdef WITH_MENUS
char main_cleanup_message[80];
#else
char main_resource[80], main_cleanup_message[80];
#endif
short connecthead, connectpoint2[16], main_indices[502];
struct { short saved, current; } main_records[502];
#ifdef WITH_MENUS
long main_before_players, main_state_c, main_finished;
#else
long main_before_players, main_state_a, main_state_b, main_state_c, main_finished;
#endif

char save_copy_prefix[6], restore_copy_prefix[6];
char save_extension[8], restore_extension[8], restore_space[2];
char save_mod_extension_and_space[8], restore_mod_extension[8];
char save_copy_options[16], restore_copy_options[16];
char save_copy_error[80], restore_copy_error[80], error_buffer[256];
#ifndef WITH_MENUS
char level_names[32][20];
#endif
unsigned char modified_levels[32];
#ifndef WITH_MENUS
signed char current_level;
#endif

short activation_sprite_index[16], activation_sprite_count, advance_clock;
unsigned char activation_counter[16];
long player_x[16], player_y[16], player_z[16];
short player_sector[16], player_sprite[16], player_angle[16];
long proximity_sprite_y[4096], proximity_sprite_z[4096];
short proximity_sprite_tile[4096], proximity_sprite_sector[4096];
#ifdef WITH_MENUS
short sequence_actor_sprite[501], sequence_actor_sector[501];
#else
short sequence_actor_sprite[501], sequence_actor_sector[501], sequence_tile_height[4096];
#endif
long sequence_actor_x[501], sequence_actor_y[501], sequence_actor_z_offset[501];
unsigned char actor_kind[501], sequence_actor_state[501], sequence_actor_flag[501];
unsigned char sequence_actor_first[501], sequence_actor_frame[501];
unsigned char sequence_sprite_yrepeat[4096];
long sector_floor_z[1024];

char number_format[8], invalid_difficulty_message[80];
#ifdef WITH_MENUS
short status_left_value, status_left_tenths, status_right_index;
#else
short show_left_icon, show_middle_icon, show_right_icon;
short status_left_value, status_left_tenths, status_right_index, difficulty_divisor;
#endif
short status_right_values[16];
#ifdef WITH_MENUS
long panel_top;
#else
long status_right_tenths, panel_top, window_bottom, window_top, window_right, window_left;
#endif
unsigned short effect_speed, sqrtable[4096];
short effect_sprite_xvel, effect_sprite_yvel, effect_sprite_zvel, sintable[2048];
#ifdef WITH_MENUS
short melee_mode;
#else
short melee_enabled, melee_horizon, melee_mode, melee_sound_flag;
#endif
short headspritestat[1025], nextspritestat[4096], sprite_actor_index[4096];
float force_normalizer, force_numerator, force_cap, force_vertical;

struct { short index; unsigned short encoded; } sprite_events[101];
short listed_sprites[1024];
char sprite_event_overflow_text[80], record_icon_error[80], record_type_error[80];
#ifdef WITH_MENUS
unsigned char sprite_visibility[4096];
#else
unsigned char sprite[4096][44], sprite_visibility[4096];
#endif
struct { long x, y, z; } sprite_old_positions[4096];

/* Resolve outstanding names only. These bodies have no gameplay ABI. */
void activate_sprite_at_player(void) {}
#ifndef WITH_MENUS
void add_listed_sprite(void) {}
void broadcast_network_ready(void) {}
#endif
void cansee(void) {}
void deletesprite(void) {}
#ifndef WITH_MENUS
void draw_number_text(void) {}
void draw_tile(void) {}
#endif
void init_object_sequences(void) {}
#ifndef WITH_MENUS
void initgroupfile(void) {}
#endif
void initialize_board_actors(void) {}
void initialize_board_entry(void) {}
#ifndef WITH_MENUS
void initialize_game_menus(void) {}
void initialize_game_subsystems(void) {}
#endif
void insertsprite(void) {}
void main_install_resource(void) {}
#ifndef WITH_MENUS
void main_load_selection(void) {}
#endif
void main_reset_timer(void) {}
#ifndef WITH_MENUS
void main_run(void) {}
void main_step_d(void) {}
#endif
void melee_hitscan(void) {}
void move_actor(void) {}
#ifndef WITH_MENUS
void parse_startup_arguments(void) {}
void play_sound(void) {}
#endif
void read_game_data(void) {}
#ifndef WITH_MENUS
void register_exit_callback(void) {}
void report_game_error(void) {}
#endif
void schedule_crush_view_kick(void) {}
#ifndef WITH_MENUS
void set_sprite_motion(void) {}
#endif
void setsprite(void) {}
#ifndef WITH_MENUS
void show_intro(void) {}
#endif
void start_sequence(void) {}
void updatesector(void) {}
void write_game_data(void) {}
