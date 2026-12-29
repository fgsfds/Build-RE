/* The scheduler callback receives the full 32-byte task record. The
 * counter remains aligned, writable and live until timer removal. */
#include "ts_task.h"

typedef struct TimerSlot {
    task *timer;
    int used;
} TimerSlot;
typedef char TimerWordWidthCheck[sizeof(int) == 4 && sizeof(unsigned) == 4 ? 1 : -1];
typedef char TimerSlotWidthCheck[sizeof(TimerSlot) == 8 ? 1 : -1];

extern int TimeStarted;
extern TimerSlot Timer[10];

#pragma aux TS_ScheduleTask modify exact [eax ebx ecx edx];
#pragma aux TS_Dispatch modify exact [eax];
#pragma aux TS_Shutdown modify exact [eax];
#pragma aux TS_Terminate modify exact [eax];

static void IncrementCounter(task *node)
{
    ++*(volatile unsigned *)node->data;
}

int TIME_AddTimer(int rate, volatile unsigned *counter)
{
    int i, index;

    if (!TimeStarted) {
        for (i = 0; i < 10; ++i)
            Timer[i].used = 0;
        TimeStarted = 1;
    }

    index = -1;
    for (i = 0; i < 10; ++i) {
        if (!Timer[i].used) {
            index = i;
            break;
        }
    }

    /* Mark the slot in use before scheduling at priority one. Preserve
     * the original slot reservation even if the allocator fails. */
    if (index != -1) {
        Timer[index].timer = TS_ScheduleTask(IncrementCounter, rate,
                                             Timer[index].used = 1,
                                             (void *)counter);
        TS_Dispatch();
    }
    return index;
}

void TIME_RemoveTimer(int index)
{
    int i, active;

    if (index >= 0 && index < 10 && Timer[index].used) {
        TS_Terminate(Timer[index].timer);
        Timer[index].used = 0;
        active = 0;
        for (i = 0; i < 10; ++i) {
            if (Timer[i].used)
                ++active;
        }
        if (!active)
            TS_Shutdown();
    }
}
