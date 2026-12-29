#ifndef DEER_ANIMATE_H
#define DEER_ANIMATE_H

/* Moving sector floors, ceilings and other interpolated coordinates. */
#define MAXANIMATES 64
extern long animatecnt, *animateptr[MAXANIMATES];
extern long animategoal[MAXANIMATES], animatevel[MAXANIMATES];
extern short animatesect[MAXANIMATES];

#endif
