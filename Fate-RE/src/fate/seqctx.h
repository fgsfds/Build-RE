#ifndef FATE_SEQUENCE_CONTEXT_H
#define FATE_SEQUENCE_CONTEXT_H

#include "bsprite.h"
#include "bgeom.h"
#include "objseq.h"

#pragma pack(1)
typedef struct { long x, y, z; } SequencePosition;
#pragma pack()

typedef char CheckSequencePosition[sizeof(SequencePosition) == 12 ? 1 : -1];

typedef char CheckSequenceDebris[sizeof(struct SequenceDebris) == 8 ? 1 : -1];
extern short active_sequence_count, active_sequence_sprites[];
extern short start_sequence_tile_heights[];
extern char start_sequence_error_buffer[];
extern char start_sequence_overflow_text[];

extern int sequence_random(void);
#pragma aux sequence_random parm [] value [eax] modify exact [eax];
extern int sequence_sound(int, long, long, unsigned long);
#pragma aux sequence_sound parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx gs];
extern int format_sequence_error(char *, const char *, ...);
#pragma aux format_sequence_error parm caller [] value [eax] modify exact [eax];
extern void report_sequence_error(const char *);
#pragma aux report_sequence_error parm [eax] modify exact [eax];
/* The caller saves the returned EAX, then uses only its signed low word. */
extern int sequence_spawn(short, const SequencePosition *, short);
#pragma aux sequence_spawn parm [eax] [edx] [ebx] modify exact [eax edx ebx];
extern int sequence_move(short, long, long, long, int, int, int);
#pragma aux sequence_move parm routine [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
extern void sequence_append_movement(short);
#pragma aux sequence_append_movement parm [eax] modify exact [eax];

/* Watcom's signed conversions preserve the low 16 or 32 bits. */
#define DEBRIS_OFFSET(roll, sign, spread) \
    ((long)((unsigned long)(((roll) & 32767) * (sign) * (spread)) << 6))

#endif
