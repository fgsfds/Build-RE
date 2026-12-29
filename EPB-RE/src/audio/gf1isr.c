#include "gf1sys.h"
#include "gf1lock.h"

extern void disable_interrupts(void);
#pragma aux disable_interrupts = "cli" modify exact [];

/* The timer callbacks take no arguments. MIDI callbacks get the
 * control byte, and the receive callback gets the data byte as well. */
typedef int (*callback)();

static volatile int midi_semaphore = 0;
callback visr = 0;
static gf1_handler dma_handler_1 = 0, dma_handler_2 = 0;
static gf1_handler voice_handler_1 = 0, voice_handler_2 = 0;
static gf1_handler volume_handler_1 = 0, volume_handler_2 = 0;
static callback timer1_handler = 0, timer2_handler = 0;
static callback midi_xmit_handler = 0, midi_recv_handler = 0;
int gf1_adlib_control;

void gf1_isr_init(void)
{
    visr = 0;
    dma_handler_1 = 0;
    dma_handler_2 = 0;
    voice_handler_1 = 0;
    voice_handler_2 = 0;
    volume_handler_1 = 0;
    volume_handler_2 = 0;
    timer1_handler = 0;
    timer2_handler = 0;
    midi_xmit_handler = 0;
    midi_recv_handler = 0;
    gf1_adlib_control = 0;
    midi_semaphore = 0;
}

static int add_handler(gf1_handler *slot, gf1_handler fn)
{
    if (!*slot || !fn) {
        save_flags();
        *slot = fn;
        restore_flags();
        return 0;
    }
    return 1;
}

static int add_far_handler(callback *slot, callback fn)
{
    if (!*slot || !fn) {
        save_flags();
        *slot = fn;
        restore_flags();
        return 0;
    }
    return 1;
}

int gf1_add_dma_handler(gf1_handler fn)
{
    if (add_handler(&dma_handler_1, fn) && add_handler(&dma_handler_2, fn))
        return 8;
    return 0;
}

int gf1_add_voice_handler(gf1_handler fn)
{
    if (add_handler(&voice_handler_1, fn) && add_handler(&voice_handler_2, fn))
        return 8;
    return 0;
}

int gf1_add_volume_handler(gf1_handler fn)
{
    if (add_handler(&volume_handler_1, fn) && add_handler(&volume_handler_2, fn))
        return 8;
    return 0;
}

int gf1_add_timer_handler(int timer, gf1_timer_handler fn)
{
    if (timer == 1) {
        if (add_far_handler(&timer1_handler, fn))
            return 8;
        return 0;
    } else if (timer == 2) {
        if (add_far_handler(&timer2_handler, fn))
            return 8;
        return 0;
    }
    return 13;
}

int gf1_add_midi_recv_handler(callback fn)
{
    if (add_far_handler(&midi_recv_handler, fn))
        return 8;
    return 0;
}

int gf1_add_midi_xmit_handler(callback fn)
{
    if (add_far_handler(&midi_xmit_handler, fn))
        return 8;
    return 0;
}

int gf1_add_visr(callback fn)
{
    if (add_far_handler(&visr, fn))
        return 8;
    return 0;
}

void process_midi_interrupt(void)
{
    int status, control, value;

    save_flags();
    ++midi_semaphore;
    status = inp(gf1_status_register);
    if (status & 3) {
        control = inp(gf1_midi_control);
        if ((status & 1) && midi_xmit_handler)
            midi_xmit_handler(control);
        if (status & 2) {
            value = inp(gf1_midi_data);
            if (midi_recv_handler)
                midi_recv_handler(control, value);
        }
    }
    --midi_semaphore;
    restore_flags();
}

static int check_irq_status(void)
{
    int status;

    disable_interrupts();
    status = inp(gf1_status_register);
    if (midi_irq != gf1_irq)
        status &= ~3;
    if (status & 3)
        process_midi_interrupt();
    return status;
}

/* Keep the complete status in CH through both handler chains. AL is a
 * scratch copy for the active-low test. These identities emit no code. */
unsigned char irq_flags(unsigned char);
#pragma aux irq_flags = parm nomemory [ch] value [ch] modify exact [];
unsigned char irq_source(unsigned char);
#pragma aux irq_source = parm nomemory [ch] value [ch] modify [];
unsigned char irq_test(unsigned char);
#pragma aux irq_test = parm nomemory [al] value [al] modify [];

void process_interrupt(void)
{
    unsigned long voices, volumes, bit;
    int status;
    unsigned int voice;
    unsigned char source, flags, number;

    save_flags();
    gf1_semaphore++;
    voices = 0;
    volumes = 0;
    while ((status = check_irq_status()) || (gf1_flags & 4)) {
        if ((status & 0x80) || (gf1_flags & 4)) {
            outp(gf1_register_select, 0x41);
            if ((inp(gf1_data_high) & 0x40) || (gf1_flags & 4)) {
                gf1_flags &= ~4;
                if (dma_handler_1 && !dma_handler_1(1) && dma_handler_2)
                    dma_handler_2(1);
            }
            outp(gf1_register_select, 0x49);
            if (inp(gf1_data_high) & 0x40) {
                if (dma_handler_1 && !dma_handler_1(0) && dma_handler_2)
                    dma_handler_2(0);
            }
        }
        if (status & 4) {
            outp(gf1_register_select, 0x45);
            outp(gf1_data_high, gf1_adlib_control & ~4);
            outp(gf1_data_high, gf1_adlib_control);
            if (timer1_handler && timer1_handler())
                timer1_handler = 0;
        }
        if (status & 8) {
            outp(gf1_register_select, 0x45);
            outp(gf1_data_high, gf1_adlib_control & ~8);
            outp(gf1_data_high, gf1_adlib_control);
            if (timer2_handler && timer2_handler())
                timer2_handler = 0;
        }
        /* Voice and volume requests share register 8Fh. The two masks
         * suppress a second dispatch after a handler has acknowledged it. */
        if (status & 0x60) {
            for (;;) {
                disable_interrupts();
                outp(gf1_register_select, 0x8f);
                source = irq_source(inp(gf1_data_high));
                flags = irq_flags(source);
                if ((irq_test(flags) & 0xc0) == 0xc0)
                    break;
                number = source & 31;
                voice = number;
                bit = 1UL << voice;

                if (!(source & 0x80)) {
                    if (voices & bit)
                        voices &= ~bit;
                    else if ((voice_handler_1 && voice_handler_1(voice)) ||
                             (voice_handler_2 && voice_handler_2(voice)))
                        voices |= bit;
                }
                if (!(flags & 0x40)) {
                    if (volumes & bit)
                        volumes &= ~bit;
                    else if ((volume_handler_1 && volume_handler_1(voice)) ||
                             (volume_handler_2 && volume_handler_2(voice)))
                        volumes |= bit;
                }
                check_irq_status();
            }
        }
    }
    gf1_semaphore--;
    restore_flags();
}
