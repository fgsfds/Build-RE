#include "gf1sys.h"
#include "gf1lock.h"
#include "gf1abi.h"

extern volatile unsigned char mixer_mask;
extern unsigned short gf1_reg_control, gf1_irqdma_control;
unsigned inpw(unsigned);
static void gf1_set_interface(void);
void reset_ultra(int);

enum {
    VOICE_CONTROL = 0, START_HIGH = 2, START_LOW = 3, END_HIGH = 4, END_LOW = 5,
    RAMP_RATE = 6, RAMP_START = 7, RAMP_END = 8, VOICE_VOLUME = 9,
    CURRENT_HIGH = 0x0a, CURRENT_LOW = 0x0b, RAMP_CONTROL = 0x0d,
    ACTIVE_VOICES = 0x0e, DMA_CONTROL = 0x41, TIMER_CONTROL = 0x45,
    SAMPLE_CONTROL = 0x49, MASTER_RESET = 0x4c, READ_VOLUME = 0x89,
    READ_RAMP = 0x8d, IRQ_SOURCE = 0x8f
};

static unsigned os_loaded = 0;
/* Zero entries are unsupported IRQs. The two saved vectors are
 * exported separately from the OS module's per-IRQ table. Neither
 * release references these two BSS slots, so leave their bases unbound. */
static unsigned char gf1_irq_latch[] = {
    0, 0, 1, 3, 0, 2, 0, 4, 0, 0, 0, 5, 6, 0, 0, 7
};
gf1_isr old_gf1_service, old_midi_service;

/* Disable the three interrupt sources and drain the voice requests. */
static void clear_gf1_ints(void)
{
    int i;

    outp(gf1_register_select, DMA_CONTROL);
    outp(gf1_data_high, 0);
    outp(gf1_register_select, TIMER_CONTROL);
    outp(gf1_data_high, 0);
    outp(gf1_register_select, SAMPLE_CONTROL);
    outp(gf1_data_high, 0);
    inp(gf1_status_register);
    outp(gf1_register_select, DMA_CONTROL);
    inp(gf1_data_high);
    outp(gf1_register_select, SAMPLE_CONTROL);
    inp(gf1_data_high);
    outp(gf1_register_select, IRQ_SOURCE);
    for (i = 0; i < 32; i++)
        inp(gf1_data_high);
}

static void gf1_reset_irq(int irq, int midi)
{
    if (irq != midi)
        os_unset_irq(midi);
    os_unset_irq(irq);
}

static void gf1_set_irq(int irq, int midi)
{
    os_set_irq(irq, gf1_irq_service);
    if (irq != midi)
        os_set_irq(midi, midi_irq_service);
}

int gf1_initialize(int base, unsigned char irq, unsigned char midi,
                   unsigned char output, unsigned char input, int voices)
{
    int error;

    save_flags();
    error = gf1_init_ports(base);
    if (error) {
        restore_flags();
        return error;
    }
    gf1_init_semaphores();
    gf1_isr_init();
    if (!GF1_LATCH(gf1_irq_latch, irq)) {
        restore_flags();
        return 2;
    }
    gf1_irq = irq;
    if (!GF1_LATCH(gf1_irq_latch, midi)) {
        restore_flags();
        return 2;
    }
    midi_irq = midi;
    gf1_channel_out = output;
    gf1_channel_in = input;
    gf1_set_irq(gf1_irq, midi_irq);
    reset_ultra(voices);
    restore_flags();
    return 0;
}

/* Start all volume ramps before waiting for any one voice to stop. */
void gf1_ramp_down(void)
{
    unsigned short i;

    save_flags();
    gf1_enter1();
    for (i = 0; i < gf1_voices; i++) {
        outp(gf1_page_register, i);
        outp(gf1_register_select, RAMP_CONTROL);
        outp(gf1_data_high, 3);
        gf1_delay();
        outp(gf1_data_high, 3);
        gf1_delay();
        outp(gf1_register_select, READ_VOLUME);
        if ((inpw(gf1_data_low) >> 8) > 5) {
            outp(gf1_register_select, RAMP_START);
            outp(gf1_data_high, 5);
            outp(gf1_register_select, RAMP_RATE);
            outp(gf1_data_high, 1);
            outp(gf1_register_select, RAMP_CONTROL);
            outp(gf1_data_high, 0x40);
        }
    }
    for (i = 0; i < gf1_voices; i++) {
        outp(gf1_page_register, i);
        do {
            outp(gf1_register_select, READ_RAMP);
        } while (!(inp(gf1_data_high) & 3));
        outp(gf1_register_select, VOICE_CONTROL);
        outp(gf1_data_high, 3);
        gf1_delay();
        outp(gf1_data_high, 3);
    }
    gf1_leave();
    restore_flags();
}

