/* Recovered from the Gravis GF1WISR member of Deer 1.06 AUDIO_WF.LIB. */
#include "gf1drv.h"

extern volatile unsigned char gf1_irq, midi_irq;
extern volatile unsigned short gf1_semaphore, gf1_flags;

static volatile int midi_semaphore = 0;

void os_eoi(unsigned short);
void process_interrupt(void);
void process_midi_interrupt(void);

/* Call the dispatchers with ES set to the interrupt prologue's DS. */
void set_es(void);
#pragma aux set_es = \
    "push ds" \
    "pop es" \
    modify exact [];

void __interrupt gf1_irq_service(void)
{
    os_eoi(gf1_irq);
    if (gf1_semaphore)
        gf1_flags |= 2;
    else {
        gf1_semaphore++;
        set_es();
        do {
            gf1_flags &= ~2;
            process_interrupt();
        } while (gf1_flags & 2);
        gf1_semaphore--;
    }
}

void __interrupt midi_irq_service(void)
{
    os_eoi(midi_irq);
    if (midi_semaphore)
        gf1_flags |= 8;
    else {
        midi_semaphore++;
        set_es();
        do {
            gf1_flags &= ~8;
            process_midi_interrupt();
        } while (gf1_flags & 8);
        midi_semaphore--;
    }
}
