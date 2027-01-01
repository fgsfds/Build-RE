/* Link-only storage and exits for the combined board and input build.
 * As in uphost.c, the backing arrays isolate the symbols for WLINK.
 * Do not run the linked image. */
#include "crush.h"
#include "kbdvect.h"
#include "objseq.h"

ObjectSequenceDefinition object_sequence_definitions[256];

char rotate_local_lead_message[18], rotate_remote_lead_format[64];
KeyboardHandler previous_keyboard_vector;
volatile unsigned char key_fifo[64], scan_code, previous_scan_code;
volatile unsigned char extended_scan_offset, keyboard_port_scratch;
char door_close_sound[64], teleport_sound_name[32];
CrusherSprite tsprite[4096];
long spritesortcnt;
volatile short frame_direction, animation_limit, requested_weapon;
volatile short projectile_frame, projectile_type;

int radial_sample_count[32], ripple_speed[32], ripple_radius[32];
unsigned int radial_x_offsets[32 * 128], radial_y_offsets[32 * 128];
int ripple_count, ripple_frame, ripple_origin_x[32], ripple_origin_y[32];
unsigned char ripple_wave[128], ripple_buffer[130][132];

void fire_player_projectile(void) {}
void dragpoint(void) {}
void wsayfollow(void) {}
void rotatepoint(void) {}
void activate_sector(void) {}
void pushmove(void) {}
