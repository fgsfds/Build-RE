/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

struct fx_device { int max_voices, max_bits, max_channels; };
/* BLASTER_SetCardSettings takes all six settings by value. */
struct blaster_config { int settings[6]; };
typedef char fx_layout[(sizeof(struct fx_device) == 12 && sizeof(struct blaster_config) == 24) ? 1 : -1];

extern int lot7p_blaster_get_env(struct blaster_config *);
#pragma aux lot7p_blaster_get_env parm [eax] value [eax] modify exact [eax]
extern void lot7p_blaster_configure(struct blaster_config);
#pragma aux lot7p_blaster_configure parm routine [] modify exact [eax]
extern int lot7p_blaster_init(void);
#pragma aux lot7p_blaster_init parm [] value [eax] modify exact [eax]
extern int lot7p_blaster_info(int *, int *);
#pragma aux lot7p_blaster_info parm [eax] [edx] value [eax] modify exact [eax edx]
extern int lot7p_pas_init(void);
#pragma aux lot7p_pas_init parm [] value [eax] modify exact [eax]
extern int lot7p_pas_info(int *, int *);
#pragma aux lot7p_pas_info parm [eax] [edx] value [eax] modify exact [eax edx]
extern int lot7p_fx00_backend5(void);
#pragma aux lot7p_fx00_backend5 parm [] value [eax] modify exact [eax]
extern int lot7p_sound_source_init(int);
#pragma aux lot7p_sound_source_init parm [eax] value [eax] modify exact [eax]

/* FX_SetupCard */
int lot7p_detect_fx_device(int device, struct fx_device *caps)
{
    struct blaster_config config;
    int status;

    lot7p_fx_device = device;
    status = 0;
    switch (device) {
    case 0:
        if (lot7p_blaster_get_env(&config) != 0) {
            lot7p_fx_error = 1;
            status = -1;
            break;
        }
        lot7p_blaster_configure(config);
        if (lot7p_blaster_init() != 0) {
            lot7p_fx_error = 1;
            status = -1;
            break;
        }
        caps->max_voices = 8;
        lot7p_blaster_info(&caps->max_bits, &caps->max_channels);
        break;
    case 1:
        if (lot7p_pas_init() != 0) {
            lot7p_fx_error = 1;
            status = -1;
            break;
        }
        caps->max_voices = 8;
        lot7p_pas_info(&caps->max_bits, &caps->max_channels);
        break;
    case 2: case 7:
        caps->max_voices = status;
        caps->max_bits = status;
        caps->max_channels = status;
        break;
    case 3: case 4:
        caps->max_voices = 0;
        caps->max_bits = 0;
        caps->max_channels = 0;
        break;
    case 5:
        if (lot7p_fx00_backend5() != 0) {
            lot7p_fx_error = 1;
            status = -1;
            break;
        }
        caps->max_voices = 8;
        caps->max_bits = status;
        caps->max_channels = status;
        break;
    case 6:
        if (lot7p_sound_source_init(0x378) != 0) {
            lot7p_fx_error = 1;
            status = -1;
            break;
        }
        caps->max_voices = 8;
        caps->max_bits = 8;
        caps->max_channels = 1;
        break;
    default:
        lot7p_fx_error = 2;
        status = -1;
    }
    return status;
}
