#include "gf1drv.h"
#include "gf1lock.h"

extern unsigned char gf1_voice_init_data;

typedef void (*voice_callback)(int);

/* reset_ultra caps the hardware voice count at 32. The mask and the 32
 * records share that limit. Free and priority updates take a live index
 * returned by allocation, never its -1 failure result. Age wraps at 32 bits. */
static unsigned long age = 1;
static struct {
    unsigned long age, priority;
    voice_callback release;
} voice_array[32];
static unsigned long voice_mask;

int gf1_voice_init(void)
{
    unsigned short voice;

    gf1_voice_init_data = 1;
    voice_mask = 0;
    for (voice = 0; voice < gf1_voices; voice++) {
        voice_array[voice].age = 0;
        voice_array[voice].priority = 0;
    }
    return 0;
}

int gf1_allocate_voice(unsigned long priority, voice_callback release)
{
    unsigned short voice;
    int victim;
    unsigned long oldest, highest;

    save_flags();
    gf1_enter1();
    oldest = 0xffffffffUL;
    highest = 1;
    victim = -1;
    for (voice = 0; voice < gf1_voices; voice++) {
        if (!(voice_mask & (1UL << voice))) {
            voice_mask |= 1UL << voice;
            voice_array[voice].priority = priority;
            voice_array[voice].age = age++;
            voice_array[voice].release = release;
            gf1_leave();
            restore_flags();
            return voice;
        }
        /* Priority zero is protected. Among equal priorities, reuse
         * the oldest voice first. */
        if (voice_array[voice].priority >= highest) {
            if (voice_array[voice].priority > highest || voice_array[voice].age < oldest) {
                oldest = voice_array[voice].age;
                victim = voice;
            }
            highest = voice_array[voice].priority;
        }
    }
    if (victim != -1) {
        if (voice_array[victim].release)
            voice_array[victim].release(victim);
        voice_mask |= 1UL << victim;
        voice_array[victim].priority = priority;
        voice_array[victim].age = age++;
        voice_array[victim].release = release;
    }
    gf1_leave();
    restore_flags();
    return victim;
}

void gf1_free_voice(int voice)
{
    save_flags();
    gf1_enter1();
    voice_mask &= ~(1UL << voice);
    gf1_leave();
    restore_flags();
}

void gf1_adjust_priority(int voice, int adjustment)
{
    save_flags();
    gf1_enter1();
    voice_array[voice].priority += adjustment;
    gf1_leave();
    restore_flags();
}
