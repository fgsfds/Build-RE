#include "gf1drv.h"
#include "gf1lock.h"
#include "gf1abi.h"

extern unsigned short gf1_freq_divisor[19];

/* Preserve the original unsigned DIV fault on a zero sample rate. */
extern unsigned long divide_rate(unsigned long, unsigned long);
#pragma aux divide_rate = "xor edx,edx" "div ecx" parm [eax] [ecx] value [eax] modify exact [edx];

/* The loop fractions share a byte. Place each nibble below the
 * integer bits of that endpoint's low address register. */
int gf1_update_waveform(struct wave_struct *wave)
{
    unsigned long addr, start, converted, numerator;

    save_flags();
    gf1_enter1();
    start = wave->address;
    if (wave->modes & 1)
        addr = convert_to_16bit(start);
    else
        addr = start;
    wave->start_low = (addr & 0x7f) << 9;
    wave->start_high = (addr >> 7) & 0x1fff;
    start += wave->loop_start;

    if (wave->modes & 1)
        addr = convert_to_16bit(start);
    else
        addr = start;
    wave->loop_start_low = (addr & 0x7f) << 9;
    wave->loop_start_high = (addr >>= 7) & 0x1fff;
    wave->loop_start_low |= (wave->fractions & 15) << 5;

    start = wave->address + wave->loop_end;
    if (wave->modes & 1)
        converted = convert_to_16bit(start);
    else
        converted = start;
    wave->loop_end_low = (converted & 0x7f) << 9;
    wave->loop_end_high = (converted >> 7) & 0x1fff;
    wave->loop_end_low |= (wave->fractions & 0xf0) << 1;

    start = wave->address;
    if (wave->modes & 1) {
        start += wave->size - 2;
        addr = convert_to_16bit(start);
    } else {
        start += wave->size;
        addr = start - 1;
    }
    wave->end_low = (addr & 0x7f) << 9;
    wave->end_high = (addr >>= 7) & 0x1fff;

    /* reset_ultra publishes a voice count of 14..32 before patch loading. */
    numerator = ((unsigned long)gf1_freq_divisor[gf1_voices - 14] << 9)
                + (wave->sample_rate >> 1);
    wave->rate = divide_rate(numerator, wave->sample_rate);
    gf1_leave();
    restore_flags();
    return 0;
}
