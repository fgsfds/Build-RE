/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

extern unsigned lot7p_fx_mix_rate;

extern int lot7p_fx00_backend0(int, unsigned, int, int);
#pragma aux lot7p_fx00_backend0 parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx00_backend5(void);
#pragma aux lot7p_fx00_backend5 parm [] value [eax] modify exact [eax]
extern int lot7p_fx00_backend2(void);
#pragma aux lot7p_fx00_backend2 parm [] value [eax] modify exact [eax]
extern int lot7p_fx00_backend7(void);
#pragma aux lot7p_fx00_backend7 parm [] value [eax] modify exact [eax]

/* Load the stacked rate before writing the two shared settings. */
extern unsigned rate_cx(unsigned);
#pragma aux rate_cx = parm [ecx] value [ecx] modify exact []
extern int status_si(int);
#pragma aux status_si = parm [esi] value [esi] modify exact []

/* FX_Init */
int lot7p_fx_operation_00(int device, int voices, int channels, int sample_bits, unsigned mix_rate)
{
    int status, mode;
    mix_rate = rate_cx(mix_rate);

    lot7p_fx_device = device;
    lot7p_fx_mix_rate = mix_rate;
    status = status_si(0);
    switch (device) {
    case 0: case 1: case 6:
        mode = 0;
        if (channels == 2)
            mode = 1;
        if (sample_bits == 16)
            mode |= 2;
        if (lot7p_fx00_backend0(device, lot7p_fx_mix_rate, voices, mode) == 0)
            break;
        lot7p_fx_error = 3;
        status = -1;
        break;
    case 5:
        if (lot7p_fx00_backend5() == 0)
            break;
        lot7p_fx_error = 1;
        status = -1;
        break;
    case 2:
        if (lot7p_fx00_backend2() == 0)
            break;
        lot7p_fx_error = 3;
        status = -1;
        break;
    case 7:
        if (lot7p_fx00_backend7() == 0)
            break;
        lot7p_fx_error = 3;
        status = -1;
        break;
    default:
        lot7p_fx_error = 2;
        status = -1;
    }
    return status;
}

/* Request the original inter-function alignment. */
int lot7p_fx00_end(void) { return 0; }