int gf1_load_os(struct load_os *config)
{
    int error;

    if (os_loaded) {
        os_loaded++;
        return 0;
    }
    gf1_flags = 0;
    save_flags();
    if (!gf1_detect_card(config->base)) {
        restore_flags();
        return 10;
    }
    mixer_mask = 3;
    outp(config->base, mixer_mask);
    error = gf1_initialize(config->base, config->forced_gf1_irq, config->midi_irq,
                           config->dma1, config->dma2, config->voices);
    if (error) {
        restore_flags();
        return error;
    }
    gf1_set_interface();
    gf1_flags |= 1;
    os_loaded++;
    restore_flags();
    error = gf1_asm_init();
    if (error)
        return error;
    mixer_mask &= ~2;
    outp(config->base, mixer_mask);
    return 0;
}

int gf1_unload_os(void)
{
    if (!(gf1_flags & 1))
        return 5;
    if (--os_loaded)
        return 0;
    save_flags();
    gf1_ramp_down();
    clear_gf1_ints();
    gf1_reset_irq(gf1_irq, midi_irq);
    restore_flags();
    gf1_flags &= ~1;
    return 0;
}

static void gf1_set_interface(void)
{
    unsigned char irq, dma;

    /* Bit 6 selects a shared line. Separate lines use two 3-bit selectors. */
    irq = GF1_LATCH(gf1_irq_latch, gf1_irq);
    if (gf1_irq == midi_irq)
        irq |= 0x40;
    else
        irq |= GF1_LATCH(gf1_irq_latch, midi_irq) << 3;
    dma = GF1_LATCH(gf1_dma_latch, gf1_channel_out);
    if (gf1_channel_out == gf1_channel_in)
        dma |= 0x40;
    else
        dma |= GF1_LATCH(gf1_dma_latch, gf1_channel_in) << 3;
    save_flags();
    outp(gf1_reg_control, 5);
    outp(gf1_mix_control, mixer_mask);
    outp(gf1_irqdma_control, 0);
    outp(gf1_reg_control, 0);
    outp(gf1_mix_control, mixer_mask);
    outp(gf1_irqdma_control, (unsigned char)(dma | 0x80));
    outp(gf1_mix_control, (unsigned char)(mixer_mask | 0x40));
    outp(gf1_irqdma_control, irq);
    outp(gf1_mix_control, mixer_mask);
    outp(gf1_irqdma_control, dma);
    outp(gf1_mix_control, (unsigned char)(mixer_mask | 0x40));
    outp(gf1_irqdma_control, irq);
    outp(gf1_reg_control, 0);
    mixer_mask |= 8;
    outp(gf1_mix_control, mixer_mask);
    outp(gf1_reg_control, 0);
    restore_flags();
}

void reset_ultra(int voices)
{
    unsigned short i;

    if (voices < 14)
        voices = 14;
    if (voices > 32)
        voices = 32;
    save_flags();
    /* Reset every voice before selecting the requested playback count. */
    gf1_voices = 32;
    outp(gf1_register_select, MASTER_RESET);
    outp(gf1_data_high, 0);
    gf1_delay();
    gf1_delay();
    outp(gf1_register_select, MASTER_RESET);
    outp(gf1_data_high, 1);
    gf1_delay();
    gf1_delay();
    outp(gf1_register_select, ACTIVE_VOICES);
    outp(gf1_data_high, (unsigned char)((gf1_voices - 1) | 0xc0));
    clear_gf1_ints();
    for (i = 0; i < gf1_voices; i++) {
        outp(gf1_page_register, i);
        outp(gf1_register_select, VOICE_CONTROL);
        outp(gf1_data_high, 3);
        gf1_delay();
        outp(gf1_data_high, 3);
        outp(gf1_register_select, RAMP_CONTROL);
        outp(gf1_data_high, 3);
        gf1_delay();
        outp(gf1_data_high, 3);
        outp(gf1_register_select, START_HIGH);
        outpw(gf1_data_low, 0);
        outp(gf1_register_select, START_LOW);
        outpw(gf1_data_low, 0);
        outp(gf1_register_select, END_HIGH);
        outpw(gf1_data_low, 0);
        outp(gf1_register_select, END_LOW);
        outpw(gf1_data_low, 0);
        outp(gf1_register_select, RAMP_RATE);
        outp(gf1_data_high, 0x3f);
        outp(gf1_register_select, RAMP_START);
        outp(gf1_data_high, 5);
        outp(gf1_register_select, RAMP_END);
        outp(gf1_data_high, 0xfb);
        outp(gf1_register_select, VOICE_VOLUME);
        outpw(gf1_data_low, 0x500);
        outp(gf1_register_select, CURRENT_HIGH);
        outpw(gf1_data_low, 0);
        outp(gf1_register_select, CURRENT_LOW);
        outpw(gf1_data_low, 0x6000);
    }
    clear_gf1_ints();
    gf1_voices = voices;
    outp(gf1_register_select, ACTIVE_VOICES);
    outp(gf1_data_high, (unsigned char)((gf1_voices - 1) | 0xc0));
    clear_gf1_ints();
    outp(gf1_register_select, MASTER_RESET);
    outp(gf1_data_high, 7);
    gf1_delay();
    gf1_delay();
    restore_flags();
}
