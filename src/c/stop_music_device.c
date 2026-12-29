/* Apogee Sound System MUSIC.C
 * Copyright (C) 1994-1995 Apogee Software, Ltd.
 * Copyright (C) 1994 James R. Dose. All Rights Reserved.
 * Modified 2026-12-29 for Lot7P's device numbers and register ABI.
 * Free software under GPL version 2 or any later version, WITHOUT ANY WARRANTY.
 * See ../../LICENSES/GPL-2.0.txt and ../../LICENSES/README.md.
 */

extern volatile int lot7p_music_device;
extern void *volatile lot7p_music_fade_task;

extern void lot7p_backend_stop_music(void);
#pragma aux lot7p_backend_stop_music modify exact [eax edx]
extern int lot7p_remove_task(void *);
#pragma aux lot7p_remove_task parm [eax] value [eax] modify exact [eax]
extern void lot7p_fm_shutdown(void);
#pragma aux lot7p_fm_shutdown modify exact [eax]
extern void lot7p_blaster_restore_midi_volume(void);
#pragma aux lot7p_blaster_restore_midi_volume modify exact [eax]
extern void lot7p_pas_restore_music_volume(void);
#pragma aux lot7p_pas_restore_music_volume modify exact [eax]
extern void lot7p_gus_midi_shutdown(void);
#pragma aux lot7p_gus_midi_shutdown modify exact [eax]

/* Keep the snapshot in EBX through the two original null checks. */
extern void *fade_snapshot(void *);
#pragma aux fade_snapshot = parm [ebx] value [ebx] modify exact []

int lot7p_stop_music_device(void)
{
    void *task;
    int status;

    lot7p_backend_stop_music();
    task = lot7p_music_fade_task;
    status = 0;
    if (task) {
        /* Inlined MUSIC_StopFade checks the same snapshot again. */
        if (task) {
            lot7p_remove_task(fade_snapshot(task));
            lot7p_music_fade_task = 0;
        }
    }
    switch (lot7p_music_device) {
    case 2:
        lot7p_fm_shutdown();
        return status;
    case 0:
        lot7p_fm_shutdown();
        /* fall through */
    case 4:
        lot7p_blaster_restore_midi_volume();
        return status;
    case 1:
        lot7p_fm_shutdown();
        lot7p_pas_restore_music_volume();
        return status;
    case 5:
        lot7p_gus_midi_shutdown();
        /* fall through */
    case 3:
    default:
        return status;
    }
}

/* Request alignment of the following entry. */
int lot7p_stop_music_end(void) { return 0; }
