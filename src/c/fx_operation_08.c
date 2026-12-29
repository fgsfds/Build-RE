/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

extern int lot7p_fx08_backend0(char *, int, int, int, int, unsigned long);
#pragma aux lot7p_fx08_backend0 parm routine [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx08_backend5(char *, int, int, int, int, unsigned long);
#pragma aux lot7p_fx08_backend5 parm routine [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx08_backend2(char *, int, int, unsigned long);
#pragma aux lot7p_fx08_backend2 parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx08_backend7(char *, int, unsigned long);
#pragma aux lot7p_fx08_backend7 parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]

/* Keep the angle in EBX across the stacked callback and priority. */
extern int keep_angle(int, unsigned long, int);
#pragma aux keep_angle = parm nomemory [ebx] [ecx] [edi] value [ebx] modify exact []
extern int error_si(int);
#pragma aux error_si = parm [esi] value [esi] modify exact []
extern int error_bx(int);
#pragma aux error_bx = parm [ebx] value [ebx] modify exact []
extern int error_cx(int);
#pragma aux error_cx = parm [ecx] value [ecx] modify exact []
extern int error_dx(int);
#pragma aux error_dx = parm [edx] value [edx] modify exact []
extern int status_ax(int);
#pragma aux status_ax = parm [eax] value [eax] modify exact []

/* FX_PlayVOC3D. Both software volume conversions wrap in 32 bits. */
int lot7p_fx_operation_08(char *sample, int pitch_offset, int angle, int distance,
                          int priority, unsigned long callback_value)
{
    int handle, error;

    switch (lot7p_fx_device) {
    case 0: case 1: case 6:
        handle = lot7p_fx08_backend0(sample, pitch_offset, keep_angle(angle, callback_value, priority),
                                     distance, priority, callback_value);
        if (handle != -1)
            break;
        error = error_si(3);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    case 5:
        handle = lot7p_fx08_backend5(sample, pitch_offset, angle,
                                     (int)(255U - (unsigned)distance), priority, callback_value);
        if (handle != -1)
            break;
        error = error_bx(1);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    case 2:
        handle = lot7p_fx08_backend2(sample, (int)(255U - (unsigned)distance), priority, callback_value);
        if (handle >= 0)
            break;
        error = error_cx(1);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    case 7:
        handle = lot7p_fx08_backend7(sample, priority, callback_value);
        if (handle >= 0)
            break;
        error = error_dx(1);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    default:
        lot7p_fx_error = 2;
        handle = -1;
    }
    return handle;
}

/* Request the original inter-function alignment. */
int lot7p_fx08_end(void) { return 0; }
