/* Apogee Sound System FX_MAN.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_fx_device;
extern int lot7p_fx_error;

typedef void (*fx_callback)(unsigned long);
typedef char callback_model[(sizeof(fx_callback) == 4 && sizeof(unsigned long) == 4) ? 1 : -1];

extern void lot7p_fx02_backend0(fx_callback);
#pragma aux lot7p_fx02_backend0 parm [eax] modify exact [eax]
extern void lot7p_fx02_backend5(fx_callback);
#pragma aux lot7p_fx02_backend5 parm [eax] modify exact [eax]
extern void lot7p_fx02_backend2(fx_callback);
#pragma aux lot7p_fx02_backend2 parm [eax] modify exact [eax]
extern void lot7p_fx02_backend7(fx_callback);
#pragma aux lot7p_fx02_backend7 parm [eax] modify exact [eax]

/* FX_SetCallBack. Each backend stores a single 32-bit callback pointer. */
int lot7p_fx_operation_02(fx_callback callback)
{
    int device = lot7p_fx_device;
    int status = 0;

    switch (device) {
    case 0: case 1: case 6:
        lot7p_fx02_backend0(callback);
        break;
    case 5:
        lot7p_fx02_backend5(callback);
        break;
    case 2:
        lot7p_fx02_backend2(callback);
        break;
    case 7:
        lot7p_fx02_backend7(callback);
        break;
    case 3: case 4: default:
        lot7p_fx_error = 2;
        status = -1;
        break;
    }
    return status;
}

/* Request the original inter-function alignment. */
int lot7p_fx02_end(void) { return 0; }
