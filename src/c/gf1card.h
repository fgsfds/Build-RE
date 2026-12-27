#ifndef LOT7P_GF1_CARD_H
#define LOT7P_GF1_CARD_H

/* Register numbers and I/O used during card reset and shutdown.
   Adapted from Deer-RE GF1INIT. See LICENSES/README.md. */
enum {
    VOICE_CONTROL = 0, START_HIGH = 2, START_LOW = 3, END_HIGH = 4, END_LOW = 5,
    RAMP_RATE = 6, RAMP_START = 7, RAMP_END = 8, VOICE_VOLUME = 9,
    CURRENT_HIGH = 0x0a, CURRENT_LOW = 0x0b, RAMP_CONTROL = 0x0d,
    ACTIVE_VOICES = 0x0e, DMA_CONTROL = 0x41, TIMER_CONTROL = 0x45,
    SAMPLE_CONTROL = 0x49, MASTER_RESET = 0x4c, READ_VOLUME = 0x89,
    READ_RAMP = 0x8d, IRQ_SOURCE = 0x8f
};

extern unsigned short lot7p_voice_status_port;
extern volatile unsigned short lot7p_voice_count;
extern void lot7p_voice_io_delay(void);
extern unsigned lot7p_read_port_word(unsigned);
extern void lot7p_clear_voice_interrupts(void);
extern void lot7p_ramp_down_voices(void);
extern void lot7p_reset_voice_card(int);

#endif
