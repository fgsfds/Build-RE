/* Count played bytes up to the current Gravis voice address. */
#include "gf1drv.h"
#include "gf1play.h"
#include "gf1lock.h"

unsigned inpw(unsigned);
unsigned long make_physical_address(unsigned short, unsigned short, unsigned short);
#pragma aux gf1_leave modify exact [eax];

/* Zero-extend the format selector before passing the low word.
 * gf1_leave preserves EDX even when it drains the deferred interrupt. */
unsigned format_in_eax(unsigned);
#pragma aux format_in_eax = parm nomemory [eax] value [eax] modify exact [];
unsigned long position_in_edx(unsigned long);
#pragma aux position_in_edx = parm nomemory [edx] value [edx] modify exact [];

/* Keep the high word in SI through both intervening port reads. */
unsigned short high_sample(unsigned short);
#pragma aux high_sample = parm nomemory [si] value [si] modify exact [];

unsigned long gf1_digital_position(int voice)
{
    /* Playback wraps playing at BUFFER_COUNT before publishing the
     * next slot. The voice is one of the 32 initialized hardware slots. */
    struct dig_status *d = &dig_voice_status[voice];
    unsigned char state;
    unsigned short first, high, low;
    unsigned long result, base, length;

    save_flags();
    gf1_enter1();
    state = d->state_low & VOICE_MODE;
    if (state) {
        if (state == VOICE_RUNNING && d->buffers[d->playing].flags) {
            outp(gf1_page_register, voice);
            /* Retry if the high word changed across the low word. */
            do {
                outp(gf1_register_select, 0x8a);
                first = high = inpw(gf1_data_low);
                outp(gf1_register_select, 0x8b);
                low = inpw(gf1_data_low);
                outp(gf1_register_select, 0x8a);
            } while (first != (unsigned short)inpw(gf1_data_low));
            result = make_physical_address(low, high_sample(high),
                        format_in_eax(!(d->type & TYPE_8BIT)));
            base = d->buffers[d->playing].address;
            length = d->buffers[d->playing].length;
            if (result <= base)
                result = position_in_edx(length);
            else
                result = position_in_edx(result - base);
            if (d->type & TYPE_STEREO)
                result += result;
            result = position_in_edx(result + d->played);
            gf1_leave();
            restore_flags();
            return result;
        }
        result = position_in_edx(d->played);
        gf1_leave();
        restore_flags();
        return result;
    }
    result = position_in_edx(0);
    gf1_leave();
    restore_flags();
    return result;
}
