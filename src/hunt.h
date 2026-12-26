#ifndef RDH_HUNT_H
#define RDH_HUNT_H

#include "WEAPONS.H"

extern short screenpeek, headspritestat[1025], nextspritestat[4096];
extern int level_number, deer_track_count, deer_track_limit, boar_track_count, boar_track_limit;
extern const char snow_player_label[], snow_sector_error[], snow_change_error[],
    deer_oldest_label[], deer_insert_error[], deer_limit_label[], deer_invalid_track[],
    deer_track_pointer[], boar_oldest_label[], boar_insert_error[], boar_limit_label[],
    boar_invalid_track[], boar_track_pointer[];
int inside(long, long, long);
#pragma aux inside modify exact [eax]
int change_sprite_sector(long, long);
#pragma aux change_sprite_sector modify exact [eax edx]
short insert_sprite(long, long);
#pragma aux insert_sprite modify exact [eax ebx edx]
int set_sprite(long, long, long, long);
#pragma aux set_sprite modify exact [eax ebx ecx edx]
int change_sprite_status(long, long);
#pragma aux change_sprite_status modify exact [eax edx]
void check_sprite_pointer(volatile struct sprite_record *, const char *);
#pragma aux check_sprite_pointer modify exact [eax]
void get_z_range(long, long, long, long, long *, long *, long *, long *, long, unsigned);
#pragma aux get_z_range modify exact [eax ebx ecx edx]
short oldest_deer_track(void);
#pragma aux oldest_deer_track modify exact [eax]
short oldest_boar_track(void);
#pragma aux oldest_boar_track modify exact [eax]
void move_hunt_snow(void);
#pragma aux move_hunt_snow modify exact [eax]

extern int deer_drop_count, boar_drop_count;
extern short wind_angle;
extern unsigned hunt_ticks, hunt_subsecond, hunt_seconds, hunt_minutes, timer0, timer1, timer2,
    timer3;
extern unsigned range_minutes, range_seconds, range_tick_clock, range_end_clock, range_hits;
extern int range_state, map_enabled;
extern unsigned char map_sectors[128], map_walls[1024];
extern long screen_width, screen_height;
extern const char track_capacity_error[], upwind_sprite_label[], upwind_pointer_label[],
    upwind_player_label[], upwind_player_pointer_label[], tracks_sprite_label[],
    tracks_pointer_label[], tracks_sector_label[], tracks_sector_pointer_label[],
    drops_sprite_label[], drops_pointer_label[], drops_sector_label[],
    drops_sector_pointer_label[], deer_drop_error[], deer_drop_pointer[], boar_drop_error[],
    boar_drop_pointer[], range_player_label[], target_sprite_label[];
short get_angle(long, long);
#pragma aux get_angle modify exact [eax edx]
void check_sector_pointer(struct sector_record *, const char *);
#pragma aux check_sector_pointer modify exact [eax]
void leave_deer_track(short);
#pragma aux leave_deer_track modify exact [eax]
void leave_boar_track(short);
#pragma aux leave_boar_track modify exact [eax]
void leave_deer_droppings(short);
#pragma aux leave_deer_droppings modify exact [eax]
void leave_boar_droppings(short);
#pragma aux leave_boar_droppings modify exact [eax]
short insert_drop_sprite(long);
#pragma aux insert_drop_sprite modify exact [eax ebx edx]
void check_high_score(void);
#pragma aux check_high_score modify exact [eax]
void show_quote(long, struct player_record *);
#pragma aux show_quote modify exact [eax edx]
int random_target_speed(void);
#pragma aux random_target_speed modify exact [eax]

#endif
