/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

extern int lot7p_fx06_backend0(int, int);
#pragma aux lot7p_fx06_backend0 parm [eax] [edx] value [eax] modify exact [eax edx ecx]
extern int lot7p_fx06_backend5(int, int);
#pragma aux lot7p_fx06_backend5 parm [eax] [edx] value [eax] modify exact [eax edx ecx]

/* Empty register constraints preserve the two error paths. */
extern int error_cx(int);
#pragma aux error_cx = parm [ecx] value [ecx] modify exact []
extern int error_dx(int);
#pragma aux error_dx = parm [edx] value [edx] modify exact []
extern int status_ax(int);
#pragma aux status_ax = parm [eax] value [eax] modify exact []

int lot7p_fx_operation_06(int, int);
#pragma aux lot7p_fx_operation_06 parm [eax] [edx] value [eax] modify exact [eax edx]

/* FX_SetPitch */
int lot7p_fx_operation_06(int handle, int pitch_offset)
{
    int device = lot7p_fx_device;
    int status = 0, error;

    switch (device) {
    case 0: case 1: case 6:
        status = lot7p_fx06_backend0(handle, pitch_offset);
        if (status != -1)
            break;
        error = error_cx(3);
        status = status_ax(-2);
        lot7p_fx_error = error;
        return status;
    case 5:
        status = lot7p_fx06_backend5(handle, pitch_offset);
        /* The UltraSound path tests the incoming handle. */
        if (handle == -1)
            lot7p_fx_error = 1;
        return status;
    case 3: case 4: default:
        error = error_dx(2);
        status = status_ax(-1);
        lot7p_fx_error = error;
        break;
    case 2: case 7:
        break;
    }
    return status;
}

/* Request the original inter-function alignment. */
int lot7p_fx06_end(void) { return 0; }
