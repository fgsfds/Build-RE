#ifndef FATE_BOARDMAP_H
#define FATE_BOARDMAP_H

/* Shared state and callbacks for initial and destination maps. */
#include "bgeom.h"
#include "bsprite.h"
#include "doorreg.h"
#include "syncin.h"

typedef unsigned long BoardWord;
typedef struct { BoardWord x, y, z; } BoardPosition;

extern char error_buffer[];
extern signed char current_board;
extern short activation_sprite_count, board_state_7deca, activation_sprite_index[];
extern unsigned char activation_counter[];
extern short tilesizy[], numsectors, numwalls;
extern unsigned char message_length, board_state_3d02, input_mode;
extern long randomseed, animatecnt, numinterpolations;
extern long input_read_index, input_frame, event_write_index, received_write_index, event_read_index;
extern Input previous_local_input, previous_input[], current_input[];
extern short fountain_wall[], fountain_count[], slime_sound_count[];
extern short teleport_count, wall_pan_count, floor_pan_count, drag_count;
extern short swing_count, rotating_sector_count, subway_count, pan_sector_count, pan_wall_count;
extern short floor_pan_sectors[], teleport_sectors[], wall_pan_sectors[], pan_walls[];
extern short drag_dx[], drag_dy[], drag_sectors[];
extern long drag_min_x[], drag_min_y[], drag_max_x[], drag_max_y[], drag_z[];
extern short rotating_sectors[], rotating_angle[];
extern long rotating_x[], rotating_y[], rotating_wall_x[][16], rotating_wall_y[][16];

extern int sprintf(char *, const char *, ...);
#pragma aux sprintf parm caller [] value [eax] modify exact [eax edx];
extern void report_game_error(const char *);
#pragma aux report_game_error parm [eax] modify exact [eax];
extern void restore_board_actor_sprites(void);
#pragma aux restore_board_actor_sprites modify exact [eax];
extern void setinterpolation(long *);
#pragma aux setinterpolation parm [eax] modify exact [eax];
extern void register_pan_sector(int);
#pragma aux register_pan_sector parm [eax] modify exact [eax];
extern void init_crush_bank(int);
#pragma aux init_crush_bank parm [eax] modify exact [eax];
extern void activate_initial_crushers(int);
#pragma aux activate_initial_crushers parm [eax] modify exact [eax];

#endif
