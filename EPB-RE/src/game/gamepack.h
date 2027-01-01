#ifndef EPB_GAME_GAMEPACK_H
#define EPB_GAME_GAMEPACK_H

#include "gameio.h"
#include "copybyte.h"

#define TIMERUPDATESIZ 32
#define MOVEFIFOSIZ 256
#define MAXPLAYERS 16

/* Use the Watcom 32-bit wrapping difference for clock and FIFO counters. */
#define DIFF(a, b) ((long)((a) - (unsigned long)(b)))

typedef struct Input input;
extern short connecthead, connectpoint2[], myconnectindex, numplayers;
extern long multimode, movefifoplc, movefifosendplc, fakemovefifoplc;
extern long movefifoend[], otherminlag;
extern char qe, movesperpacket, quick_exit[];
extern volatile unsigned char KB_KeyDown[];
#define left_control KB_KeyDown[29]
#define left_alt KB_KeyDown[56]
#define delete_pressed KB_KeyDown[95]
extern unsigned char packbuf[], playerquitflag[], syncval[][MOVEFIFOSIZ];
extern unsigned long syncvalhead[];
extern input inputfifo[MOVEFIFOSIZ][MAXPLAYERS];
extern void gameexit(char *);

#endif
