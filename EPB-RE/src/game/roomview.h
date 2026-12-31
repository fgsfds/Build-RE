#ifndef EPB_GAME_ROOMVIEW_H
#define EPB_GAME_ROOMVIEW_H

#include "actors.h"

/* GAME.C uses wrapping 32-bit coordinates, including across a tick. */
#define SUM(a, b) ((long)((a) + (unsigned long)(b)))
#define DELTA(a, b) ((long)((a) - (unsigned long)(b)))
#define min(a, b) ((a) < (b) ? (a) : (b))

extern short myconnectindex, screenpeek;
extern long screen_size;
extern volatile long totalclock;
extern unsigned char gotpic[];

extern void getzsofslope(long, long, long, long *, long *);
extern void drawrooms(long, long, long, long, long, long);
extern void animatesprites(long, long, short, long), drawmasks(void);
extern void view(struct Player *, long *, long *, long *, short *, short, short);
extern void drawbackground(void);
extern void se40code(long, long, long, long, long, long);

#endif
