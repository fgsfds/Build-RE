/* SPDX-License-Identifier: GPL-2.0-or-later
 * Adapted from Apogee PITCH_Init and PITCH_GetScale, June 14, 1993, James R. Dose.
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1993 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's shared state and Watcom ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

#define DETUNE_STEPS 25

extern int lot7p_pitch_table_ready;
extern unsigned long lot7p_pitch_table[12][DETUNE_STEPS];
extern double pow(double, double);
#pragma intrinsic(pow)

typedef char pitch_table_model[(sizeof(int) == 4 && sizeof(unsigned long) == 4 &&
                                sizeof(double) == 8 &&
                                (int)0x80000000UL == (-2147483647 - 1)) ? 1 : -1];

void lot7p_build_pitch_table(void)
{
    int note;
    int detune;

    if (!lot7p_pitch_table_ready) {
        for (note = 0; note < 12; note++) {
            for (detune = 0; detune < DETUNE_STEPS; detune++) {
                /* Watcom folds this divisor to the original binary64 reciprocal.
                 * The exponent is in [0, 1), so every 16.16 result fits. */
                lot7p_pitch_table[note][detune] = (unsigned long)(0x10000 *
                    pow(2, (note * DETUNE_STEPS + detune) / (12.0 * DETUNE_STEPS)));
            }
        }
        lot7p_pitch_table_ready = 1;
    }
}

/* Watcom's variable shifts use only the low five bits of CL. Preserve this
 * for every int input, including shifts outside the range of a C shift. */
unsigned long shift_down(unsigned long, unsigned char);
#pragma aux shift_down = "shr esi,cl" parm [esi] [cl] value [esi] modify exact [esi]
unsigned long shift_up(unsigned long, unsigned char);
#pragma aux shift_up = "shl esi,cl" parm [esi] [cl] value [esi] modify exact [esi]

unsigned long lot7p_pitch_scale(int pitch)
{
    unsigned long scale;
    int octaveshift;
    int noteshift;
    int note;
    int detune;

    if (!lot7p_pitch_table_ready)
        lot7p_build_pitch_table();
    if (pitch == 0)
        return lot7p_pitch_table[0][0];

    noteshift = pitch % 1200;
    if (noteshift < 0)
        noteshift += 1200;

    note = noteshift / 100;
    detune = (noteshift % 100) / (100 / DETUNE_STEPS);
    scale = lot7p_pitch_table[note][detune];

    /* Subtract modulo 2^32, then use Watcom's signed IDIV. The quotient
     * magnitude is at most 1789569, so its negation always fits. */
    octaveshift = (int)((unsigned)pitch - (unsigned)noteshift) / 1200;
    if (octaveshift < 0) {
        octaveshift = -octaveshift;
        scale = shift_down(scale, octaveshift);
    } else {
        scale = shift_up(scale, octaveshift);
    }
    return scale;
}
