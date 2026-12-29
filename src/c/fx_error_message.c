/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

/* Route each result through EDX before returning in EAX. */
extern const char *keep_text(const char *);
#pragma aux keep_text = parm nomemory [edx] value [edx] modify exact nomemory []

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;
extern const char lot7p_fx_ok[], lot7p_fx_invalid_device[], lot7p_fx_invalid_voc[];
extern const char lot7p_fx_unknown_error[], lot7p_fx_ultrasound_error[];
extern const char *lot7p_blaster_message(int);
extern const char *lot7p_pas_message(int);
extern const char *lot7p_adlib_message(int);
extern const char *lot7p_sound_source_message(int);
extern const char *lot7p_multivoc_message(int);

/* Device error for 3, 4 or an unknown device returns the incoming EDX.
   Model the original register explicitly, even if it holds no valid text. */
extern const char *saved_message(void);
#pragma aux saved_message = value [edx] modify exact []

const char *lot7p_fx_error_message(int error)
{
    const char *message = saved_message();
    switch (error) {
    case -2: case -1:
        message = keep_text(lot7p_fx_error_message(lot7p_fx_error));
        break;
    case 0: message = keep_text(lot7p_fx_ok); break;
    case 1:
        switch (lot7p_fx_device) {
        case 0: message = keep_text(lot7p_blaster_message(-1)); break;
        case 1: message = keep_text(lot7p_pas_message(-1)); break;
        case 2: message = keep_text(lot7p_adlib_message(-1)); break;
        case 5: message = keep_text(lot7p_fx_ultrasound_error); break;
        case 6: message = keep_text(lot7p_sound_source_message(-1)); break;
        }
        break;
    case 2: message = keep_text(lot7p_fx_invalid_device); break;
    case 3: message = keep_text(lot7p_multivoc_message(-1)); break;
    case 4: message = keep_text(lot7p_fx_invalid_voc); break;
    default: message = keep_text(lot7p_fx_unknown_error); break;
    }
    return message;
}
