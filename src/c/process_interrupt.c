#include "voiceio.h"
#include "gf1irq.h"

extern volatile unsigned short lot7p_voice_critical_depth, lot7p_voice_pending_flags;
extern volatile unsigned lot7p_voice_callback_words[11];
extern unsigned lot7p_voice_io_state;
extern unsigned lot7p_poll_voice_irq(void);
extern void disable_voice_irq(void);
#pragma aux disable_voice_irq = "cli" modify exact []

/* The 8Fh status byte survives the first mask and both sets of
   callbacks. Consume the port result in AL without emitting code. */
extern void hold_source(unsigned char);
#pragma aux hold_source = parm [al] modify exact [eax]

typedef int (*voice_event)(int);
typedef int (*timer_event)(void);
#define transfer ((voice_event)lot7p_voice_callback_words[1])
#define complete ((voice_event)lot7p_voice_callback_words[2])
#define wave ((voice_event)lot7p_voice_callback_words[3])
#define wave_end ((voice_event)lot7p_voice_callback_words[4])
#define volume ((voice_event)lot7p_voice_callback_words[5])
#define volume_end ((voice_event)lot7p_voice_callback_words[6])
#define timer1 ((timer_event)lot7p_voice_callback_words[7])
#define timer2 ((timer_event)lot7p_voice_callback_words[8])

void lot7p_process_interrupt(void)
{
    unsigned waves, volumes, status, mask, voice;
    unsigned char source;

    lot7p_irq_off();
    lot7p_voice_critical_depth++;
    waves = 0;
    volumes = 0;
    while ((status = lot7p_poll_voice_irq()) || (lot7p_voice_pending_flags & 4)) {
        /* A deferred DMA completion can be pending with no fresh
           interrupt bit. Service playback before recording. */
        if ((status & 0x80) || (lot7p_voice_pending_flags & 4)) {
            lot7p_write_port_byte(lot7p_voice_select_port, 0x41);
            if ((lot7p_read_port_byte(lot7p_voice_data_port) & 0x40) ||
                (lot7p_voice_pending_flags & 4)) {
                lot7p_voice_pending_flags &= ~4;
                if (transfer && !transfer(1) && complete)
                    complete(1);
            }
            lot7p_write_port_byte(lot7p_voice_select_port, 0x49);
            if ((lot7p_read_port_byte(lot7p_voice_data_port) & 0x40) &&
                transfer && !transfer(0) && complete)
                complete(0);
        }
        /* Pulse the corresponding enable bit before the timer call.
           A nonzero return unregisters that handler. */
        if (status & 4) {
            lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
            lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_io_state & ~4u);
            lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_io_state);
            if (timer1 && timer1())
                lot7p_voice_callback_words[7] = 0;
        }
        if (status & 8) {
            lot7p_write_port_byte(lot7p_voice_select_port, 0x45);
            lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_io_state & ~8u);
            lot7p_write_port_byte(lot7p_voice_data_port, lot7p_voice_io_state);
            if (timer2 && timer2())
                lot7p_voice_callback_words[8] = 0;
        }
        if (!(status & 0x60))
            continue;
        /* The two high bits are active low. Track repeat requests
           independently for the waveform and volume of each voice. */
        for (;;) {
            disable_voice_irq();
            lot7p_write_port_byte(lot7p_voice_select_port, 0x8f);
            source = lot7p_read_port_byte(lot7p_voice_data_port) & 0xff;
            hold_source(source);
            if ((source & 0xc0) == 0xc0)
                break;
            voice = source & 31;
            mask = 1U << voice;
            if (!(source & 0x80)) {
                if (waves & mask)
                    waves &= ~mask;
                else if ((wave && wave(voice)) || (wave_end && wave_end(voice)))
                    waves |= mask;
            }
            if (!(source & 0x40)) {
                if (volumes & mask)
                    volumes &= ~mask;
                else if ((volume && volume(voice)) || (volume_end && volume_end(voice)))
                    volumes |= mask;
            }
            lot7p_poll_voice_irq();
        }
    }
    lot7p_voice_critical_depth--;
    lot7p_irq_restore();
}
