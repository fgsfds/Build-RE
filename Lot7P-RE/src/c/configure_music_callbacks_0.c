/* Apogee Sound System MUSIC.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

#include "musiccfg.h"

extern volatile int lot7p_music_error;
extern int lot7p_probe_music_backend_0(void);
#pragma aux lot7p_probe_music_backend_0 value [eax] modify exact [eax]
extern void lot7p_initialize_music_backend_0(int);
#pragma aux lot7p_initialize_music_backend_0 parm [eax] modify exact [eax]
extern int lot7p_probe_optional_music(void);
#pragma aux lot7p_probe_optional_music value [eax] modify exact [eax]
extern void lot7p_initialize_optional_music(void);
#pragma aux lot7p_initialize_optional_music modify exact [eax]
extern int lot7p_install_music_configuration(struct lot7p_music_configuration *);
#pragma aux lot7p_install_music_configuration parm [eax] value [eax] modify exact [eax]
extern void lot7p_music0_slot0(void), lot7p_music0_slot1(void), lot7p_music0_slot3(void);
extern void lot7p_music0_slot4(void), lot7p_music0_slot6(void);
extern void lot7p_music_optional_slot9(void), lot7p_music_optional_slot10(void);

/* Preserve Watcom register lifetimes without emitting instructions. */
int lot7p_config0_error_bx(int);
#pragma aux lot7p_config0_error_bx = parm [ebx] value [ebx] modify exact []
int lot7p_config0_error_dx(int);
#pragma aux lot7p_config0_error_dx = parm [edx] value [edx] modify exact []
int lot7p_config0_result_ax(int);
#pragma aux lot7p_config0_result_ax = parm [eax] value [eax] modify exact []
int lot7p_config0_result_cx(int);
#pragma aux lot7p_config0_result_cx = parm [ecx] value [ecx] modify exact []
int lot7p_config0_device_bx(int);
#pragma aux lot7p_config0_device_bx = parm [ebx] value [ebx] modify exact []

int lot7p_configure_music_callbacks_0(int, struct lot7p_music_configuration *, int);
#pragma aux lot7p_configure_music_callbacks_0 parm [eax] [edx] [ebx] value [eax] modify exact [eax edx]
int lot7p_configure_music_callbacks_0(int device, struct lot7p_music_configuration *configuration, int port)
{
    int status, result, error;
    (void)port;

    device = lot7p_config0_device_bx(device);
    status = lot7p_probe_music_backend_0();
    result = 0;
    if (!status) {
        error = lot7p_config0_error_bx(5);
        status = lot7p_config0_result_ax(-1);
        lot7p_music_error = error;
        return lot7p_config0_result_ax(status);
    }

    lot7p_initialize_music_backend_0(device);
    configuration->slots[0] = lot7p_music0_slot0;
    configuration->slots[1] = lot7p_music0_slot1;
    configuration->slots[3] = lot7p_music0_slot3;
    configuration->slots[4] = lot7p_music0_slot4;
    configuration->slots[6] = lot7p_music0_slot6;
    configuration->slots[2] = 0;
    configuration->slots[5] = 0;
    configuration->slots[7] = 0;
    configuration->slots[8] = 0;
    configuration->slots[9] = 0;
    configuration->slots[10] = 0;

    /* SetVolume and GetVolume are optional. Watcom removes the repeated
       clears for PAS and AdLib but still compares their device numbers. */
    switch ((unsigned)device) {
    case 0:
        if (lot7p_probe_optional_music()) {
            lot7p_initialize_optional_music();
            configuration->slots[9] = lot7p_music_optional_slot9;
            configuration->slots[10] = lot7p_music_optional_slot10;
        } else {
            configuration->slots[9] = 0;
            configuration->slots[10] = 0;
        }
        break;
    case 1:
        configuration->slots[9] = 0;
        configuration->slots[10] = 0;
        break;
    case 2:
        configuration->slots[9] = 0;
        configuration->slots[10] = 0;
        break;
    }

    if (lot7p_install_music_configuration(configuration)) {
        error = lot7p_config0_error_dx(1);
        result = lot7p_config0_result_cx(-1);
        lot7p_music_error = error;
    }
    return lot7p_config0_result_cx(result);
}

/* Request alignment of the following entry. */
int lot7p_music_config0_end(void) { return 0; }
