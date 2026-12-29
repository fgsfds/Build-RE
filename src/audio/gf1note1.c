#include "gf1abi.h"
#include "gf1drv.h"
#include "gf1lock.h"

#include "gf1notes.h"

unsigned inpw(unsigned);

/* The driver enables at most 32 voices. Read the selected voice's
 * 12-bit volume while the register pair is protected. The two peak
 * queries discard the bottom eight units of hardware volume. */
unsigned gf1_midi_get_volume(unsigned voice)
{
    unsigned volume;
    save_flags();
    gf1_enter1();
    outp(gf1_page_register, voice);
    outp(gf1_register_select, 0x89);
    volume = inpw(gf1_data_low);
    gf1_leave();
    restore_flags();
    return volume >> 4;
}

unsigned gf1_midi_get_master_volume(void)
{
    unsigned voice, level, peak = 0;
    for (voice = 0; voice < gf1_voices; ++voice) {
        level = gf1_midi_get_volume(voice);
        if (level > peak)
            peak = level;
    }
    if (peak <= 8)
        peak = 0;
    else
        peak -= 8;
    return peak;
}

unsigned gf1_midi_get_channel_volume(int channel)
{
    unsigned voice, level, peak = 0;
    struct note_voice *v = voice_status;

    for (voice = 0; voice < gf1_voices; ++voice, ++v) {
        if ((v->flags & 1) && v->channel == (unsigned char)channel) {
            level = gf1_midi_get_volume(voice);
            if (level > peak)
                peak = level;
        }
    }
    if (peak <= 8)
        peak = 0;
    else
        peak -= 8;
    return peak;
}

/* The caller supplies one slot per voice. A zero key marks no note. */
unsigned gf1_midi_get_channel_notes(int channel, unsigned *notes)
{
    unsigned count = 0;
    unsigned voice;
    struct note_voice *v = voice_status;
    struct note *p = note_status;

    for (voice = 0; voice < gf1_voices; ++voice, ++v, ++p) {
        if ((v->flags & 1) && v->channel == (unsigned char)channel &&
            p->key != 0)
            notes[count++] = p->key;
    }
    return count;
}
