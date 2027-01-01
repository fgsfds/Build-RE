#ifndef EPB_SND_FX_H
#define EPB_SND_FX_H

#include "actors.h"
#include "fx_man.h"
#include "snddiv.h"

/* Sample locks may change in the mixer callback. Use volatile
 * loads and stores as in the original SAMPLE declaration. */
#define LOCK(n) (*(volatile unsigned char *)&sample_state[n].lock)

#define DELTA(a, b) ((long)((a) - (unsigned long)(b)))

#define MUSICANDSFX 5
#define APLAYER 532
#define LOUDESTVOLUME 150
#define PIPEBOMB_EXPLODE 14
#define LASERTRIP_EXPLODE 17
#define RPG_EXPLODE 9

extern short screenpeek;
extern unsigned char soundm[];
extern short soundvo[];
extern long FindDistance3D(long, long, long);
extern int cansee(long, long, long, short, long, long, long, short);
extern void stop_last_voice(short);
extern char loadsound(unsigned short);
extern void sound(short);

#endif
