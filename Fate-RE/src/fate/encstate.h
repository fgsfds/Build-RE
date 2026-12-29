#ifndef FATE_ENCSTATE_H
#define FATE_ENCSTATE_H

#include "bgeom.h"
#include "bsprite.h"
#include "trigger.h"

typedef struct { long x, y; } SpawnPosition;
typedef struct { unsigned char x, y; } SpawnRepeats;
typedef struct { long x, y, z; } EncounterPosition;
typedef struct { short sector, active; } EncounterSectorEvent;

/* The encounter chooses a full-width shift and consumes its low word. */
typedef union { unsigned long full; short word; } EncounterShift;

typedef struct {
    EncounterPosition position;
    short sector_hint;
    unsigned short padding;
    EncounterShift y_shift;
    unsigned long number;
} EncounterSpawn;

typedef char CheckEncounterSpawn[sizeof(EncounterSpawn) == 24 ? 1 : -1];
typedef char CheckEncounterTables[16 * (sizeof(SpawnPosition) + sizeof(SpawnRepeats)) == 160 ? 1 : -1];

/* The original caller copies both automatic arrays into its stack frame.
 * Give each compilation the same initializers and retain that local storage. */
#define ENCOUNTER_POSITIONS { \
    {-10240, -6400}, {-9728, -5632}, {-8960, -5376}, {-7936, -5888}, \
    {-7424, -5376}, {-9984, -7168}, {-8704, -6656}, {-7936, -7424}, \
    {-7424, -7168}, {-10752, -9216}, {-10240, -8192}, {-6912, -8448}, \
    {-9984, -9728}, {-7680, -9728}, {-8704, -10240}, {-9216, -10752} \
}

#define ENCOUNTER_REPEATS { \
    {60, 60}, {30, 30}, {30, 30}, {15, 15}, \
    {15, 15}, {15, 15}, {15, 15}, {15, 15}, \
    {15, 15}, {15, 15}, {15, 15}, {7, 7}, \
    {7, 7}, {7, 7}, {7, 7}, {7, 7} \
}

extern RegisteredTrigger trigger_sprite[TRIGGER_SLOTS];
extern EncounterSectorEvent board4_sector_events[];
extern short numsectors, trigger_count, tilesizx[];
extern long ticks_per_step;
extern short advance_clock, encounter_clock, rotating_sector_count;
extern short first_trigger_state, second_trigger_state, exit_scan_initialized, exit_scan_index;
extern short encounter_position, first_trigger_sprite, second_trigger_sprite, encounter_sprite_index;
extern const short encounter_sequence[], exit_sequence[];
extern unsigned char first_actor_state, second_actor_state;
extern unsigned char first_actor_kind, second_actor_kind;
extern unsigned char first_actor_mode, second_actor_mode;

extern int random_value(void);
#pragma aux random_value value [eax] modify exact [eax];
extern void play_sound(int, long, long, int);
#pragma aux play_sound parm [eax] [edx] [ebx] [ecx] modify exact [eax ebx ecx edx];
extern void updatesector(long, long, short *);
#pragma aux updatesector parm [eax] [edx] [ebx] modify exact [eax ebx edx];
extern short spawn_sprite_at_position(int, const EncounterPosition *, int);
#pragma aux spawn_sprite_at_position parm [eax] [edx] [ebx] value [ax] modify exact [eax ebx edx];

/* The listed-sprite routine saves EDX and returns it intact. */
extern unsigned long add_listed_sprite_keep_number(int, unsigned long);
#pragma aux add_listed_sprite_keep_number "add_listed_sprite_" parm [eax] [edx] value [edx] modify exact [eax];

extern int near_encounter_position(long, long);
#pragma aux near_encounter_position parm [eax] [edx] value [eax] modify exact [eax];
extern void update_actor_common(int);
#pragma aux update_actor_common parm [eax] modify exact [eax];
extern void update_sprite_sequence_state(int, long, long, long, long, const short *);
#pragma aux update_sprite_sequence_state parm routine [eax] [edx] [ebx] [ecx] \
    modify exact [eax ebx ecx edx];
extern void activate_sector(int);
#pragma aux activate_sector parm [eax] modify exact [eax];
/* Native ABI alias: the callee consumes AX and sign-extends it internally.
 * The caller supplies a sign-extended short in EAX; ECX and EBX survive. */
extern int delete_sprite_low_word(int sprite_word);
#pragma aux delete_sprite_low_word "deletesprite_" parm [eax] value [eax] modify exact [eax];

extern int exit_int_eax(int);
#pragma aux exit_int_eax = "" parm [eax] value [eax] modify exact [];
extern int exit_int_ecx(int);
#pragma aux exit_int_ecx = "" parm [ecx] value [ecx] modify exact [];

#endif
