#ifndef DEER_MENU_H
#define DEER_MENU_H

/* The menu dispatcher clears the leading fields at offset 0x99a0 in
 * the data object. The animation also maintains the two later clocks
 * and the ambient sound event. The previous menu follows at 0x99c8. */
struct menu_actor {
    int state, x, offset, scale_delta;
    short angle, tile;
    int step_clock, dormant_clock, active_clock, trigger_clock, event;
};
typedef char menu_actor_size_check[sizeof(struct menu_actor) == 40 ? 1 : -1];
extern struct menu_actor menu_actor;
extern int current_menu, escape_latch;
extern short lastprobey, last_zero, last_fifty, last_threehundred;
extern volatile int totalclock;
extern int screen_width, screen_height;
extern int controller_type, mouse_present;
extern short buttonstat, probey, onbar, sh;

void rotate_sprite(int, int, int, int, int, int, int, int, int, int, int, int);
#pragma aux rotate_sprite modify exact [eax ebx ecx edx]

int probe(int, int, int, int, int);
void draw_menu_options(void);
#pragma aux draw_menu_options modify exact [eax]

#endif
