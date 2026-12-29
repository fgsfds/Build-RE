/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

extern int lot7p_fx07_backend0(char *, int, int, int, int, int, unsigned long);
#pragma aux lot7p_fx07_backend0 parm routine [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx07_backend5(char *, int, int, int, int, unsigned long);
#pragma aux lot7p_fx07_backend5 parm routine [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx07_backend2(char *, int, int, unsigned long);
#pragma aux lot7p_fx07_backend2 parm [eax] [edx] [ebx] [ecx] value [eax] modify exact [eax ebx ecx edx]
extern int lot7p_fx07_backend7(char *, int, unsigned long);
#pragma aux lot7p_fx07_backend7 parm [eax] [edx] [ebx] value [eax] modify exact [eax ebx edx]

/* Keep priority in EBX and callback value in ECX until Watcom stacks
   the right channel. These constraints emit no instructions. */
extern int keep_pitch(int, int);
#pragma aux keep_pitch = parm nomemory [edx] [ebx] value [edx] modify exact []
extern int keep_left(int, unsigned long);
#pragma aux keep_left = parm nomemory [edi] [ecx] value [edi] modify exact []
extern int error_bx(int);
#pragma aux error_bx = parm [ebx] value [ebx] modify exact []
extern int error_cx(int);
#pragma aux error_cx = parm [ecx] value [ecx] modify exact []
extern int error_dx(int);
#pragma aux error_dx = parm [edx] value [edx] modify exact []
extern int status_ax(int);
#pragma aux status_ax = parm [eax] value [eax] modify exact []

/* FX_PlayVOC */
int lot7p_fx_operation_07(char *sample, int pitch_offset, int volume, int left,
                          int right, int priority, unsigned long callback_value)
{
    int handle, error;

    switch (lot7p_fx_device) {
    case 0: case 1: case 6:
        handle = lot7p_fx07_backend0(sample, keep_pitch(pitch_offset, priority), volume,
                                     keep_left(left, callback_value), right, priority, callback_value);
        if (handle != -1)
            break;
        lot7p_fx_error = 3;
        return status_ax(-2);
    case 5:
        handle = lot7p_fx07_backend5(sample, pitch_offset, 0, volume, priority, callback_value);
        if (handle != -1)
            break;
        error = error_bx(1);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    case 2:
        handle = lot7p_fx07_backend2(sample, priority, volume, callback_value);
        if (handle >= 0)
            break;
        error = error_cx(1);
        handle = status_ax(-2);
        lot7p_fx_error = error;
        return handle;
    case 7:
        handle = lot7p_fx07_backend7(sample, priority, callback_value);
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
int lot7p_fx07_end(void) { return 0; }
