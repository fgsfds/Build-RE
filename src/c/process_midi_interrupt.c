/* MIDI callbacks share the slots initialized by initialize_voice_callbacks. */
#include "voiceio.h"
#include "gf1irq.h"

extern unsigned short lot7p_voice_status_port, lot7p_midi_status_port, lot7p_midi_data_port;
extern volatile unsigned lot7p_voice_interrupt_depth;
extern volatile unsigned lot7p_voice_callback_words[11];

/* Keep the byte read in EAX until the receiver is known to be present. */
extern unsigned midi_data(unsigned);
#pragma aux midi_data = parm [eax] value [eax] modify exact []

typedef void (*send_fn)(void);
typedef void (*receive_fn)(unsigned, unsigned);
#define send_callback ((send_fn)lot7p_voice_callback_words[9])
#define receive_callback ((receive_fn)lot7p_voice_callback_words[10])

void lot7p_process_midi_interrupt(void)
{
    unsigned status, control, data;

    lot7p_irq_off();
    ++lot7p_voice_interrupt_depth;
    status = lot7p_read_port_byte(lot7p_voice_status_port);
    if (status & 3) {
        control = lot7p_read_port_byte(lot7p_midi_status_port);
        if ((status & 1) && send_callback)
            send_callback();
        if (status & 2) {
            data = lot7p_read_port_byte(lot7p_midi_data_port);
            if (receive_callback)
                receive_callback(control, midi_data(data));
        }
    }
    --lot7p_voice_interrupt_depth;
    lot7p_irq_restore();
}
