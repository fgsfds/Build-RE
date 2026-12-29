#include "animlist.h"

/* The shared exit restores EBP before the five registers common to
   other Build routines. Neither path returns into this stack frame. */
extern void lot7p_return_six(void);
#pragma aux lot7p_return_six aborts modify exact []

void lot7p_animation_advance(int ticks)
{
    int i, next, value;

    /* Visit from the end so moving the last slot over a finished one
       cannot advance that animation twice. Products wrap at 32 bits. */
    i = lot7p_animation_count.size;
    goto check;
    do {
        value = *lot7p_animation_pointers[i];
        if (value < lot7p_animation_goals[i]) {
            value += (unsigned)lot7p_animation_speeds[i] * ticks;
            if (value > lot7p_animation_goals[i])
                value = lot7p_animation_goals[i];
        }
        if (value > lot7p_animation_goals[i]) {
            value -= (unsigned)lot7p_animation_speeds[i] * ticks;
            if (value < lot7p_animation_goals[i])
                value = lot7p_animation_goals[i];
        }
        *lot7p_animation_pointers[i] = value;
        if (value == lot7p_animation_goals[i]) {
            next = --lot7p_animation_count.size;
            lot7p_animation_pointers[i] = lot7p_animation_pointers[next];
            lot7p_animation_goals[i] = lot7p_animation_goals[next];
            lot7p_animation_speeds[i] = lot7p_animation_speeds[next];
        }
check:
        ;
    } while (--i >= 0);
    lot7p_return_six();
}
