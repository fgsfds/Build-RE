#ifndef HUDABI_H
#define HUDABI_H

/* Watcom passes promoted 32-bit tile and shade slots. The renderer
 * consumes the low word and low byte. Inventory shades are unsigned
 * here, while both single-tile callers sign-extend their shades. */
extern void draw_hud_sprite(long, long, long, short, int, int,
                            unsigned char, unsigned char, long, long, long, long);
#pragma aux draw_hud_sprite "rotatesprite_" modify exact [eax edx ebx ecx];

extern int xdim, ydim;

extern void draw_weapon_pair(short, unsigned, unsigned, long, long, unsigned char);
extern void draw_weapon_triple(unsigned char, unsigned, unsigned, long, long, unsigned char);

#endif
