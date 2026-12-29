/* Initialized configuration, menu and demo state in original address order. */
#include "GTIME.H"

char setup_path[128] = "HUNTING.CFG";
int setup_read = 0, camera_distance = 0, camera_clock = 0;
unsigned char serial_game = 0;
static char pad_serial[3] = {0};
int command_sound_off = 0, command_music_off = 0;
char con_filename[128] = "GAME.CON";
char board_filename[128] = {0};
static char reserved_after_map[80] = {0};
char debug_on = 0, actor_tog = 0;
static char pad_debug[2] = {0};
void *demo_file = 0;
static int reserved_1f0 = -1;
task *timer_handle = 0;
long frame_count = 0;
short input_length = 0;
static char pad_length[2] = {0};
int show_tics = 0;
static int reserved_204 = -1;

/* Preserve the strings, including their original spelling and terminators. */
char todd[] = "Redneck Ramage Rides Again(tm) Copyright 1997 Xatrix Entertainment";
char trees[] = "I want to make a game with trees";
char sixteen[] = "16 Possible Rednecks";
static char pad_messages[3] = {0};

int playback_status = 1;
char which_demo = 1, in_menu = 0;
static char reserved_menu[4] = {0};
char every_other_time = 0;
static char pad_time = 0;
