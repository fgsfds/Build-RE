/* Adapted from the GF1WAVE member and packed wave record in Deer-RE.
   See LICENSES/README.md. */
#include "voiceirq.h"

#pragma pack(1)
struct gf1_wave {
    unsigned long loop_start, loop_end;
    unsigned char reserved_08[12];
    unsigned long address;
    unsigned short reserved_18, sample_rate, reserved_1c;
    unsigned short start_low, start_high, loop_start_low, loop_start_high;
    unsigned short loop_end_low, loop_end_high, end_low, end_high, rate;
    unsigned long size;
    unsigned char fractions, reserved_35[19], modes;
};
#pragma pack()
typedef char wave_record_size[sizeof(struct gf1_wave) == 73 ? 1 : -1];

extern volatile unsigned short lot7p_voice_count;
extern unsigned short lot7p_gf1_rates[33];
extern unsigned long lot7p_voice_support_35a80(unsigned long);

int lot7p_gf1_update_waveform(struct gf1_wave *wave)
{
    unsigned long addr, start, converted;

    lot7p_irq_off();
    lot7p_increment_voice_critical_depth();
    start = wave->address;
    if (wave->modes & 1)
        addr = lot7p_voice_support_35a80(start);
    else
        addr = start;
    wave->start_low = (addr & 0x7f) << 9;
    wave->start_high = (addr >> 7) & 0x1fff;

    /* The loop endpoints store their fractional parts as two nibbles
       in a shared byte, below the seven low integer bits. */
    start += wave->loop_start;

    if (wave->modes & 1)
        addr = lot7p_voice_support_35a80(start);
    else
        addr = start;
    wave->loop_start_low = (addr & 0x7f) << 9;
    wave->loop_start_high = (addr >> 7) & 0x1fff;
    wave->loop_start_low |= (wave->fractions & 15) << 5;

    start = wave->address + wave->loop_end;
    if (wave->modes & 1)
        converted = lot7p_voice_support_35a80(start);
    else
        converted = start;
    wave->loop_end_low = (converted & 0x7f) << 9;
    wave->loop_end_high = (converted >> 7) & 0x1fff;
    wave->loop_end_low |= (wave->fractions & 0xf0) << 1;

    start = wave->address;
    if (wave->modes & 1) {
        start += wave->size - 2;
        addr = lot7p_voice_support_35a80(start);
    } else {
        start += wave->size;
        addr = start - 1;
    }
    wave->end_low = (addr & 0x7f) << 9;
    wave->end_high = (addr >>= 7) & 0x1fff;

    /* Lot7P indexes a table with 14 leading zero entries. */
    wave->rate = (((unsigned long)lot7p_gf1_rates[lot7p_voice_count] << 9)
                  + (wave->sample_rate >> 1)) / wave->sample_rate;
    lot7p_leave_voice_critical();
    lot7p_irq_restore();
    return 0;
}
