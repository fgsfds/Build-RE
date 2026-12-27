/* Gravis GF1PATCH from Deer 1.06 AUDIO_WF.LIB. The exact link retains
 * gf1_load_patch between the header reader and the unload routine. */
#include "gf1drv.h"
#include "gf1abi.h"

extern short gf1_status;
int os_file_open(const char *);
int os_file_close(int);
unsigned os_file_read(int, void *, unsigned short);
int strncmp(const char *, const char *, unsigned);
int strcmp(const char *, const char *);
void gf1_midi_silence_patch_notes(struct patch *);
void gf1_midi_patch_removed(struct patch *);

/* Keep the negated DOS error in EAX until the 16-bit store. */
int file_error(int);
#pragma aux file_error = parm nomemory [eax] value [eax] modify exact [];

int gf1_get_patch_info(char *path, struct patchinfo *info)
{
    int handle;

    handle = os_file_open(path);
    if (handle < 0) {
        gf1_status = file_error(-handle);
        return 16;
    }
    /* The original checks this sentinel even after the negative case. */
    if (handle == -1)
        return 17;
    if ((unsigned short)os_file_read(handle, &info->header, sizeof(info->header))
            != sizeof(info->header)) {
        os_file_close(handle);
        return 14;
    }
    if (strncmp(info->header.id, "GF1PATCH110", 8)) {
        os_file_close(handle);
        return 14;
    }
    if (strcmp(info->header.id + 8, "110") < 0) {
        os_file_close(handle);
        return 15;
    }
    if ((unsigned short)os_file_read(handle, &info->instrument, sizeof(info->instrument))
            != sizeof(info->instrument)) {
        os_file_close(handle);
        return 14;
    }
    os_file_close(handle);
    return 0;
}

void gf1_unload_patch(struct patch *patch)
{
    int i, j;
    struct wave_struct *wave;

    save_flags();
    gf1_enter1();
    gf1_midi_silence_patch_notes(patch);
    for (i = 0; i < patch->nlayers; i++) {
        wave = patch->layer[i];
        for (j = 0; j < patch->waves[i]; j++, wave++) {
            if (wave->address) {
                gf1_free(wave->address);
                wave->address = 0;
            }
        }
    }
    patch->nlayers = 0;
    gf1_midi_patch_removed(patch);
    gf1_leave();
    restore_flags();
}

void gf1_detune_patch(struct patch *patch, unsigned short detune)
{
    patch->detune = detune;
}
